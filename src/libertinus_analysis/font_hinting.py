"""
Auto-hinting with psautohint, the tool the Libertinus 7.051 release was hinted with.

The SFDs hold only the font-wide hint values (alignment zones, standard stems);
the stem hints of each glyph are worked out at build time. psautohint 2.4.0
gives the release's stems exactly. Its successor, AFDKO's otfautohint, gives
others. Hints do not change outlines, metrics or anchors.

psautohint is an old tool with an old fontTools, so it lives in its own
environment, .venv-psautohint (README-VENV.md).
"""

import subprocess
import tempfile
from pathlib import Path

import cffsubr
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

PSAUTOHINT = Path(__file__).resolve().parents[2] / ".venv-psautohint" / "bin" / "psautohint"
HINT_OPERATORS = {"hstem", "vstem", "hstemhm", "vstemhm", "hintmask"}


def hint_file(source, target, glyphs=None):
    """Hint an OTF: every glyph, or only those named (the others keep their hints)."""
    if not PSAUTOHINT.exists():
        raise FileNotFoundError(f"{PSAUTOHINT} not found; create .venv-psautohint (README-VENV.md)")
    command = [str(PSAUTOHINT), "-o", str(target), str(source)]
    if glyphs is not None:
        command[1:1] = ["-g", ",".join(glyphs)]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode or not Path(target).exists():
        raise RuntimeError(f"psautohint failed on {source}:\n{done.stderr[-2000:]}")


def unhinted_glyphs(path):
    """Names of the glyphs of an OTF file with an outline and no stem hints."""
    font = TTFont(path)
    font["CFF "].cff.desubroutinize()  # a subroutine cannot be read alone: hints before it set its mask lengths
    glyphset = font.getGlyphSet()
    strings = font["CFF "].cff.topDictIndex[0].CharStrings
    found = []
    for glyph in font.getGlyphOrder():
        pen = DecomposingRecordingPen(glyphset)
        glyphset[glyph].draw(pen)
        strings[glyph].decompile()
        if pen.value and not HINT_OPERATORS.intersection(t for t in strings[glyph].program if isinstance(t, str)):
            found.append(glyph)
    return found


# Semibold italic small-cap B P R and the letters built on R (2026-12-25). The bowl's top (467) is 5 above the serif's
# (462) and the counter's top is level with the serif's underside (428), so the hinter gives the bowl a stem (428-467)
# and the serif's top an edge hint of its own, and switches between them; in the release's B and R it switches back in
# the middle of the serif, whose underside then follows the bowl: 0.4 of its thickness from 39 pixels per em. One stem
# for both, as high as the serif, leaves nothing to switch; the bowl's top follows it, 5 higher.
SERIF_GLYPHS = ("b.sc", "p.sc", "r.sc", "racute.sc", "rcaron.sc", "uni0157.sc")
SERIF_TOP, BOWL_TOP = 462, 467


def fix_serif_hints(font):
    """Replace the bowl's stem hint and the serif's edge hint by one stem in SERIF_GLYPHS."""
    font["CFF "].cff.desubroutinize()
    strings = font["CFF "].cff.topDictIndex[0].CharStrings
    for name in SERIF_GLYPHS:
        strings[name].decompile()
        program = strings[name].program
        h = program.index("hstemhm")
        first = program.index("hintmask")
        head, vertical = program[:h], program[h + 1:first]
        width, pairs = head[:len(head) % 2], head[len(head) % 2:]
        stems, y = [], 0
        for d, w in zip(pairs[::2], pairs[1::2]):
            stems.append((y + d, w))
            y += d + w
        bowl = [i for i, (a, w) in enumerate(stems) if a + w == BOWL_TOP and w > 0]
        edge = [i for i, (a, w) in enumerate(stems) if a == SERIF_TOP and w == -20]
        if len(bowl) != 1 or len(edge) != 1:
            raise ValueError(f"{name}: hints not as expected: {stems}")
        b, e = bowl[0], edge[0]
        count = len(stems) + len(vertical) // 2
        stems[b] = (stems[b][0], SERIF_TOP - stems[b][0])
        del stems[e]

        def mask(old):
            bits = [old[i // 8] >> (7 - i % 8) & 1 for i in range(count)]
            bits[b] |= bits[e]
            del bits[e]
            bits += [0] * (-len(bits) % 8)
            return bytes(sum(bit << (7 - k) for k, bit in enumerate(bits[i:i + 8])) for i in range(0, len(bits), 8))

        new, y = list(width), 0
        for a, w in stems:
            new += [a - y, w]
            y = a + w
        out, last = [*new, "hstemhm", *vertical], None
        rest = program[first:]
        k = 0
        while k < len(rest):
            if rest[k] == "hintmask":
                m = mask(rest[k + 1])
                if m != last:
                    out += ["hintmask", m]
                last, k = m, k + 2
            else:
                out.append(rest[k])
                k += 1
        strings[name].program = out
    return list(SERIF_GLYPHS)


# P and R, and the letters built on them (Ŕ Ṛ Ƥ Ρ Р ...), in every style (2026-12-26). The bowl stands 5 (regular), 7
# (italic, semibold) or 8 (semibold italic) above H's flat top, and the hinter ends its stem hint at the bowl's top,
# which lies in the capitals' alignment zone as an overshoot. From about 38 pixels per em an overshoot gets at least a
# whole pixel: in regular and italic the bowl then stood a pixel above the serif, in the semibold styles the whole top
# of the letter, serif included, about 0.7 pixel above H's. Ended at the flat top, as in H and B, the serif lines up
# with H and the bowl rises by what is drawn.
BOWL_TOPS = {"regular": (652, 647), "italic": (654, 647), "semibold": (654, 647), "semibold_italic": (654, 646)}
BOWL_COUNTER = range(613, 621)  # the bottom of the stem hint: the counter's top
NOT_BOWLS = {"ampersand"}


def fix_bowl_hints(font, style):
    """End the bowl's stem hint at H's flat top in P, R and the letters built on them; returns the names of those
    changed. In a font made from the patch only the glyphs hinted anew have the fault."""
    font["CFF "].cff.desubroutinize()
    bowl, flat = BOWL_TOPS[style]
    strings, changed, right = font["CFF "].cff.topDictIndex[0].CharStrings, [], set()
    for name in font.getGlyphOrder():
        strings[name].decompile()
        program = strings[name].program
        at = next((i for i, token in enumerate(program) if token in ("hstem", "hstemhm")), None)
        if at is None or name in NOT_BOWLS:
            continue
        head = program[:at]
        width, pairs = head[:len(head) % 2], head[len(head) % 2:]
        stems, y = [], 0
        for gap, height in zip(pairs[::2], pairs[1::2]):
            stems.append((y + gap, y + gap + height))
            y += gap + height
        if not any(top == bowl and bottom in BOWL_COUNTER for bottom, top in stems):
            if any(top == flat and bottom in BOWL_COUNTER for bottom, top in stems):
                right.add(name)
            continue
        new, y = list(width), 0
        for bottom, top in stems:
            if bottom in BOWL_COUNTER and top in (bowl, 645):  # 645: italic's separate hint for the serif
                top = flat
            new += [bottom - y, top - bottom]
            y = top
        strings[name].program = new + program[at:]
        changed.append(name)
    if not {"P", "R"} <= right | set(changed):
        raise ValueError(f"{style}: the hints of P and R are not as expected")
    return changed


def fix_hints(font, style):
    """The hint repairs of a style, for the patch, whose source has the release's hints. A font made from the patch needs
    only fix_bowl_hints, for the glyphs hinted anew."""
    if style == "semibold_italic":
        fix_serif_hints(font)
    return fix_bowl_hints(font, style)


def hint_new_glyphs(font, fix=None):
    """A copy of `font` with hints on the glyphs that have none, and their names; `fix` is run on the hinted font."""
    with tempfile.TemporaryDirectory() as tmp:
        plain, hinted = Path(tmp) / "plain.otf", Path(tmp) / "hinted.otf"
        font.save(plain)
        glyphs = unhinted_glyphs(plain)
        if glyphs:
            hint_file(plain, hinted, glyphs)
        # psautohint writes the CFF table without subroutines; put them back, as in the release.
        result = TTFont(hinted if glyphs else plain, lazy=False)
        if fix is not None:
            fix(result)
        result = cffsubr.subroutinize(result, keep_glyph_names=True)
        result.ensureDecompiled()
        return result, glyphs
