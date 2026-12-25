"""
Test sheet (2026-12-24): the accented small capitals of stage 9g (font_patching_smallcapaccents.py):
those that were missing, beside the designer's own, in four styles.
"""

import unicodedata as ud
from pathlib import Path

from fontTools.ttLib import TTFont

from .flat_stacks_sheet import SWITCH, tex
from .kerning_sheet import STYLES, original, patched, words
from .small_caps_sheet import STIX, _family


def _groups(cmap):
    """Accented lowercase letters without a small capital in the released fonts, by kind of mark."""
    from .font_patching_smallcapaccents import ATTACHED, TOUCHING_MARKS, decomposition
    out = {"one mark above": [], "one mark below": [], "two marks": [], "a mark that touches the letter, or a comma": []}
    released = TTFont(original("regular"))
    names = {}
    for lookup in released["GSUB"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            st = getattr(st, "ExtSubTable", st)
            for a, b in getattr(st, "mapping", {}).items():
                b = b if isinstance(b, str) else b[0]
                if b.endswith(".sc"):
                    names[a] = b
    glyphs = set(TTFont(patched("regular")).getGlyphOrder())
    for code, name in sorted(cmap.items()):
        char = chr(code)
        d = ud.normalize("NFD", char)
        if not (0xDF <= code < 0x250 or 0x1E00 <= code < 0x1F00) or not char.islower() or len(d) < 2 or name in names or char == "ẛ":
            continue
        if not decomposition(char, cmap, glyphs):
            continue
        kind = ("a mark that touches the letter, or a comma" if char in ATTACHED or TOUCHING_MARKS & set(d) or ud.normalize("NFD", char)[1] == "\u0327" else
                "two marks" if len(d) > 2 else "one mark above" if ud.combining(d[1]) == 230 else "one mark below")
        out[kind].append(char)
    for chars in out.values():
        chars.sort(key=lambda c: (ud.normalize("NFD", c)[0], ord(c)))
    return out


def _all(chars, style, size):
    body = r"\hspace{0.4em plus 0.1em}\allowbreak ".join(map(tex, chars))
    return rf"{{\footnotesize {style.replace('_', ' ')}}}\par{{\Patch\fontsize{{{size}}}{{{size * 1.5:.0f}}}\selectfont{SWITCH[style]} {body}\par}}\smallskip"


def write_sheet():
    three = (("released", r"\Orig"), ("patch", r"\Patch"), ("STIX Two", r"\Stix"))
    page, note = r"\newpage", lambda t: t + r"\par\medskip"
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    cmap = TTFont(patched("regular")).getBestCmap()
    groups = _groups(cmap)
    out = [
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        _family(r"\Orig", "ScOrig", [original(s) for s in STYLES]),
        _family(r"\Patch", "ScPatch", [patched(s) for s in STYLES]),
        _family(r"\Stix", "ScStix", STIX),
        rf"\newfontfamily\PatchCap[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        rf"\newfontfamily\OrigCap[Path=../fonts/, {options.replace('-patch', '')}]{{LibertinusSerif}}",
        r"\begin{document}",
        r"\section*{1. The new ones beside the designer's}",
        note(r"Each pair: a small capital the designer drew (blue; but Ż is now Z and the dot), then a new one with the same or a like accent. The marks stand at the height of the designer's: "
             r"the ordinary accents, at the height they have on lowercase letters, not the flat accents of the capitals. Sideways they stand where they do on the capital, scaled to the small one. Accents that would hang too close to the letter are raised. "
             r"Ż is now also set as Z and the dot, so that its dot stands level with those of Ė Ṁ."),
    ]
    pairs = "êĉ éǵ ñẽ ñĩ õũ ěǎ čǐ öẅ żė żṁ ğĕ ăŭ őű ůẘ".split()
    for s in STYLES:
        body = r"\hspace{0.55em}".join(rf"\textcolor{{blue!70!black}}{{{tex(p[0])}}}{tex(p[1])}" for p in pairs)
        out.append(rf"{{\footnotesize {s.replace('_', ' ')}}}\par{{\Patch\fontsize{{34}}{{50}}\selectfont{SWITCH[s]} {body}\par}}")
    out += [page, r"\section*{2. In words}",
            note(r"In the released fonts the missing letters stay lowercase. STIX Two draws each as a glyph of its own; a letter it lacks is left out."),
            words("pǎst dǫg mbũ hǐ nẽ ṭaṇḍa kṛṣṇa", 27, three, gap="0.6em"),
            page, r"\section*{3. Letters whose mark touches the letter, or is a comma: 13 new glyphs}",
            note(r"Ķ Ļ Ņ Ŗ Ģ Ḑ with a comma, Ȩ Ḩ with a cedilla, Į Ų Ǫ with an ogonek, Ơ Ư with a horn: the small capital and the style's own mark, joined, placed as on the capital. The horn is that of the designer's capital Ơ Ư, with a softer lower edge on Ư, and the ogonek of Ų Ǫ runs into the bowl as on the designer's Ǫ. "
                 r"First the designer's Ș Ç Ę Ą, in blue (semibold italic Ę with the point at the foot of its arm removed).")]
    for s in STYLES:
        blue = " ".join(rf"\textcolor{{blue!70!black}}{{{tex(c)}}}" for c in "șçęą")
        out.append(rf"{{\footnotesize {s.replace('_', ' ')}}}\par{{\Patch\fontsize{{34}}{{50}}\selectfont{SWITCH[s]} {blue}\hspace{{0.6em}}{' '.join(map(tex, 'ķļņŗģḑȩḩįųǫơư'))}\par}}")
    total = sum(map(len, groups.values()))
    for number, (kind, chars) in enumerate(groups.items(), 4):
        out += [page if number != 5 or len(chars) > 45 else "", rf"\section*{{{number}. All {total}: {kind} ({len(chars)})}}"]
        out += [_all(chars, s, 19) for s in STYLES]
    out += [page, r"\section*{8. Marks typed separately, and a second mark}",
            note(r"A mark after any small capital now has an anchor, and a second mark over one of the designer's accented small capitals stacks (É + macron). "
                 r"The feature \texttt{c2sc} turns capitals into the same small capitals."),
            words("m̄b n̥a x̌ b̃ é̄n ą́ ç̌ ị́ a̋ m̋", 30, three[:2], gap="0.7em")]
    out += [page, r"\section*{9. The upper left corner of the counter in P and R, semibold styles}",
            note(r"In the released fonts the bowl of these letters meets the stem in a sharp corner, where B and D (and P in semibold) have a round one. The patch rounds it, also in the accented forms. First capitals, then small capitals.")]
    for s in ("semibold", "semibold_italic"):
        for label, font in three[:2]:
            out.append(rf"{{\footnotesize {s.replace('_', ' ')}, {label}}}\par{{{font.replace('Orig', 'OrigCap').replace('Patch', 'PatchCap')}\fontsize{{62}}{{72}}\selectfont{SWITCH[s]} BDPR}}\hspace{{1em}}{{{font}\fontsize{{62}}{{72}}\selectfont{SWITCH[s]} bdpr}}\par")
    out += [page, r"\section*{10. The top of A}",
            note(r"Left the capital, right the small capital, as the designer drew them; nothing is changed here. Regular has the slanted, notched top in both, italic the round top in both. In the two semibold styles the capital is round and the small capital notched.")]
    for s in STYLES:
        out.append(rf"{{\footnotesize {s.replace('_', ' ')}}}\par{{\PatchCap\fontsize{{62}}{{72}}\selectfont{SWITCH[s]} AÁ}}\hspace{{1em}}{{\Patch\fontsize{{62}}{{72}}\selectfont{SWITCH[s]} aá}}\par")
    out.append(r"\end{document}")
    Path("tex/small_cap_accents_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
    return {k: len(v) for k, v in groups.items()}
