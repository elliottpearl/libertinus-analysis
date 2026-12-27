# accent_shift_sheet.py
"""
Test sheet (2026-12-26, proposal): precomposed letters whose accent moves sideways to where the patched anchors put
the same accent on the same letter. The accent keeps the designer's drawing and height, so that it stays level with the
letters that are not moved (Ī with Ā Ē Ō Ū, Ṭ with Ḥ Ṣ); only its middle, across the slant, moves (dx of the
precomposed redraw sheet).

Groups: nine capitals with an accent below in semibold italic (after Ḓ Ḙ Ḽ Ṋ Ṱ Ṷ Ḍ); every I, above and below; every i,
above; ĺ in semibold italic; Ḓ ḓ in the styles where they are off. Not proposed: i and l below, whose anchors in the
italics are open (TODO.md, "Letters the stem-axis rule leaves to a human").

fonts/*-accentshift.otf, test fonts: the patch with the moved accents. Not in the patch.
"""

import math

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_hinting import fix_bowl_hints, hint_new_glyphs
from .font_naming import save_renamed
from .font_patching_dotoutlines import _contours, _replay, _write
from .font_patching_inherit import glyph_segments, intervals
from .kerning_sheet import patched
from .precomposed_redraw import _contour_bounds
from .precomposed_redraw_report import SLOPE, STYLES, STYLE_LABEL, STYLE_TEX, Style, decompose

SI = ("semibold_italic",)
NINE, I_ABOVE, I_BELOW, SMALL_I = "ḚỴṬẒỤỰṚṜṞ", "ÌÍÎÏĨĪĬǏȈȊỈḮ", "ỊḬ", "ìíîïĩīĭǐȉȋỉḯ"
GROUPS = (("nine", NINE, SI, "below"), ("I", I_ABOVE, STYLES, "above"), ("I below", I_BELOW, STYLES, "below"),
          ("i", SMALL_I, STYLES, "above"), ("l", "ĺ", SI, "above"),
          ("D", "Ḓ", ("regular", "semibold"), "below"), ("D", "ḓ", STYLES, "below"))
# In the roman styles the patched grave lands right of where any comparison font but Pagella has it on i:
# ì and ȉ move only as far as î does.
WITH_CIRCUMFLEX = {"ì": "î", "ȉ": "î"}
ROMAN = ("regular", "semibold")
TEX_PATH = TEX_DIR / "accent_shift_test_sheet.tex"


def _dx(style, char, side):
    if char in WITH_CIRCUMFLEX and style.key in ROMAN:
        char = WITH_CIRCUMFLEX[char]
    result = style.compare(ord(char), decompose(ord(char)))
    (dx,) = [r[2] for r in result.rows if r[1] == side]
    return dx


def shift(style, char, side, dx):
    """Move the accents on one side of the letter by dx, in style.ttfont. The rest of the glyph stays."""
    name, text = style.cmap[ord(char)], decompose(ord(char))
    base = style.shape(text[0] + "\u034F" + ("\u0302" if side == "above" else "\u0331"))[0][0]
    _, low, _, high = _contour_bounds(list(_contours(style.glyphset, base)))
    contours = [(c, _contour_bounds([c])) for c in _contours(style.glyphset, name)]
    move = [b[1] >= high - 8 if side == "above" else b[3] <= low + 8 for _, b in contours]
    if not any(move):
        raise ValueError(f"{style.key} {char}: no accent {side}")

    def draw(pen):
        for (contour, _), moves in zip(contours, move):
            _replay([(op, tuple((x + dx, y) for x, y in args)) for op, args in contour] if moves else contour)(pen)
    _write(style.ttfont, name, draw)


def build_fonts():
    """The test fonts; {(style, letter): dx}."""
    moves = {}
    for key in STYLES:
        source, style = Style(key), Style(key)
        for _, chars, styles, side in GROUPS:
            if key in styles:
                for char in chars:
                    moves[key, char] = _dx(source, char, side)
                    shift(style, char, side, moves[key, char])
        font, _ = hint_new_glyphs(style.ttfont, lambda font: fix_bowl_hints(font, key))
        save_renamed(font, f"fonts/LibertinusSerif-{FILES[key]}-accentshift.otf")
    return moves


# ------------------------------------------------------------
# The comparison fonts (Brill is measured only, never drawn)
# ------------------------------------------------------------
ROMANS = (("Brill", "Brill-Roman.ttf"), ("Brill bold", "Brill-Bold.ttf"), ("Gentium Plus", "GentiumPlus-Regular.ttf"),
          ("Gentium Plus bold", "GentiumPlus-Bold.ttf"), ("Noto Serif", "NotoSerif-Regular.ttf"),
          ("Noto Serif bold", "NotoSerif-Bold.ttf"), ("STIX Two", "STIXTwoText-Regular.ttf"),
          ("STIX Two semibold", "STIXTwoText-SemiBold.ttf"), ("Junicode", "JunicodeTwoBeta-Regular.otf"),
          ("Junicode bold", "JunicodeTwoBeta-Bold.otf"), ("Pagella", "texgyrepagella-regular.otf"),
          ("Pagella bold", "texgyrepagella-bold.otf"))
ITALICS = (("Brill", "Brill-Italic.ttf"), ("Brill bold", "Brill-BoldItalic.ttf"), ("Gentium Plus", "GentiumPlus-Italic.ttf"),
           ("Gentium Plus bold", "GentiumPlus-BoldItalic.ttf"), ("Noto Serif", "NotoSerif-Italic.ttf"),
           ("Noto Serif bold", "NotoSerif-BoldItalic.ttf"), ("STIX Two", "STIXTwoText-Italic.ttf"),
           ("STIX Two semibold", "STIXTwoText-SemiBoldItalic.ttf"), ("Junicode", "JunicodeTwoBeta-Italic.otf"),
           ("Junicode bold", "JunicodeTwoBeta-BoldItalic.otf"), ("Pagella", "texgyrepagella-italic.otf"),
           ("Pagella bold", "texgyrepagella-bolditalic.otf"))


class Measured:
    """A font read for measuring: accent places per 1000 units, across the slant."""

    def __init__(self, path, slope=None):
        font = TTFont(path)
        self.glyphset, self.cmap = font.getGlyphSet(), font.getBestCmap()
        self.slope = math.tan(math.radians(-font["post"].italicAngle)) if slope is None else slope
        self.scale = 1000 / font["head"].unitsPerEm

    def _boxes(self, char):
        pen = DecomposingRecordingPen(self.glyphset)
        self.glyphset[self.cmap[ord(char)]].draw(pen)
        contours, current = [], []
        for op, args in pen.value:
            current.append((op, args))
            if op in ("closePath", "endPath"):
                contours.append(current)
                current = []
        out = []
        for contour in contours:
            bounds = BoundsPen(None)
            _replay(contour)(TransformPen(bounds, (1, 0, -self.slope, 1, 0, 0)))
            out.append(bounds.bounds)
        return out

    def _stem(self, char, height):
        """The middle of the widest ink span halfway up the letter."""
        spans = intervals(glyph_segments(self.glyphset, self.cmap[ord(char)]), self.slope, height / 2)
        left, right = max(spans, key=lambda s: s[1] - s[0])
        return (left + right) / 2

    def offset(self, char, side, from_stem=False):
        """The accent's middle from the middle of the letter's ink (or from the stem's axis); None if it cannot be measured."""
        base = {"i": "ı"}.get(decompose(ord(char))[0], decompose(ord(char))[0])
        if ord(char) not in self.cmap or ord(base) not in self.cmap:
            return None
        plain = self._boxes(base)
        low, high = min(b[1] for b in plain), max(b[3] for b in plain)
        margin = 8 / self.scale
        accent, letter = [], []
        for box in self._boxes(char):
            on = box[1] >= high - margin if side == "above" else box[3] <= low + margin
            (accent if on else letter).append(box)
        if not accent or not letter:
            return None
        left = min(b[0] for b in plain)
        middle = (left + max(b[2] for b in plain)) / 2
        if from_stem:
            middle = self._stem(base, high)
        middle += min(b[0] for b in letter) - left
        return round(((min(b[0] for b in accent) + max(b[2] for b in accent)) / 2 - middle) * self.scale)


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _number(value):
    return "" if value is None else f"{value:+d}".replace("-", "$-$")


def _table(chars, side, fonts, from_stem=False):
    """Rows of offsets: our own fonts first (name, path, slope), then the comparison fonts."""
    out = [r"{\small\begin{tabular}{l" + "r" * len(chars) + r"}\toprule & " + " & ".join(chars) + r"\\\midrule"]
    for name, path, slope, own in fonts:
        measured = Measured(path, slope)
        cells = " & ".join(_number(measured.offset(c, side, from_stem)) for c in chars)
        out.append((r"\textbf{" + name + "}" if own else name) + " & " + cells + r"\\" + (r"\midrule" if own == "last" else ""))
    return "\n".join([*out, r"\bottomrule\end{tabular}}"])


def _own(style):
    return (("Now", patched(style), SLOPE[style], "own"),
            ("Moved", f"fonts/LibertinusSerif-{FILES[style]}-accentshift.otf", SLOPE[style], "last"))


def _others(fonts):
    return tuple((name, f"fonts/{path}", None, "") for name, path in fonts)


def _rows(chars, styles, moves, size=30, extra=()):
    """Per style: the letters now, moved, and by how much."""
    out = [r"\begin{tabular}[t]{ll" + "c" * len(chars) + r"}\toprule"]
    for style in styles:
        tex = STYLE_TEX[style]
        for family, label in (("", "now"), (r"\Moved", "moved")):
            cells = " & ".join(f"{{{family}\\fontsize{{{size}}}{{{size + 6}}}\\selectfont{tex} {c}}}" for c in chars)
            out.append(f"{STYLE_LABEL[style] if label == 'now' else ''} & {label} & {cells}\\\\[6pt]")
        if any((style, c) in moves for c in chars):
            out.append(" & \\textcolor{dim}{dx} & " + " & ".join(
                r"{\small\textcolor{dim}{" + _number(moves.get((style, c))) + "}}" for c in chars) + r"\\[4pt]")
    for label, style, family in extra:
        out.append(r"\midrule " + label + " & & " + " & ".join(
            f"{{{family}\\fontsize{{{size}}}{{{size + 6}}}\\selectfont{STYLE_TEX[style]} {c}}}" for c in chars) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _words(words, styles):
    out = [r"\begin{longtable}{lll}\toprule & now & moved\\\midrule\endhead"]
    for style in styles:
        out.append(f"{STYLE_LABEL[style]} & {{\\Large{STYLE_TEX[style]} {words}}} & {{\\Moved\\Large{STYLE_TEX[style]} {words}}}\\\\[3pt]")
    return "\n".join([*out, r"\bottomrule\end{longtable}"])


HEAD = r"""% Generated by run_accent_shift_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}\setlength{\tabcolsep}{5pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\Moved{LibertinusSerif-Regular-accentshift.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-accentshift.otf, ItalicFont=LibertinusSerif-Italic-accentshift.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-accentshift.otf]
\definecolor{dim}{RGB}{120,120,120}
\begin{document}
\section*{Accents moved sideways: nine capitals, I, i, ĺ, Ḓ ḓ (proposal, 2026-12-26)}
"""


def write_sheet():
    moves = build_fonts()
    body = [HEAD, r"""\textbf{Recommended:} move the accents shown here to where the patched anchors put them. Only sideways: each accent keeps the designer's drawing and height, so Ī stays level with Ā Ē Ō Ū, and Ṭ with Ḥ Ṣ. dx is the move, across the slant.

\begin{enumerate}\itemsep0pt
\item \textbf{Ḛ Ỵ Ṭ Ẓ Ụ Ự Ṛ Ṝ Ṟ, semibold italic} (section 1). The designer's accents are further right than in nearly every comparison font; the patch's places are within their range.
\item \textbf{I, above and below, all styles} (section 2). Every comparison font centres these accents on the stem. In regular hardly anything moves; in italic Ì and Ǐ move most.
\item \textbf{i, above, all styles} (section 3). In the roman styles nearly all of the designer's accents are 12 to 23 left of where the patch puts them, on the stem, as i's own dot is. ì and ȉ move only as far as î.
\item \textbf{ĺ in semibold italic, and Ḓ ḓ} (section 4), where the designer's accent is too far left. The other letters with a circumflex below stay.
\end{enumerate}
\textbf{Not proposed:} i and l with an accent below (ị ḭ ḷ ḻ ḽ, end of section 4).

The below anchors of U, Y and semibold D are corrected first (approved 2026-12-26, in the patch); the accents of Ụ Ự Ỵ Ḓ move to them.

\newpage\subsection*{1. Nine capitals, semibold italic}
"""]
    body.append(_rows(NINE, SI, moves, extra=(("Italic", "italic", ""),)))
    body.append("\n\nThe accent's middle from the middle of the letter, across the slant (per 1000), in the italic and bold italic of each font:\n\n")
    body.append(_table(NINE, "below", (*_own("semibold_italic"), ("Our italic", patched("italic"), SLOPE["italic"], ""), *_others(ITALICS))))

    body.append("\n\n\\newpage\\subsection*{2. I, above and below}\n")
    body.append(_rows(I_ABOVE + I_BELOW, STYLES, moves, 26))
    body.append(_words("Ìsola, Île, Ísland, ĪTIS, ĬN, ĨRA, ǏN, İstanbul, Ịgbo", STYLES))

    body.append("\n\n\\newpage\\subsection*{3. i, above}\n")
    body.append(_rows(SMALL_I, STYLES, moves, 26))
    body.append(_words("così, île, naïf, aquí, vīta, mĩ, fíl, lîl, fï", STYLES))
    body.append(r"""

\textbf{Needs kerning with it.} The move brings some accents closer to the next letter. In semibold italic fï would touch (ʃï already does), and in semibold ï] comes very close. The patch would move the accents before its kerning stage, with a small kern for these pairs: now and moved, {\Large\bfseries ï] ĩ] í]\quad{\Moved ï] ĩ] í]}\quad\itshape fï ʃï\quad{\Moved fï ʃï}}
""")
    body.append("\n\n\\newpage\nThe accent's middle from the stem's axis, across the slant (per 1000). Left, regular with the roman fonts; right, italic with the italic fonts.\n\n")
    chars = "îïĩīĭìíỉ"
    body.append(_table(chars, "above", (*_own("regular"), *_others(ROMANS)), True) + r"\hfill")
    body.append(_table(chars, "above", (*_own("italic"), *_others(ITALICS)), True))

    body.append("\n\n\\newpage\\subsection*{4. ĺ in semibold italic; Ḓ ḓ}\n")
    body.append(_rows("Ḓḓ", STYLES, moves) + r"\hspace{3cm}" + _rows("ĺ", SI, moves, extra=(("Italic", "italic", ""),)))
    body.append("\n\nThe accent's middle from the middle of the letter:\n\n")
    chars = "ḒḘḼṊṰṶḓḙḽṋṱṷ"
    body.append(_table(chars, "below", (*_own("regular"), ("Our semibold, now", patched("semibold"), 0, ""),
                                       ("Our semibold, moved", "fonts/LibertinusSerif-Semibold-accentshift.otf", 0, ""), *_others(ROMANS))))
    body.append("\n\n\\subsection*{Not proposed: i and l below}\n"
                "In the roman styles these accents are within 7 of the stem, except semibold ḻ ($-20$). In the italics the patch would have them on the stem, but Brill, STIX Two and Noto Serif (except ị) put them under the middle of the foot, 32 to 80 right of the stem; Gentium Plus is 6 to 19 right. The anchors of i ı l below are open for that reason, so moving the precomposed letters to them now would be premature. From the stem's axis:\n\n")
    body.append(_table("ịḭḷḻḽ", "below", (("Italic", patched("italic"), SLOPE["italic"], "own"),
                                          ("Semibold italic", patched("semibold_italic"), SLOPE["semibold_italic"], "last"), *_others(ITALICS)), True))
    body.append("\n\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex accent_shift_test_sheet.tex")
