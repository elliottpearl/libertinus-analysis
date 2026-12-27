# feet_below_sheet.py
"""
Approved 2026-12-27 and in the patch; the sheet is a record. Run again, it would show the new regular R as the patch's.

Test sheet (2026-12-27): marks below R and the other letters that stand on two feet (K A h k n; H N X m measured only).

Question: in the italics, should the mark stand along the slant, as the patch has it, or straight below the middle of
the feet, where some of the designer's precomposed letters (Ṟ) have it? In regular, R's anchor (the metric candidate)
is a little right of the comparison fonts'.

Measure: the mark's middle from the middle of the feet, across the slant, per 1000. The feet are the outermost ink
between y 6 and 30. Zero is on the slanted axis through the feet's middle; a mark straight below the feet has a
positive value in an italic, its depth times tan(slant).

fonts/*-feetbelow.otf, test fonts, the patch with only below anchors' X changed: in the italic styles the drawn
letters' marks straight below the feet (fitted on U+0331); in regular R alone, at REGULAR_R. Brill is measured in memory and never drawn.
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

DRAWN, MEASURED = "RKAhkn", "RKAHXNhknm"
DOT, MACRON, CGJ = "\u0323", "\u0331", "\u034F"
ITALIC_STYLES, BELOW = ("italic", "semibold_italic"), 2
REGULAR_R = -25     # R's mark from the middle of the feet, proposed for regular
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
        if info.codepoint == 0 or pen.bounds is None or not pos.x_offset:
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
    """Write the test font; {letter: (x now, x moved)}."""
    path, lookup = patched(style), FONTS[style + "_patch"]["lookup_index"]
    measured, font = Feet(path, SLOPE[style]), TTFont(path)
    sub, cmap, out = find_mark_to_base_subtables(font, lookup)[0], font.getBestCmap(), {}
    for base in DRAWN if style in ITALIC_STYLES else "R":
        now, height = measured.composed(base, MACRON, CGJ)
        target = -height * SLOPE[style] if style in ITALIC_STYLES else REGULAR_R
        record, _ = get_base_record_for_glyph(sub, cmap[ord(base)])
        x, y = get_anchor_from_baserec(record, BELOW)
        out[base] = (x, round(x + target - now))
        set_anchor_in_baserec(record, BELOW, out[base][1], y)
    save_renamed(font, _test_path(style))
    return out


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
    """rows: (label, family command, kind); kind 'cgj' composed, 'pre' the precomposed letters only, 'text' as typed."""
    out = [r"\begin{tabular}{l" + "c@{\\hspace{6pt}}c@{\\hspace{16pt}}" * len(letters) + r"}\toprule"]
    for label, family, kind in rows:
        cells = []
        for base in letters:
            for mark in (DOT, MACRON):
                text = {"cgj": base + r"\cgj " + mark, "text": base + mark, "pre": PRECOMPOSED.get(base + mark, "")}[kind]
                cells.append(_cell(family + STYLE_TEX[style], text, size) if text else "")
        out.append(label + " & " + " & ".join(cells) + r"\\[5pt]" + (r"\midrule" if kind == "pre" and (label, family, kind) != rows[-1] else ""))
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _large(style, family, size=112):
    """Large letters with the macron, and a red line straight down from the middle of the feet."""
    measured, cells = Feet(patched(style), SLOPE[style]), []
    depth = size * .27
    for base in DRAWN:
        x = measured.middle(base) * size / 1000
        letter = rf"{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size}}}\selectfont {base}\cgj {MACRON}"
        cells.append(rf"\mbox{{\rlap{{\hspace{{{x:.2f}pt}}\textcolor{{red}}{{\rule[-{depth:.1f}pt]{{.5pt}}{{{depth:.1f}pt}}}}}}{{{letter}}}}}")
    return r"\hspace{14pt}".join(cells) + rf"\par\vspace{{{depth + 4:.0f}pt}}"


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
        for mark, label in ((DOT, "designer's dot"), (MACRON, "designer's macron")):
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
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\tabcolsep}{4pt}
\newcommand\cgj{\char"034F\relax}
""" + "\n".join((
    _family(r"\Patch", "LibertinusSerif", "Regular-patch.otf", "Semibold-patch.otf", "Italic-patch.otf", "SemiboldItalic-patch.otf"),
    r"\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]",
    r"\newfontfamily\Below{LibertinusSerif-Regular-feetbelow.otf}[Path=../fonts/, ItalicFont=LibertinusSerif-Italic-feetbelow.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-feetbelow.otf]",
    _family(r"\CGentium", "GentiumPlus", "Regular.ttf", "Bold.ttf", "Italic.ttf", "BoldItalic.ttf"),
    _family(r"\CNoto", "NotoSerif", "Regular.ttf", "Bold.ttf", "Italic.ttf", "BoldItalic.ttf"),
    _family(r"\CStix", "STIXTwoText", "Regular.ttf", "SemiBold.ttf", "Italic.ttf", "SemiBoldItalic.ttf"),
    _family(r"\CJunicode", "JunicodeTwoBeta", "Regular.otf", "Bold.otf", "Italic.otf", "BoldItalic.otf"),
    _family(r"\CPagella", "texgyrepagella", "regular.otf", "bold.otf", "italic.otf", "bolditalic.otf"))) + r"""
\begin{document}
"""

INTRO = r"""\section*{Marks below R and other letters on two feet (2026-12-27)}
\textbf{Recommended:}
\begin{enumerate}\itemsep0pt
\item \textbf{Italic styles: keep the patch's anchors} (sections 1 and 2). The marks stand along the slant, as in most of the comparison fonts. The alternative, straight below the middle of the feet, is what the designer's italic Ṟ and semibold italic Ṛ Ṟ come close to; among the comparison fonts only Noto Serif has its R there.
\item \textbf{Move the designer's accents of italic Ṟ and semibold italic Ṛ Ṝ Ṟ} to the patch's position, so that they agree with R + any other mark. The semibold italic ones are already proposed in \texttt{accent\_shift\_test\_sheet.pdf}; italic Ṟ would be added.
\item \textbf{Regular: R's anchor REGULAR} (section 3), 25 left of the middle of the feet. The patch has it at the middle.
\item \textbf{Not decided here: N below in semibold italic.} It is at +2, where italic N is at +57, the comparison fonts at +29 to +66, and the designer's Ṇ Ṉ at +11 and +28 (numbers, after section 2).
\end{enumerate}
In the numbers, 0 is the middle of the feet (left serif to the tip of the leg), measured along the slant, per 1000; minus is toward the left stem.

"""


def write_sheet():
    moves = {style: build_font(style) for style in ("regular", *ITALIC_STYLES)}
    old, new = moves["regular"]["R"]
    body = [HEAD, INTRO.replace("REGULAR", f"X {old} → {new}".replace("→", r"$\to$"))]
    comparison = [(name, family, "text") for name, family in COMPARISON]
    for number, style in enumerate(ITALIC_STYLES, 1):
        body.append(f"{'' if number == 1 else chr(92) + 'newpage'}\\subsection*{{{number}. {STYLE_LABEL[style]}}}\n"
                    r"The red line goes straight down from the middle of the feet." "\n\n\\textbf{Patch (recommended)}\n\n"
                    + _large(style, r"\Patch") + "\n\nStraight below\n\n" + _large(style, r"\Below"))
        body.append(r"\newpage" "\n")
        body.append(_samples(style, [(r"\textbf{Patch (recommended)}", r"\Patch", "cgj"), ("Straight below", r"\Below", "cgj"),
                                     ("Designer's precomposed", r"\Patch", "pre"), *comparison], size=34))
        body.append("\n\nAnchor X, patch and straight below: " + ", ".join(
            rf"{b} {a} / {c}" for b, (a, c) in moves[style].items()) + ".\n\n")
    body.append(r"\newpage\subsection*{Numbers, italic styles}" "\nThe dot below, except in the rows for the designer's macron. H X N m are measured only.\n\n")
    body.append(_table(ITALIC_STYLES, ITALICS, {s: ("straight below", DRAWN) for s in ITALIC_STYLES}))
    body.append("\n\n\\newpage\\subsection*{3. Regular and semibold}\nOnly regular R changes. Semibold is shown because its R (designer's anchor, reviewed) is already left of the middle.\n\n")
    body.append(_samples("regular", [(r"\textbf{R moved (recommended)}", r"\Below", "cgj"), ("Patch", r"\Patch", "cgj"),
                                     ("Designer's precomposed", r"\Patch", "pre"), *comparison], size=27))
    body.append("\n\n\\bigskip\n" + _samples("semibold", [("Semibold, patch", r"\Patch", "cgj"), ("Designer's precomposed", r"\Patch", "pre")], size=27))
    body.append("\n\n\\newpage\\subsection*{Numbers, roman styles}\n" + _table(("regular", "semibold"), ROMANS, {"regular": ("R moved", "R")}))
    body.append("\n\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex {TEX_PATH.name}")
    for style, letters in moves.items():
        print(style, letters)
