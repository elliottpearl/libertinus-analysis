# cap_anchors_sheet.py
"""
Two sheets for the anchors of single capitals. Each mark is measured from the part of the letter it belongs with, across
the slant, per 1000.

write_sheet: a record (2026-12-29) of six capitals whose anchor disagreed between the styles, before and as decided: V W
P F below, A P above. From the vertex or the middle between the two (V W), the middle of the foot (P F), the apex (A),
the centroid of the upper ink (P above). In the patch; ANCHOR-MODEL-HISTORY.md, "V W P F below, A P above".
    fonts/*-capbefore.otf: the patched fonts of the commit BEFORE. fonts/*-capmiddle.otf: P F below at the middle of the
    letter's ink, not chosen.

write_above_sheet: a record (2026-12-29) of W and F above and their precomposed letters, before and as decided, from the
middle of the ink. In the patch; ANCHOR-MODEL-HISTORY.md, "W F above". It reads fonts/*-capbefore.otf, so write_sheet runs first.

Brill is measured in memory and never drawn.
"""

import subprocess
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from io import BytesIO

from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op, simplify

from .accent_shift_sheet import ITALICS, ROMANS, _number
from .config import TEX_DIR
from .feet_below_sheet import CGJ, COMPARISON, DOT, HEAD, MACRON, Feet, _cell
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_inherit import (find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph,
                                    glyph_segments, intervals, set_anchor_in_baserec)
from .font_patching_roundedletters import _rect
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX

STYLES = ("regular", "italic", "semibold", "semibold_italic")
SI = "semibold_italic"
CLASS = {"above": 0, "below": 2}
MARKS = {"above": ("\u0307", "\u0304"), "below": (DOT, MACRON)}
BEFORE = "6483b8a"   # the last commit with the anchors as they were
TEX_PATH = TEX_DIR / "cap_anchors_test_sheet.tex"
ABOVE_TEX_PATH = TEX_DIR / "cap_above_test_sheet.tex"
W_ACCENTS = "ŴẄẆẂẀ"


class Letters(Feet):
    """A font read for measuring marks against the part of the letter they belong with."""

    def ink(self, base):
        boxes = self._boxes(base)
        return (min(b[0] for b in boxes) + max(b[2] for b in boxes)) / 2

    def reference(self, base, side):
        """X of the reference, sheared to the baseline."""
        if side == "below":
            return self.middle(base)
        if base in "WF":
            return self.ink(base)
        top = max(b[3] for b in self._boxes(base))
        if base == "P":
            return self._upper_centroid(base, top * .51)
        # A: the middle of the whole cut, which is at an angle in regular; a fraction, as no outline point is at that height
        spans = intervals(glyph_segments(self.glyphset, self.cmap[ord(base)]), self.slope, top - 20.3 / self.scale)
        return (spans[0][0] + spans[-1][1]) / 2

    def _upper_centroid(self, base, low):
        """The centroid of the ink above y low."""
        path = SkPath()
        self.glyphset[self.cmap[ord(base)]].draw(TransformPen(path.getPen(glyphSet=self.glyphset), (1, 0, -self.slope, 1, 0, 0)))
        pen = StatisticsPen()
        simplify(op(path, _rect(-9999, 9999, low, 9999), PathOp.INTERSECTION)).draw(pen)
        return pen.meanX

    def placed(self, base, side, mark):
        """The composed mark's middle from the reference (CGJ between, so that no precomposed letter replaces it)."""
        x = self.composed(base, mark, CGJ if ord(CGJ) in self.cmap else "")
        return None if x is None else round(x[0] + (self.middle(base) - self.reference(base, side)) * self.scale)

    def drawn_at(self, base, side, mark):
        """The accent of the precomposed letter from the reference; None without the letter."""
        char = unicodedata.normalize("NFC", base + mark)
        off = self.offset(char, side) if len(char) == 1 else None
        return None if off is None else round(off + (self.ink(base) - self.reference(base, side)) * self.scale)

    def in_text(self, base, side, mark):
        drawn = self.drawn_at(base, side, mark)
        if drawn is not None:
            return drawn
        x = self.composed(base, mark)
        return None if x is None else round(x[0] + (self.middle(base) - self.reference(base, side)) * self.scale)


# ------------------------------------------------------------
# The test fonts
# ------------------------------------------------------------
@cache
def _read(path, slope=None):
    return Letters(path, slope)


def _path(style, kind):
    return patched(style) if kind == "now" else f"fonts/LibertinusSerif-{FILES[style]}-{kind}.otf"


def _anchor(font, style, base, side, x=None):
    """The letter's anchor X; set first if x is given."""
    for table in find_mark_to_base_subtables(font, FONTS[style + "_patch"]["lookup_index"]):
        record, _ = get_base_record_for_glyph(table, font.getBestCmap()[ord(base)])
        found = record and get_anchor_from_baserec(record, CLASS[side])
        if found:
            if x is not None:
                set_anchor_in_baserec(record, CLASS[side], x, found[1])
            return found[0], found[1]
    raise ValueError(f"{style} {base}: no anchor {side}")


def _build_before(style):
    """Write the style's fonts for the record: before, and P F below at the middle of the letter; {(base, side): (X before, X now)}."""
    blob = subprocess.run(["git", "show", f"{BEFORE}:{patched(style)}"], check=True, capture_output=True).stdout
    font = TTFont(BytesIO(blob))
    save_renamed(font, _path(style, "capbefore"))
    before = Letters(_path(style, "capbefore"), SLOPE[style])
    final = TTFont(patched(style))
    moves = {(style, base, side): (_anchor(font, style, base, side)[0], _anchor(final, style, base, side)[0]) for base, side, *_ in RECORD}
    for base in "PF":
        x, _ = _anchor(font, style, base, "below")
        _anchor(font, style, base, "below", round(x + before.ink(base) - before.reference(base, "below") - before.placed(base, "below", DOT)))
    save_renamed(font, _path(style, "capmiddle"))
    return moves


def _compare_above(style):
    """{(style, base, side): (X before, X now)} and {(style, letter): dx of its accent} for W F above. Reads the fonts of _build_before."""
    before, now = (Letters(_path(style, kind), SLOPE[style]) for kind in ("capbefore", "now"))
    fonts = [TTFont(_path(style, kind)) for kind in ("capbefore", "now")]
    moves = {(style, base, "above"): tuple(_anchor(font, style, base, "above")[0] for font in fonts) for base in "WF"}
    moves.update({(style, char): now.offset(char, "above") - before.offset(char, "above") for char in W_ACCENTS + "Ḟ"})
    return moves


def _parallel(build):
    with ProcessPoolExecutor(4) as pool:
        return {k: v for moves in pool.map(build, STYLES) for k, v in moves.items()}


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
FAMILY = {"now": r"\Patch", "capbefore": r"\Before", "capmiddle": r"\Middle"}


def _lined(m, base, side, size, tex, text):
    """The text with a red line through the reference, along the slant, on the mark's side."""
    x, k = m.reference(base, side), size * m.scale / 1000
    top = max(b[3] for b in m._boxes(base)) * k
    y0, y1 = (0, -size * .27) if side == "below" else (top, top + size * .27)
    line = (rf"\draw[red,line width=.4pt] ({x * k + y0 * m.slope:.2f}pt,{y0:.2f}pt) -- "
            rf"({x * k + y1 * m.slope:.2f}pt,{y1:.2f}pt);")
    return (rf"\mbox{{\rlap{{{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}}}"
            rf"\begin{{tikzpicture}}[overlay]{line}\end{{tikzpicture}}\phantom{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {base}}}}}")


def _samples(base, side, rows, size):
    """One row per proposal, a dot and a macron in each style, the dot's distance from the line beneath."""
    gap = rf"\\[{size * .3 if side == 'below' else 2:.0f}pt]"
    strut = r"\rule{0pt}{%.0fpt}" % (size * (1.0 if side == "above" else .72))
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{16pt}}l" * 4 + "@{}} & " + " & ".join(rf"\small {STYLE_LABEL[s]}" for s in STYLES) + r"\\"]
    for label, kind, form, styles in rows:
        letters, numbers = [], []
        for style in STYLES:
            m, tex = _read(_path(style, kind), SLOPE[style]), FAMILY[kind] + STYLE_TEX[style]
            if style not in styles:
                letters.append(r"\small\color{gray}unchanged")
                numbers.append("")
            elif form == "pre":
                letters.append(_lined(m, base, side, size, tex, unicodedata.normalize("NFC", base + MARKS[side][0])))
                numbers.append(_number(m.drawn_at(base, side, MARKS[side][0])))
            else:
                letters.append(r"\hspace{8pt}".join(_lined(m, base, side, size, tex, rf"{base}\cgj {mark}") for mark in MARKS[side]))
                numbers.append(_number(m.placed(base, side, MARKS[side][0])))
        out.append(rf"{strut}{label} & " + " & ".join(letters) + gap)
        out.append(" & " + " & ".join(rf"\small {n}" for n in numbers) + r"\\")
    return "\n".join([*out, r"\end{tabular}"])


def _comparison_paths(name):
    """The font files of a comparison family, in the order of STYLES."""
    def find(fonts, heavy):
        return next(p for n, p in fonts if n.startswith(name) and (n.split()[-1] in ("bold", "semibold")) == heavy)
    return [find(ROMANS, False), find(ITALICS, False), find(ROMANS, True), find(ITALICS, True)]


def _comparisons(base, side, size=30):
    """The other fonts with the dot, as typed, and its distance from the line; Brill in numbers only."""
    mark = MARKS[side][0]
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l@{\hspace{4pt}}r" * 4 + r"@{}}\toprule Comparison fonts & "
           + " & ".join(rf"\multicolumn{{2}}{{l}}{{{STYLE_LABEL[s]}}}" for s in STYLES) + r"\\\midrule"]
    for name, family in (("Brill", None), *COMPARISON):
        cells = []
        for style, path in zip(STYLES, _comparison_paths(name)):
            m = _read(f"fonts/{path}")
            value = m.in_text(base, side, mark)
            text = unicodedata.normalize("NFC", base + mark)
            if len(text) == 1 and ord(text) not in m.cmap:
                text = base + mark
            cells.append((_cell(family + STYLE_TEX[style], text, size) if family and value is not None else "")
                         + " & " + (_number(value) if value is not None else "--"))
        out.append(f"{name} & " + " & ".join(cells) + (r"\\[12pt]" if family else r"\\"))
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _accents(chars, side, rows, size):
    """Every precomposed letter in each style, with its accent's distance from the line."""
    out = [r"\begin{tabular}{@{}ll" + r"@{\hspace{16pt}}c" * len(chars) + "@{}}"]
    for style in STYLES:
        for label, kind in rows:
            m = _read(_path(style, kind), SLOPE[style])
            cells = [_lined(m, base, side, size, FAMILY[kind] + STYLE_TEX[style], char) + r"\ {\small "
                     + _number(m.offset(char, side)) + "}" for char in chars for base in unicodedata.normalize("NFD", char)[0]]
            out.append(rf"\rule{{0pt}}{{{size * 1.05:.0f}pt}}{STYLE_LABEL[style]} & {label} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\end{tabular}"])


def _head(*families):
    """The preamble of the feet-below sheet, with these test fonts."""
    commands = "".join(
        rf"\newfontfamily{command}{{LibertinusSerif-Regular-{kind}.otf}}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-{kind}.otf, "
        rf"ItalicFont=LibertinusSerif-Italic-{kind}.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-{kind}.otf]" + "\n"
        for command, kind in families)
    return "\n".join(line for line in HEAD.replace("run_feet_below_sheet", "run_cap_anchors_sheet").splitlines()
                     if not line.startswith(r"\newfontfamily\Moved")).replace(r"\begin{document}", commands + r"\begin{document}" + "\n")


def _write(path, body):
    path.write_text("".join([*body, "\\end{document}\n"]), encoding="utf-8")
    print(f"wrote {path.name}; PDF: cd tex && xelatex {path.name}")


LINE_NOTE = r"""The numbers are the mark's distance from the line, per 1000; minus is left. Each letter has the dot and the macron. In semibold italic the numbers are where the mark lands, so the shift K does not appear in them.
"""

INTRO = r"""\section*{Six capitals whose anchor disagreed between styles: before, and as decided (2026-12-29)}
\textbf{In the patch.} Anchor X before and now:\par\medskip
@TABLE@
\par\medskip
V, W and A have the mark at the vertex or apex, P and F below at the foot, P above at the centroid of its upper ink, as semibold B. The accents of Ṿ Ẉ Ṕ Ṗ and of the letters on A were moved to the anchors. Semibold italic A has 382, on the apex; the first version of this sheet proposed 369.

\textcolor{red}{Red line:} the part of the letter that the mark is measured from, along the slant: the vertex of V, the middle between the vertices of W, the apex of A, the foot of P and F, and for P above the centroid of the ink of its upper half. """ + LINE_NOTE

RECORD = (("V", "below", 92), ("W", "below", 66), ("P", "above", 104), ("A", "above", 88), ("P", "below", 104), ("F", "below", 104))


def write_sheet():
    moves = _parallel(_build_before)
    table = [r"\begin{tabular}{l" + "c" * 4 + r"}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for base, side, _ in RECORD:
        table.append(f"{base} {side} & " + " & ".join(
            str(old) if old == new else rf"{old} $\to$ \textbf{{{new}}}" for old, new in (moves[s, base, side] for s in STYLES)) + r"\\")
    body = [_head((r"\Before", "capbefore"), (r"\Middle", "capmiddle")),
            INTRO.replace("@TABLE@", "\n".join([*table, r"\bottomrule\end{tabular}"]))]
    for number, (base, side, size) in enumerate(RECORD, 1):
        rows = [("Before", "capbefore", "cgj", STYLES), (r"\textbf{Decided}", "now", "cgj", STYLES)]
        if (base, side) in (("P", "below"), ("F", "below")):
            rows.append(("Not chosen", "capmiddle", "cgj", STYLES))
        else:
            rows += [("Precomposed, before", "capbefore", "pre", STYLES), (r"\textbf{Precomposed, now}", "now", "pre", STYLES)]
        body.append(rf"\newpage\subsection*{{{number}. {base} {side}}}" + "\n" + _samples(base, side, rows, min(size, 82) if len(rows) == 4 else size)
                    + rf"\newpage\subsection*{{{number}. {base} {side}, the comparison fonts}}" + "\n" + _comparisons(base, side, 44) + "\n\n")
    _write(TEX_PATH, body)


ABOVE_INTRO = r"""\section*{W and F above, and their precomposed letters: before, and as decided (2026-12-29)}
\textbf{In the patch: the marks at the middle of the letter, in every style.} Anchor X before and now; how far each accent moved:\par\medskip
@TABLE@
\par\medskip
\begin{itemize}\itemsep0pt
\item \textbf{W} (section 1): in regular and the italic styles the marks were 24 to 26 left of the middle. Most comparison fonts have them between 10 left and 30 right of it.
\item \textbf{F} (section 3): regular was the outlier, 40 right. The comparison fonts are mostly 0 to 20 right.
\item \textbf{The precomposed letters} (sections 2, 3): Ŵ Ẅ Ẇ Ẃ Ẁ and Ḟ had their accents at uneven distances; they moved sideways to the anchors. Ẁ too went to its own anchor, not by Ŵ's amount as À by Â's: that would have left its grave 60 (regular) and 76 (semibold) left, further than in any comparison font.
\end{itemize}
An anchor within 6 of the middle was left as it was.

\textcolor{red}{Red line:} the middle of the letter's ink, along the slant. """ + LINE_NOTE


def write_above_sheet():
    moves = _parallel(_compare_above)
    table = [r"\begin{tabular}{l" + "c" * 4 + r"}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for base in "WF":
        table.append(f"{base} above & " + " & ".join(
            str(old) if old == new else rf"{old} $\to$ \textbf{{{new}}}" for old, new in (moves[s, base, "above"] for s in STYLES)) + r"\\")
    for char in W_ACCENTS + "Ḟ":
        table.append(f"accent of {char} & " + " & ".join(_number(moves[s, char]) for s in STYLES) + r"\\")
    rows = [("Before", "capbefore", "cgj", STYLES), (r"\textbf{Decided}", "now", "cgj", STYLES)]
    pre = [("Ḟ, before", "capbefore", "pre", STYLES), (r"\textbf{Ḟ, now}", "now", "pre", STYLES)]
    accents = [("before", "capbefore"), (r"\textbf{now}", "now")]
    _write(ABOVE_TEX_PATH, [
        _head((r"\Before", "capbefore")), ABOVE_INTRO.replace("@TABLE@", "\n".join([*table, r"\bottomrule\end{tabular}"])),
        r"\newpage\subsection*{1. W above}" + "\n" + _samples("W", "above", rows, 66),
        r"\newpage\subsection*{1. W above, the comparison fonts}" + "\n" + _comparisons("W", "above", 44),
        r"\newpage\subsection*{2. The precomposed letters on W}" + "\n" + _accents(W_ACCENTS, "above", accents, 54),
        r"\newpage\subsection*{3. F above}" + "\n" + _samples("F", "above", rows + pre, 82),
        r"\newpage\subsection*{3. F above, the comparison fonts}" + "\n" + _comparisons("F", "above", 44) + "\n"])
    for key, value in moves.items():
        print(*key, value)
