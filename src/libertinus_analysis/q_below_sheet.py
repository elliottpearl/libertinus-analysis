# q_below_sheet.py
"""
Approved 2026-12-31 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: marks below q under the middle of the letter, as below p, instead of on its stem.

p and q both have their below anchor at the descender reference. p takes the metric candidate (decided 2026-11-18); q was put
on its stem the same day, and has been set there by the stem-axis rule (ONE_FOOT) since 2026-12-31. The comparison fonts
treat the two letters alike. Proposed: q leaves ONE_FOOT, so that it keeps the metric candidate too. p does not change. The dot
below is placed by the dot lookup, at the baseline, and does not change either.

fonts/*-qbelow.otf, test fonts: the whole patch with q left out of ONE_FOOT in memory. Brill is measured in memory, never drawn.
"""

import contextlib
import io
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from tempfile import mkdtemp

from .cap_anchors_sheet import COMPARISON, Letters, _comparison_paths, _head
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_patching_inherit import glyph_segments, intervals
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, STYLES

NAME = "qbelow"
TEX_PATH = TEX_DIR / "q_below_test_sheet.tex"
Q = 0x0071
RING, MACRON, BRIDGE, TILDE, LINE, DOT = "\u0325", "\u0331", "\u032a", "\u0330", "\u0329", "\u0323"
MARKS = (RING, MACRON, BRIDGE, TILDE, LINE, DOT)
INHERIT = "ʠɋ"   # their below anchors come from q's (stage 8), but not ʠ's in the italics: its fit is under MIN_FIT, so it has the metric candidate
SIZE = 46


def path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-{NAME}.otf"


def _build(style):
    from . import font_patching, font_patching_stemaxis
    font_patching_stemaxis.ONE_FOOT.pop(Q, None)
    font_patching.PROVENANCE_DIR = Path(mkdtemp())   # not over the patch's own record
    with contextlib.redirect_stdout(io.StringIO()):
        font_patching.patch_font(style, output_path=Path(path(style)))


def build_fonts():
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(_build, STYLES))


# ------------------------------------------------------------
# Measuring
# ------------------------------------------------------------
@cache
def _read(file, slope=None):
    return Letters(file, slope)


def _ours(style, new):
    return _read(path(style) if new else patched(style), SLOPE[style])


def _theirs(name, style):
    return _read(f"fonts/{_comparison_paths(name)[STYLES.index(style)]}")


def _stem(m, char):
    """The axis of the descender halfway down, sheared to the baseline."""
    bottom = min(b[1] for b in m._boxes(char))
    spans = intervals(glyph_segments(m.glyphset, m.cmap[ord(char)]), m.slope, bottom / 2 + .37)
    return sum(spans[0]) / 2


def _from(m, char, mark=MACRON):
    """(the mark's middle from the stem, from the middle of the letter's ink, its top below the descender's foot?), per 1000."""
    found = m.composed(char, mark)
    if found is None:
        return None
    x = found[0] / m.scale + m.middle(char)
    deep = found[1] / m.scale < min(b[1] for b in m._boxes(char))
    return round((x - _stem(m, char)) * m.scale), round((x - m.ink(char)) * m.scale), deep


def _signed(value):
    return "0" if not value else f"{value:+d}".replace("-", "$-$")


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _font(family, style, size, text):
    return rf"{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}"


def _lined(m, family, style, char, mark):
    """The letter with the mark, and a red line through the middle of the letter's ink, along the slant, below the letter."""
    k, x = SIZE * m.scale / 1000, m.ink(char)
    y0, y1 = -200 / m.scale, -430 / m.scale
    line = rf"\draw[red,line width=.3pt] ({(x + y0 * m.slope) * k:.2f}pt,{y0 * k:.2f}pt) -- ({(x + y1 * m.slope) * k:.2f}pt,{y1 * k:.2f}pt);"
    text = _font(family, style, SIZE, char + mark)
    return rf"\mbox{{\rlap{{{text}}}\begin{{tikzpicture}}[overlay]{line}\end{{tikzpicture}}\phantom{{{_font(family, style, SIZE, char)}}}}}"


def _pairs(m, family, style, marks, lines=True):
    """A cell for each mark: p and q with it, or -- where the font lacks the mark."""
    cells = []
    for mark in marks:
        if ord(mark) not in m.cmap or m.composed("q", mark) is None:
            cells.append("--")
        else:
            cells.append(r"\hspace{5pt}".join(
                _lined(m, family, style, c, mark) if lines and mark != DOT else _font(family, style, SIZE, c + mark) for c in "pq"))
    return cells


STRUT = r"\rule[-%.0fpt]{0pt}{%.0fpt}" % (SIZE * .56, SIZE * .98)
NAMES = {RING: "ring", MACRON: "macron", BRIDGE: "bridge", TILDE: "tilde", LINE: "vertical line", DOT: "dot (unchanged)"}


def _grid(rows, marks):
    """rows: (label, cells)."""
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{20pt}}l" * len(marks) + r"@{}}\toprule & " + " & ".join(NAMES[m] for m in marks) + r"\\\midrule"]
    out += [r"\midrule" if row is None else rf"{STRUT}{row[0]} & " + " & ".join(row[1]) + r"\\" for row in rows]
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _own(styles):
    rows = []
    for style in styles:
        for label, new, family in (("now", False, r"\Patch"), (r"\textbf{proposed}", True, r"\QBelow")):
            rows.append((rf"{STYLE_LABEL[style]}, {label}", _pairs(_ours(style, new), family, style, MARKS)))
        rows.append(None)
    return _grid(rows[:-1], MARKS)


def _others(style):
    marks = (RING, MACRON, BRIDGE, TILDE, DOT)
    rows = [(r"\textbf{Libertinus, proposed}", _pairs(_ours(style, True), r"\QBelow", style, marks)), None]
    rows += [(name, _pairs(_theirs(name, style), family, style, marks)) for name, family in ORDER]
    names = dict(NAMES, **{DOT: "dot"})
    return _grid(rows, marks).replace(NAMES[DOT], names[DOT])


ORDER = sorted(COMPARISON, key=lambda c: ("STIX", "Pagella", "Noto", "Gentium", "Junicode").index(
    next(k for k in ("STIX", "Pagella", "Noto", "Gentium", "Junicode") if c[0].startswith(k))))


def _table():
    """The macron below p and q in every font: from the middle of the letter, and from the stem."""
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{16pt}}rr" * 4 + r"@{\hspace{16pt}}l@{}}\toprule & "
           + " & ".join(rf"\multicolumn{{2}}{{c}}{{{STYLE_LABEL[s]}}}" for s in STYLES) + r" & height\\ & " + " & ".join(["p & q"] * 4) + r" & \\\midrule"]
    rows = [("Libertinus, now", lambda s: _ours(s, False)), (r"\textbf{Libertinus, proposed}", lambda s: _ours(s, True)), None]
    rows += [(name, lambda s, name=name: _theirs(name, s)) for name in ("Brill", *(n for n, _ in ORDER))]
    for row in rows:
        if row is None:
            out.append(r"\midrule")
            continue
        found = [_from(row[1](s), c) for s in STYLES for c in "pq"]
        print(row[0], found)
        deep = {f[2] for f in found}
        height = "?" if len(deep) > 1 else "below the descender" if deep == {True} else "at the baseline"
        out.append(f"{row[0]} & " + " & ".join(rf"{_signed(f[1])}\ {{\footnotesize\color{{gray}}({_signed(f[0])})}}" for f in found) + rf" & {height}\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _inherited():
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{24pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for label, new, family in (("now", False, r"\Patch"), (r"\textbf{proposed}", True, r"\QBelow")):
        cells = [r"\hspace{8pt}".join(_font(family, s, SIZE, c + m) for c in INHERIT for m in (RING, MACRON)) for s in STYLES]
        out.append(rf"{STRUT}{label} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _text():
    sample = f"[ap{RING}a aq{RING}a] [ip{BRIDGE}i iq{BRIDGE}i] [up{TILDE}u uq{TILDE}u] p{MACRON}q{MACRON} q{MACRON}p{MACRON} q{LINE}, q{DOT}"
    out = [r"\begin{tabular}{@{}ll@{\hspace{24pt}}l@{}}\toprule & now & \textbf{proposed}\\\midrule"]
    out += [rf"{STYLE_LABEL[s]} & {_font(chr(92) + 'Patch', s, 11, sample)} & {_font(chr(92) + 'QBelow', s, 11, sample)}\\[4pt]" for s in STYLES]
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


INTRO = r"""\section*{Marks below p and q}
\textbf{Approved 2026-12-31.} This sheet is the record; its text is the proposal as it stood.

\textbf{Recommended: q as p.} The marks below q go under the middle of the letter, where p has them, and no longer on its stem. p does not change.\par\medskip
Anchor X of q, now and proposed: @MOVES@. The height stays (the descender reference). It is the metric candidate, as for p.
\begin{itemize}\itemsep0pt
\item \textbf{The comparison fonts treat p and q alike.} With the mark below the descender, Brill, STIX Two and Pagella put it near the middle of both letters. Noto Serif has it on both stems in the upright styles; in the italics it stands near the middle of q, and nearer the stem of p.
\item \textbf{No font has upright p in the middle and q on the stem}, as Libertinus has now.
\item \textbf{The dot stays}: it stands at the baseline, under the bowl, on both letters. Brill does the same.
\end{itemize}

\subsection*{Macron below, from the middle of the letter; in brackets, from the stem}
Per 1000, across the slant; minus is left.\par\medskip
"""


def write_sheet():
    from .cap_anchors_sheet import _anchor
    from fontTools.ttLib import TTFont
    xs = [tuple(_anchor(TTFont(f), s, "q", "below")[0] for f in (patched(s), path(s))) for s in STYLES]
    print(xs)
    moves = ", ".join(rf"{STYLE_LABEL[s].lower()} {a} $\to$ \textbf{{{b}}}" for s, (a, b) in zip(STYLES, xs))
    body = [_head((r"\QBelow", NAME)).replace("run_cap_anchors_sheet", "run_q_below_sheet"), INTRO.replace("@MOVES@", moves), _table(),
            "\n\\subsection*{At 11 pt}\n", _text(),
            "\n\\newpage\\section*{1. Now and proposed}\n\\textcolor{red}{Red line:} the middle of the letter, along the slant.\\par\\medskip\n", _own(STYLES[:2]),
            "\n\\newpage\n", _own(STYLES[2:]),
            "\n\\section*{2. Letters that inherit from q}\n{\\Patch ɋ} moves with q in every style, {\\Patch ʠ} in the upright ones. In the italics {\\Patch ʠ} has the metric candidate already, under the middle, and does not change.\\par\\medskip\n",
            _inherited()]
    for number, style in enumerate(STYLES, 3):
        body.append(rf"\newpage\section*{{{number}. The comparison fonts, {STYLE_LABEL[style].lower()}}}" "\nBrill is in the table on page 1 only.\\par\\medskip\n" + _others(style) + "\n")
    TEX_PATH.write_text("".join([*body, "\\end{document}\n"]), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}")
