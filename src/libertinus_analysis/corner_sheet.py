"""
Test sheet for the corner rule (stage 7d, font_patching_corneranchors.py):
U+031A (left angle above, IPA unreleased stop) on the lowercase stops, the
patched fonts against the original fonts and Gentium Plus, in the four
styles; the measured placement (nearest ink distance, foot against the
x-height); and U+031A on the other letters, where the patch changes semibold
italic's mark anchor and gives semibold a corner class.

Writes tex/corner_test_sheet.tex (no fonts). Run after run_patch_font.py.
"""

import math
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_patching_corneranchors import FLOOR_DISTANCE, MIN_DISTANCE, STOPS
from .font_patching_inherit import glyph_points

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
LABEL = {"regular": "regular", "italic": "italic", "semibold": "semibold", "semibold_italic": "semibold italic"}
SWITCH = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
GENTIUM = {"regular": "GentiumPlus-Regular.ttf", "italic": "GentiumPlus-Italic.ttf",
           "semibold": "GentiumPlus-Bold.ttf", "semibold_italic": "GentiumPlus-BoldItalic.ttf"}
OUT = Path("tex/corner_test_sheet.tex")
LETTERS = list(range(0x41, 0x5B)) + list(range(0x61, 0x7B))


class Font:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.order = self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self.scale = 1000 / self.tt["head"].unitsPerEm
        self.xh = max(y for _, y in glyph_points(self.gs, self.cmap[0x78]))

    def measure(self, cp):
        """(nearest ink distance, mark foot - x-height), in 1000 units; None if unattached or missing."""
        if cp not in self.cmap:
            return None
        buf = hb.Buffer()
        buf.add_codepoints([cp, 0x031A])
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {})
        info, pos = buf.glyph_infos, buf.glyph_positions
        # a zero-width mark with no offset is unattached; Gentium's U+031A is a spacing
        # glyph (advance 701), placed by its advance, not by GPOS
        if len(info) != 2 or (pos[1].x_offset == 0 and pos[1].y_offset == 0 and pos[1].x_advance == 0):
            return None
        ox = pos[0].x_advance + pos[1].x_offset
        oy = pos[1].y_offset
        base = glyph_points(self.gs, self.order[info[0].codepoint])[::2]
        mark = [(x + ox, y + oy) for x, y in glyph_points(self.gs, self.order[info[1].codepoint])[::2]]
        dist = min(math.hypot(a - c, b - d) for a, b in base for c, d in mark)
        foot = min(y for _, y in mark) - self.xh
        return round(dist * self.scale), round(foot * self.scale)


def fmt(m):
    return "--" if m is None else f"{m[0]} / {m[1]:+d}"


def combos(cps, sep=r"\hspace{0.9em}"):
    return sep.join(f'\\char"{cp:04X}\\char"031A' for cp in cps)


def write_corner_sheet():
    fonts = {}
    for s in STYLES:
        fonts[("patch", s)] = Font(FONTS[f"{s}_patch"]["path"])
        fonts[("orig", s)] = Font(FONTS[s]["path"])
        fonts[("gentium", s)] = Font(Path("fonts") / GENTIUM[s])

    L = [r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{longtable}\usepackage{array}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\FOrig[Path=../fonts/, UprightFont=LibertinusSerif-Regular.otf, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]{Libertinus original}
\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{Gentium Plus}
\begin{document}
\section*{Left angle above U+031A on the stops: the corner rule}

\textbf{In the patch (stage 7d, 2026-12-23).} Each lowercase stop gets a top-right corner anchor for U+031A (p\char"031A, IPA unreleased) that places the mark as regular's designer anchors do on lowercase letters:
the foot of the mark's ink on the x-height, and the mark as far left as it can go with its ink """ + str(MIN_DISTANCE) + r""" units from the letter's ink (nearest distance between the outlines).
Since 2026-12-24 the distance is reduced, down to """ + str(FLOOR_DISTANCE) + r""", where the mark would run into a following bracket (d ʔ, hooked letters; t in the semibold styles).
The designer's lowercase anchors in regular put the foot on the x-height (7 below it, b d h included) and leave a median distance of 106 (capitals 90; single letters from 42 on d to 216 on q).
So the mark's top stroke may overhang a short letter, well above it, and the mark clears an ascender, a hook at the top (ɗ ɠ ƈ ʠ) or an arm (k).
Semibold had no corner class: the patch adds one (class 5) for U+031A. Semibold italic's mark anchor is refitted (below).

Gentium Plus has no anchor for U+031A: it is a spacing glyph, drawn after the letter with its foot 63 above the x-height (in 1000 units), so it collides with the hooks at the top (ɗ ɠ ʛ ƈ ʠ: distance 0--2) and stands far from a letter whose right side is low (b c p).
Libertinus places it lower, as the designer did, and fits the distance to each letter.
"""]

    L.append(r"\subsection*{The stops}")
    for s in STYLES:
        L.append(rf"\textbf{{{LABEL[s]}}}\par")
        L.append(r"\begin{tabular}{@{}>{\footnotesize}l l@{}}")
        L.append(rf"patched & {{\Large{SWITCH[s]} {combos(STOPS)}}} \\[6pt]")
        L.append(rf"original & {{\FOrig\Large{SWITCH[s]} {combos(STOPS)}}} \\[6pt]")
        L.append(rf"Gentium Plus & {{\FGentium\large{SWITCH[s]} {combos(STOPS)}}} \\")
        L.append(r"\end{tabular}\par\medskip")

    L.append(r"""\subsection*{Measured}
Each cell: the nearest distance between the mark's ink and the letter's ink / the mark's foot against the x-height (top of x's ink), in 1000 units; -- the mark is not attached (no anchor) or the letter is missing.
Gentium's semibold columns are Gentium Plus Bold.

\begin{longtable}{@{}l""" + " >{\\footnotesize}r" * 12 + r"""@{}}
""" + " & " + " & ".join(rf"\multicolumn{{3}}{{c}}{{{LABEL[s]}}}" for s in STYLES) + r""" \\
 """ + " & patched & original & Gentium" * 4 + r""" \\ \hline
\endhead""")
    for cp in STOPS:
        cells = []
        for s in STYLES:
            for w in ("patch", "orig", "gentium"):
                cells.append(fmt(fonts[(w, s)].measure(cp)))
        L.append(f"{chr(cp)} & " + " & ".join(cells) + r" \\")
    L.append(r"\end{longtable}")

    L.append(r"""\newpage
\subsection*{The other letters}
The corner rule sets only the stops. The other designer anchors are kept, with two changes:

\textbf{Semibold italic.} The designer's mark anchor was regular's (18, 580), but the outline is drawn 223 units left and 112 higher than regular's, so the mark landed over the middle of the letter.
The curated mark anchor (\texttt{data/fontanchors\_human/semibold\_italic.py}) is fitted so that the designer's corner anchors, most of them regular's verbatim, put the mark where regular does: the median shift over the 32 letters of A--Z a--z with a corner anchor in both styles, 297 right and 112 down.

\textbf{Semibold.} U+031A was in the designer's second above class, and after the merge in stage 1 it attached at the above anchor. It is now in the new corner class, which only the stops have, so on other letters it is not positioned: it is drawn after the letter.
""")
    for s, note in (("regular", "regular (reference)"), ("semibold_italic", "semibold italic"), ("semibold", "semibold")):
        L.append(rf"\textbf{{{note}}}\par")
        row = combos(LETTERS, sep=r"\hspace{0.5em}")
        L.append(r"\begin{tabular}{@{}>{\footnotesize}l l@{}}")
        L.append(rf"patched & {{\Large{SWITCH[s]} {row}}} \\[6pt]")
        L.append(rf"original & {{\FOrig\Large{SWITCH[s]} {row}}} \\")
        L.append(r"\end{tabular}\par\medskip")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
