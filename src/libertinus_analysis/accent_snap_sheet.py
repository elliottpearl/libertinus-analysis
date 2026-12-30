# accent_snap_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the next precomposed letters whose accents go to the patched anchors.

1. The macron at one height: capitals and lowercase, where the combining macron stands on a letter of that height.
2. E above: the metric candidate in both italic styles instead of the designer's anchor, and the accents of E moved
   sideways to the anchor in every style, as A's were.
3. The acute of ó moved sideways to o's anchor in every style.

The test fonts, fonts/*-accentsnap.otf, are built by the whole patch with the entries below added to its data in memory,
so they are what the patch would give. Approved entries go to data/precomposed_redraw.py and data/anchor_deletions.py.

write_sheet() also counts what is left: the letters with one accent per side whose accent is REACH or more units from the
anchor in the test fonts, by accent. Numbers in the sheet: the accent's middle from the middle of the letter's ink, across the
slant, or its foot above the letter's top, per 1000. Brill is measured in memory and never drawn.
"""

import contextlib
import io
import statistics
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from tempfile import mkdtemp

from data import precomposed_redraw as redraw

from fontTools.ttLib import TTFont

from .cap_anchors_sheet import COMPARISON, Letters, _comparison_paths, _head
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .kerning_sheet import patched
from .precomposed_redraw_report import (SLOPE, STYLE_LABEL, STYLE_TEX, STYLES, Style, _letters, _ranked, _short_mark, _size)

ITALICS = ("italic", "semibold_italic")
MACRON_CAPITALS, MACRON_LOWERCASE = "ĀĒĪŌŪȲḠǢǬḸṜ", "āēīōūȳḡǣǭṝ"   # not ḹ, whose macron stands above the ascender
E_ACCENTS, E_STACKS = "ÈÉÊËẼĒĔĚȆẺḜ", "ẾỀỂỄỆ"
# the foot of the combining macron on a capital and on an x-height letter, in the patched fonts
CAPITAL_FOOT = {"regular": 723, "italic": 743, "semibold": 740, "semibold_italic": 741}
LOWERCASE_FOOT = {"regular": 518, "italic": 538, "semibold": 535, "semibold_italic": 536}

SHIFT = [(E_ACCENTS, STYLES, "above", "accent off the letter's anchor"),
         ("Ȅ", ("regular", "italic", "semibold"), "above", "accent off the letter's anchor"),   # semibold italic: in the patch
         (E_STACKS, STYLES, "above", "accents to stand as those of Ê"),
         ("ó", STYLES, "above", "accent off the letter's anchor")]
FOOT = [(letters, (style,), feet[style], "macron at uneven heights")
        for letters, feet in ((MACRON_CAPITALS, CAPITAL_FOOT), (MACRON_LOWERCASE, LOWERCASE_FOOT)) for style in STYLES]


def path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-accentsnap.otf"


def _build(style):
    from . import font_patching
    redraw.SHIFT.extend(SHIFT)
    redraw.FOOT.extend(FOOT)
    # the test fonts must not overwrite the patch's own provenance records
    font_patching.PROVENANCE_DIR = Path(mkdtemp())
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        font_patching.patch_font(style, output_path=Path(path(style)),
                                 extra_deletions={("E", 0)} if style in ITALICS else frozenset())
    return style, [line for line in log.getvalue().splitlines() if "accent" in line or " E:" in line]


def build():
    """Write the test fonts; {style: the patch's log lines about accents}."""
    with ProcessPoolExecutor(4) as pool:
        return dict(pool.map(_build, STYLES))


# ------------------------------------------------------------
# Measuring
# ------------------------------------------------------------
REACH = 20
FONTS = (("Brill", None), *COMPARISON)
E_SHOWN, O_SHOWN = "ÈÉÊËẼĒĔĖĚȄȆẺ", "òóôõöōŏǒ"
E_SYMMETRIC = "ÊËẼĒĔĖĚȆ"
TEX_PATH = TEX_DIR / "accent_snap_test_sheet.tex"


def _gap(m, char):
    """The foot of the accent above the letter's top; None without the letter, or if the two are drawn in one."""
    base = unicodedata.normalize("NFD", char)[0]
    if ord(char) not in m.cmap:
        return None
    top = max(b[3] for b in m._boxes(base))
    feet = [b[1] for b in m._boxes(char) if b[1] >= top - 8 / m.scale]
    return round((min(feet) - top) * m.scale) if feet else None


def _measure(style):
    """(style, {font: {what: value}}, {letter: how far its accents are from the anchors in the test font})."""
    index, out = STYLES.index(style), {}
    fonts = [("new", path(style), SLOPE[style]), ("now", patched(style), SLOPE[style])]
    fonts += [(name, f"fonts/{_comparison_paths(name)[index]}", None) for name, _ in FONTS]
    for name, file, slope in fonts:
        m = Letters(file, slope)
        out[name] = {"offset": {c: m.offset(c, "above") for c in E_SHOWN + O_SHOWN},
                     "gap": {c: _gap(m, c) for c in "ĒŌāēōūȳ"},
                     "foot": {c: round(min(b[1] for b in m._boxes(c) if b[1] > 500)) for c in MACRON_CAPITALS + MACRON_LOWERCASE
                              if slope is not None and c != "ī"}}
    font = Style(style, TTFont(path(style)))
    return style, out, {cp: font.compare(cp, text) for cp, text in _letters().items()}


def _left(per_style):
    """[(accent, how many letters, the letters)] still REACH or more units off, most first; the number of letters."""
    results = {}
    for style, found in per_style.items():
        for cp, result in found.items():
            if result is not None:
                results.setdefault(cp, {})[style] = result
    groups, letters = {}, []
    for cp, r in _ranked(results)[0]:
        if _size(r) < REACH:
            continue
        letters.append(chr(cp))
        for mark in {row[0] for result in r.values() for row in result.rows if max(abs(row[2]), abs(row[3])) >= REACH}:
            groups.setdefault(mark, []).append(chr(cp))
    return sorted(groups.items(), key=lambda g: -len(g[1])), letters


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
NOTE = {"new": r"\textbf{Proposed}", "now": "Now"}
FAMILY = {"new": r"\Snap", "now": r"\Patch", **{name: family for name, family in COMPARISON}}


def _table(text, size, number, title, styles=STYLES, own=("new", "now")):
    """One row per font: the text in each style, with number(font, style) beneath. Letters a font lacks are left out."""
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l" * len(styles) + r"@{}}\toprule " + title + " & "
           + " & ".join(STYLE_LABEL[s] for s in styles) + r"\\\midrule"]
    for name in (*own, *(n for n, _ in FONTS)):
        cells = []
        for style in styles:
            file = path(style) if name == "new" else patched(style) if name == "now" else f"fonts/{_comparison_paths(name)[STYLES.index(style)]}"
            cmap = _cmap(file)
            shown = "".join(c for c in text if ord(c) in cmap)
            sample = rf"{{{FAMILY[name]}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size + 4}}}\selectfont {shown}}}" if name in FAMILY else ""
            value = rf"{{\footnotesize {number(name, style)}}}"
            cells.append(rf"\shortstack[l]{{{sample}\\{value}}}" if sample else value)
        out.append(f"{NOTE.get(name, name)} & " + " & ".join(cells) + (r"\\[5pt]\midrule" if name == own[-1] else r"\\[3pt]"))
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"])


@cache
def _cmap(file):
    return TTFont(file).getBestCmap()


def _signed(value):
    return "--" if value is None else "0" if not value else f"{value:+d}".replace("-", "$-$")


def _span(values):
    values = [v for v in values if v is not None]
    return f"{_signed(round(statistics.median(values)))} ({_signed(min(values))} to {_signed(max(values))})" if values else "--"


INTRO = r"""\section*{The next precomposed letters: macrons, E, \'o (proposal, 2026-12-30)}
\textbf{Recommended, all three:}
\begin{enumerate}\itemsep0pt
\item \textbf{Macron:} one height for the capitals and one for the lowercase in each style, where the combining macron already stands. Now the capitals differ by up to 42 units within a style, and italic \textit{ō ū ȳ ī} stand 32 above \textit{ā ē ḡ}.
\item \textbf{E above:} in both italic styles the metric candidate instead of the designer's anchor (italic 413 to 444, semibold italic 273 to 292); in every style the accents of E moved sideways to the anchor, as those of A were.
\item \textbf{ó:} the acute moved right to o's anchor in every style: 22, 62, 15 and 56.
\end{enumerate}
\textbf{Not in the patch.} The test fonts are the whole patch with these changes added.
"""


def write_sheet():
    with ProcessPoolExecutor(4) as pool:
        measured = list(pool.map(_measure, STYLES))
    data = {style: out for style, out, _ in measured}
    groups, letters = _left({style: found for style, _, found in measured})

    def feet(chars):
        def number(name, style):
            if name in ("new", "now"):
                values = [v for c, v in data[style][name]["foot"].items() if c in chars]
                return f"foot at {min(values)}" + (f" to {max(values)}" if max(values) != min(values) else "")
            gaps = data[style][name]["gap"]
            return ", ".join(f"{c} {gaps[c]}" for c in ("ĒŌ" if chars == MACRON_CAPITALS else "āēōū") if gaps[c] is not None)
        return number

    def offsets(chars):
        return lambda name, style: _span([data[style][name]["offset"][c] for c in chars])

    def acute(name, style):
        o = data[style][name]["offset"]
        return f"ó {_signed(o['ó'])}, ò {_signed(o['ò'])}, others " + _span([o[c] for c in "ôõöōŏǒ"])

    body = [_head((r"\Snap", "accentsnap")).replace("run_cap_anchors_sheet", "run_accent_snap_sheet"), INTRO,
            r"\newpage\section*{1. The macron}" "\n",
            "In our fonts the number is the height of the macron's foot, over all the letters of the row; in the comparison fonts its gap above the letter named. "
            "Each of them has one height for all its capitals, or nearly.\n\n",
            _table("ĀĒĪŌŪȲḠ", 30, feet(MACRON_CAPITALS), "Capitals"), r"\newpage" "\n",
            _table("āēīōūȳḡ", 34, feet(MACRON_LOWERCASE), "Lowercase"),
            r"\newpage\section*{2. E above}" "\n",
            "The middle of the accent from the middle of the letter's ink, across the slant, per 1000; minus is left. The median, with the lowest and highest, of the symmetric accents Ê Ë Ẽ Ē Ĕ Ė Ě Ȇ.\n\n",
            _table("ÈÉÊËẼĒĔĚ", 27, offsets(E_SYMMETRIC), ""),
            r"\newpage\section*{3. The acute of ó}" "\n", "The same measure. ò stays where it is; the other accents of o belong to what is left (section 4).\n\n",
            _table("óòôöō", 32, acute, ""),
            r"\newpage\section*{4. What would be left}" "\n",
            f"{len(letters)} letters with one accent per side would still be {REACH} or more units from the anchors in some style. By accent, most first "
            "(a letter with two such accents is in two rows):\\par\\medskip\n",
            r"\begin{tabular}{@{}lr>{\raggedright\arraybackslash}p{19cm}@{}}\toprule accent & letters & \\\midrule" "\n",
            "\n".join(rf"{_short_mark(chr(mark))} & {len(chars)} & {{\Snap\large {' '.join(chars)}}}\\[3pt]" for mark, chars in groups),
            "\n" r"\bottomrule\end{tabular}" "\n"]
    TEX_PATH.write_text("".join([*body, "\\end{document}\n"]), encoding="utf-8")
    for mark, chars in groups:
        print(f"{chr(mark) if isinstance(mark, int) else mark!r} {len(chars)}: {''.join(chars)}")
    print(f"{len(letters)} left; wrote {TEX_PATH.name}")
