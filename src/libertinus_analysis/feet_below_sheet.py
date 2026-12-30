# feet_below_sheet.py
"""
Approved 2026-12-27 and in the patch; the sheet is a record. Run again, it would compare the patch with itself.

Test sheet: marks below the letters that stand on two feet (R K A H X N h k n drawn, m measured only).

Decided 2026-12-27 and in the patch: the marks stand along the slant in the italics, not straight below the feet; R below
in regular is 25 left of the middle of the feet; the accents of the precomposed R letters are moved to R's anchors. The sheet
shows these as the patch has them. It proposed N below in the italic styles, approved
with Ṇ Ṉ; semibold X, for which it has no proposal, was moved to the middle (354) the same day.

Measure: the mark's middle from the middle of the feet, across the slant, per 1000. The feet are the outermost ink
between y 6 and 30. N has a serif on its left foot only, so its reference is the middle between its two stems
(Feet.stems_middle), which is right of the middle of its feet in every font.

fonts/*-feetbelow.otf (italic styles), test fonts: the patch with N's below anchor at the middle between the stems.
Brill is measured in memory and never drawn.
"""

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .accent_shift_sheet import ITALICS, ROMANS, Measured, _number
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_inherit import (find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph,
                                    glyph_segments, intervals, set_anchor_in_baserec)
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX

DRAWN, MEASURED = "RKAHXNhkn", "RKAHXNhknm"
DOT, MACRON, CGJ = "\u0323", "\u0331", "\u034F"
ITALIC_STYLES, BELOW = ("italic", "semibold_italic"), 2
PRECOMPOSED = {"R" + DOT: "Ṛ", "R" + MACRON: "Ṟ", "K" + DOT: "Ḳ", "K" + MACRON: "Ḵ", "A" + DOT: "Ạ", "H" + DOT: "Ḥ",
               "N" + DOT: "Ṇ", "N" + MACRON: "Ṉ", "h" + DOT: "ḥ", "h" + MACRON: "ẖ", "k" + DOT: "ḳ", "k" + MACRON: "ḵ",
               "n" + DOT: "ṇ", "n" + MACRON: "ṉ", "m" + DOT: "ṃ"}
TEX_PATH = TEX_DIR / "feet_below_test_sheet.tex"


class Feet(Measured):
    """A font read for measuring marks against the feet."""

    def __init__(self, path, slope=None):
        super().__init__(path, slope)
        self.order = TTFont(path).getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def feet(self, base):
        segs = glyph_segments(self.glyphset, self.cmap[ord(base)])
        spans = [s for y in (6, 12, 20, 30) if (s := intervals(segs, self.slope, y / self.scale))]
        return min(a for s in spans for a, _ in s), max(b for s in spans for _, b in s)

    def middle(self, base):
        return sum(self.feet(base)) / 2

    def stems_middle(self, base="N"):
        """The middle between the axes of the two outer stems, halfway up the capital; across the slant."""
        spans = intervals(glyph_segments(self.glyphset, self.cmap[ord(base)]), self.slope, 320 / self.scale)
        return (sum(spans[0]) + sum(spans[-1])) / 4

    def drawn(self, char, base):
        """The precomposed letter's accent from the middle of the feet; None without the letter."""
        off = self.offset(char, "below")
        if off is None:
            return None
        boxes = self._boxes(base)
        centre = off / self.scale + (min(b[0] for b in boxes) + max(b[2] for b in boxes)) / 2
        return round((centre - self.middle(base)) * self.scale)

    def composed(self, base, mark, joiner=""):
        """(offset, height of the mark's middle) of base + mark as shaped; None if it becomes one glyph or has no mark."""
        buf = hb.Buffer()
        buf.add_str(base + joiner + mark)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        if len(buf.glyph_infos) < 2:
            return None
        info, pos = buf.glyph_infos[-1], buf.glyph_positions[-1]
        x = sum(p.x_advance for p in buf.glyph_positions[:-1]) + pos.x_offset
        pen = BoundsPen(self.glyphset)
        self.glyphset[self.order[info.codepoint]].draw(
            TransformPen(pen, (1, 0, -self.slope, 1, x - self.slope * pos.y_offset, pos.y_offset)))
        if info.codepoint == 0 or pen.bounds is None or not (pos.x_offset or pos.y_offset):
            return None
        x0, y0, x1, y1 = pen.bounds
        return ((x0 + x1) / 2 - self.middle(base)) * self.scale, (y0 + y1) / 2 * self.scale

    def text(self, base, mark):
        """The offset in ordinary text: the precomposed letter where the font has one, else the composed one."""
        char = PRECOMPOSED.get(base + mark)
        value = self.drawn(char, base) if char else None
        if value is None:
            result = self.composed(base, mark)
            value = None if result is None else round(result[0])
        return value


# ------------------------------------------------------------
# The test fonts
# ------------------------------------------------------------
def build_font(style):
    """Write the test font, N's below anchor at the middle between its stems; (x now, x moved)."""
    path, lookup = patched(style), FONTS[style + "_patch"]["lookup_index"]
    measured, font = Feet(path, SLOPE[style]), TTFont(path)
    record, _ = get_base_record_for_glyph(find_mark_to_base_subtables(font, lookup)[0], font.getBestCmap()[ord("N")])
    x, y = get_anchor_from_baserec(record, BELOW)
    target = measured.stems_middle() - measured.middle("N")
    moved = round(x + target - measured.composed("N", DOT, CGJ)[0])
    set_anchor_in_baserec(record, BELOW, moved, y)
    save_renamed(font, _test_path(style))
    return x, moved


def _test_path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-feetbelow.otf"


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
COMPARISON = (("Gentium Plus", r"\CGentium"), ("STIX Two", r"\CStix"), ("Pagella", r"\CPagella"), ("Junicode", r"\CJunicode"),
              ("Noto Serif", r"\CNoto"))


def _cell(tex, text, size):
    return rf"{{{tex}\fontsize{{{size}}}{{{size + 5}}}\selectfont {text}}}"


def _samples(style, rows, letters=DRAWN, size=34):
    """rows: (label, family command, kind); kind 'cgj' composed, 'N' composed for N alone, 'pre' the precomposed letters only, 'text' as typed."""
    out = [r"\begin{tabular}{l" + "c@{\\hspace{6pt}}c@{\\hspace{16pt}}" * len(letters) + r"}\toprule"]
    for label, family, kind in rows:
        cells = []
        for base in letters:
            for mark in (DOT, MACRON):
                text = {"cgj": base + r"\cgj " + mark, "text": base + mark, "pre": PRECOMPOSED.get(base + mark, ""),
                        "N": base + r"\cgj " + mark if base == "N" else ""}[kind]
                cells.append(_cell(family + STYLE_TEX[style], text, size) if text else "")
        out.append(label + " & " + " & ".join(cells) + r"\\[5pt]" + (r"\midrule" if kind == "pre" and (label, family, kind) != rows[-1] else ""))
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _lines(measured, base, size, tex, text):
    """The text with a red line from the middle of the feet, along the slant, and for N a blue one from between the stems."""
    depth, k = size * .27, size * measured.scale / 1000
    lines = "".join(
        rf"\fill[{colour}] ({x * k - .25:.2f}pt,0) -- ++(.5pt,0) -- ++({-depth * measured.slope:.2f}pt,-{depth:.1f}pt) -- ++(-.5pt,0) -- cycle;"
        for colour, x in (("red", measured.middle(base)), ("blue", measured.stems_middle() if base == "N" else None)) if x is not None)
    return (rf"\mbox{{\rlap{{\begin{{tikzpicture}}[overlay]{lines}\end{{tikzpicture}}}}"
            rf"{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}}}")


def _large(style, size=100):
    """The drawn letters, large, with the macron, as the patch has them."""
    measured = Feet(patched(style), SLOPE[style])
    cells = [_lines(measured, b, size, r"\Patch" + STYLE_TEX[style], rf"{b}\cgj {MACRON}") for b in DRAWN]
    return r"\hspace{12pt}".join(cells) + rf"\par\vspace{{{size * .3:.0f}pt}}"


def _n_strip(style, size=80):
    """N with the macron: the patch, moved, and the comparison fonts, labelled with the mark's distance from between the stems."""
    paths = {name: path for name, path in ITALICS if (name.split()[-1] in ("bold", "semibold")) == (style != "italic")}
    entries = [("Patch", r"\Patch", patched(style), rf"N\cgj {MACRON}"), (r"\textbf{Moved}", r"\Moved", _test_path(style), rf"N\cgj {MACRON}")]
    for name, family in COMPARISON:
        path = next(p for n, p in paths.items() if n.startswith(name))
        text = PRECOMPOSED["N" + MACRON]
        entries.append((name, family, f"fonts/{path}", text if ord(text) in TTFont(f"fonts/{path}").getBestCmap() else "N" + MACRON))
    letters, labels = [], []
    for label, family, path, text in entries:
        m = Feet(path, SLOPE[style] if family in (r"\Patch", r"\Moved") else None)
        offset = m.composed("N", MACRON, CGJ)[0] if "cgj" in text else m.text("N", MACRON)
        letters.append(_lines(m, "N", size, family + STYLE_TEX[style], text))
        labels.append(rf"{label} {_number(round(offset - (m.stems_middle() - m.middle('N')) * m.scale))}")
    return (r"\begin{tabular}{@{}" + "l@{\\hspace{20pt}}" * len(entries) + "}" + " & ".join(letters)
            + rf"\\[{size * .32:.0f}pt]" + " & ".join(labels) + r"\end{tabular}")


def _row(label, values):
    return label + " & " + " & ".join(_number(v) for v in values) + r"\\"


def _table(own_styles, fonts, extra):
    """Offsets of the dot (the macron for the precomposed macron rows), our fonts then the comparison fonts."""
    out = [r"{\small\begin{tabular}{l" + "r" * len(MEASURED) + r"}\toprule & " + " & ".join(MEASURED) + r"\\\midrule"]
    for style in own_styles:
        m = Feet(patched(style), SLOPE[style])
        name = STYLE_LABEL[style]
        out.append(_row(rf"\textbf{{{name}, patch}}", [round(m.composed(b, DOT, CGJ)[0]) for b in MEASURED]))
        if style in extra:
            t = Feet(_test_path(style), SLOPE[style])
            out.append(_row(rf"{name}, {extra[style][0]}",
                            [round(t.composed(b, DOT, CGJ)[0]) if b in extra[style][1] else None for b in MEASURED]))
        for mark, label in ((DOT, "precomposed, dot"), (MACRON, "precomposed, macron")):
            out.append(_row(f"{name}, {label}", [m.drawn(PRECOMPOSED[b + mark], b) if b + mark in PRECOMPOSED else None
                                                 for b in MEASURED]))
        out.append(r"\midrule")
    for name, path in fonts:
        m = Feet(f"fonts/{path}")
        out.append(_row(name, [m.text(b, DOT) for b in MEASURED]))
    return "\n".join([*out, r"\bottomrule\end{tabular}}"])


def _family(command, name, regular, bold, italic, bolditalic):
    return (rf"\newfontfamily{command}{{{name}-{regular}}}[Path=../fonts/, BoldFont={name}-{bold}, "
            rf"ItalicFont={name}-{italic}, BoldItalicFont={name}-{bolditalic}]")


HEAD = r"""% Generated by run_feet_below_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{booktabs}\usepackage{tikz}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\tabcolsep}{4pt}
\newcommand\cgj{\char"034F\relax}
""" + "\n".join((
    _family(r"\Patch", "LibertinusSerif", "Regular-patch.otf", "Semibold-patch.otf", "Italic-patch.otf", "SemiboldItalic-patch.otf"),
    r"\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]",
    r"\newfontfamily\Moved{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, ItalicFont=LibertinusSerif-Italic-feetbelow.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-feetbelow.otf]",
    _family(r"\CGentium", "GentiumPlus", "Regular.ttf", "Bold.ttf", "Italic.ttf", "BoldItalic.ttf"),
    _family(r"\CNoto", "NotoSerif", "Regular.ttf", "Bold.ttf", "Italic.ttf", "BoldItalic.ttf"),
    _family(r"\CStix", "STIXTwoText", "Regular.ttf", "SemiBold.ttf", "Italic.ttf", "SemiBoldItalic.ttf"),
    _family(r"\CJunicode", "JunicodeTwoBeta", "Regular.otf", "Bold.otf", "Italic.otf", "BoldItalic.otf"),
    _family(r"\CPagella", "texgyrepagella", "regular.otf", "bold.otf", "italic.otf", "bolditalic.otf"))) + r"""
\begin{document}
"""

INTRO = r"""\section*{Marks below letters on two feet: R K A H X N h k n (redrawn 2026-12-27)}
\textbf{Recommended:}
\begin{enumerate}\itemsep0pt
\item \textbf{N below in semibold italic: anchor SEMI}, the middle between its two stems (section 1). The mark is now 27 left of it; the designer's own Ṉ is within 1 of it.
\item \textbf{N below in italic: anchor ITAL}, by the same measure. The mark is now 18 right of it. This one is less clear: the designer's Ṇ Ṉ are as far right as the anchor, and would then have to move too.
\end{enumerate}
\textbf{H and X need no change in the italic styles:} they are within the comparison fonts' range, or 2 outside it (section 2). \textbf{X below in semibold} is 36 left of the middle, where the comparison romans are 0 to 15 left (section 3); no proposal yet.

\textbf{Decided 2026-12-27, shown here as the patch has it:} in the italics the marks stand along the slant, not straight below the feet; regular R is 25 left of the middle of the feet; the accents of Ṛ Ṝ Ṟ are at R's anchors.

\textcolor{red}{Red line:} from the middle of the feet, along the slant. \textcolor{blue}{Blue line, N only:} from the middle between the two stems. A mark centred on a line is at 0 for it; numbers are per 1000, minus is left.

"""

N_NOTE = r"""\subsection*{1. N below in the italic styles}
N has a serif on its left foot and only a point on its right, so the middle of its feet is too far left as a reference: every comparison font has the mark right of it. The middle of the whole letter does not serve either: in semibold italic the upper left serif reaches 60 further left than the lower one. The middle between the two stems depends on no serif. Regular and semibold N have the mark 5 and 6 left of the middle between the stems. Below: the macron's distance from the blue line.

"""


def write_sheet():
    moves = {style: build_font(style) for style in ITALIC_STYLES}
    body = [HEAD, INTRO, N_NOTE]
    for key, style in (("ITAL", "italic"), ("SEMI", "semibold_italic")):
        body[1] = body[1].replace(key, r"X {} $\to$ {}".format(*moves[style]))
    for style in reversed(ITALIC_STYLES):
        body.append(rf"\textbf{{{STYLE_LABEL[style]}}}\par\vspace{{4pt}}" + "\n" + _n_strip(style) + "\n\n\\bigskip\n")
    comparison = [(name, family, "text") for name, family in COMPARISON]
    pre = ("Precomposed, patch", r"\Patch", "pre")
    body.append("\\newpage\\subsection*{2. All the letters, italic styles}\n")
    for style in ITALIC_STYLES:
        body.append(rf"\textbf{{{STYLE_LABEL[style]}, patch}}\par" + "\n" + _large(style) + "\n\n\\bigskip\n")
    for style in ITALIC_STYLES:
        body.append(rf"\newpage\textbf{{{STYLE_LABEL[style]}}}\par\medskip" + "\n" + _samples(
            style, [("Patch", r"\Patch", "cgj"), (r"\textbf{N moved}", r"\Moved", "N"), pre, *comparison], size=30) + "\n\n")
    note = "The dot below, except in the rows for the precomposed macron; all from the middle of the feet, N too.\n\n"
    body.append("\\newpage\\subsection*{Numbers, italic styles}\n" + note)
    body.append(_table(ITALIC_STYLES, ITALICS, {s: ("N moved", "N") for s in ITALIC_STYLES}))
    body.append("\n\n\\newpage\\subsection*{3. Roman styles}\nNothing is proposed here.\n\n")
    for style in ("regular", "semibold"):
        body.append(rf"\textbf{{{STYLE_LABEL[style]}, patch}}\par" + "\n" + _large(style) + "\n\n\\bigskip\n")
    for style in ("regular", "semibold"):
        body.append(rf"\newpage\textbf{{{STYLE_LABEL[style]}}}\par\medskip" + "\n"
                    + _samples(style, [("Patch", r"\Patch", "cgj"), pre, *comparison], size=27) + "\n\n")
    body.append("\\newpage\\subsection*{Numbers, roman styles}\n" + note + _table(("regular", "semibold"), ROMANS, {}))
    body.append("\n\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex {TEX_PATH.name}")
    print(moves)
