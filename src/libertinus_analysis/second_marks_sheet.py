# second_marks_sheet.py
"""
Test sheet: the macron and the capital diaeresis as second marks in regular (proposal of 2026-12-31), nearer and further from the first
mark than in the other styles. Letters, and their marks alone, drawn from the outlines as HarfBuzz places them. Test fonts by
accent_proposal.build(); the rule is SECOND_RAISE in font_patching_marktomark.py.
"""

import math

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from .accent_proposal import PATCH, REST, Proposal, _sample, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .font_patching_accents import SLOPE, _contour_bounds, _middle, _shifted
from .font_patching_dotoutlines import _contours
from .font_patching_nestedcaron import points
from .kerning_sheet import patched
from .precomposed_redraw_report import STYLE_LABEL, STYLES

RAISE = {"regular": {"uni0304": 18, "dieresis.cap": -16}}
PROPOSAL = Proposal("secondmarks", "second_marks_test_sheet", "run_second_marks_sheet", "", [], (), second_raise=RAISE)
SCALE = 125   # points per 1000 units

INTRO = r"""\section*{Second marks in regular: macron and capital diaeresis (proposal, 2026-12-31)}
\textbf{Recommended:} both changes. They can be decided separately. They move a mark only where it is the second one above a letter.
\begin{enumerate}\itemsep0pt
\item \textbf{Macron, regular:} 18 higher as a second mark, on lowercase and capitals. Its gap to the first mark is then 61 on lowercase and 81 on capitals (now 43 and 63); the other styles have 60 to 63 and 80 to 83. Regular's macron hangs lower over a plain letter too (ō), and the stacking rule repeats that where there is less room.
\item \textbf{Capital diaeresis, regular:} 16 lower as a second mark. Its gap is then @DIAERESIS@ on Ṻ Ṏ (now 50 and 53); the other styles have 34 to 37. Letters with an ascender (b d h l) use the same flat diaeresis, and get the same change.
\end{enumerate}
\textbf{Unchanged:} a macron or diaeresis that is the only mark (ō, Ü), the lowercase diaeresis (ṻ ṏ: 43 to 55), and the other three styles.

\textbf{How to read it.} Each cell has the letter, then its marks alone, larger; the number is the nearest gap between the two marks, per 1000. The mark that moves is \textcolor{red}{red}. The last row of each table (in part 2 the last two) is a letter without a precomposed form, which gets the same change. \textbf{Not in the patch.} The test fonts are the whole patch with these changes.
"""

GROUPS = (("1. Macron second, lowercase", ("ȱ", "ȭ", "ȫ", "ǟ", "ǡ", "ǖ", "ɔ\u0308\u0304")), ("1. Macron second, capitals", ("Ȱ", "Ȭ", "Ȫ", "Ǟ", "Ǡ", "Ǖ", "Ɔ\u0303\u0304")),
          ("2. Diaeresis second, capitals", ("Ṻ", "Ṏ", "Ē\u0308", "Ɔ\u0304\u0308")))
WORDS = "ȱ ō ǡ ā ǟ ȭ ȫ, pǟva, jȱvā, tȭlpa, nǖ, lǖ, ɔ\u0303\u0304 ɛ\u0308\u0304, ȰRA, ȬRA, ǞVA, NǕ, ṺRA, ṎRA"


class Marks:
    """The first and second marks of a text with one letter, as the font places them."""

    fonts = {}

    def __init__(self, file, style, text):
        if file not in self.fonts:
            self.fonts[file] = TTFont(file).getGlyphSet(), hb.Font(hb.Face(hb.Blob.from_file_path(str(file))))
        glyphs, font = self.fonts[file]
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(font, buffer)
        x, placed = 0, []
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
            placed.append([_shifted(c, x + pos.x_offset, pos.y_offset) for c in _contours(glyphs, font.glyph_to_string(info.codepoint))])
            x += pos.x_advance
        self.slope, self.high = SLOPE[style], placed[-1]
        letter = [c for g in placed[:-1] for c in g]
        floor = 480 if text[0].islower() else 640
        self.low = [c for c in letter if _contour_bounds([c])[1] > floor]
        if not self.low or len(placed) < 2:
            raise ValueError(f"{file} {text}: the marks are not separate")
        a, b = points(self.low), points(self.high)
        self.gap = round(min(math.dist(p, q) for p in a for q in b))

    def picture(self, red):
        foot = _contour_bounds(self.low)[1]
        dx, dy = -_middle(self.low, self.slope) - self.slope * foot, -foot
        point = lambda p: f"({p[0] * SCALE / 1000:.2f}pt,{p[1] * SCALE / 1000:.2f}pt)"
        out = []
        for contour, colour in [*((c, "black") for c in self.low), *((c, "red" if red else "black") for c in self.high)]:
            path_ = ""
            for op, p in _shifted(contour, dx, dy):
                path_ += {"moveTo": lambda: point(p[0]), "lineTo": lambda: "--" + point(p[0]), "closePath": lambda: "--cycle ",
                          "curveTo": lambda: f"..controls {point(p[0])} and {point(p[1])}..{point(p[2])}"}[op]()
            out.append(rf"\path[fill={colour}]{path_};")
        box = "(%.1fpt,0pt) rectangle (%.1fpt,%.1fpt)" % tuple(v * SCALE / 1000 for v in (-170, 210, 270))
        return r"\begin{tikzpicture}[baseline=0pt]\useasboundingbox " + box + ";" + "".join(out) + r"\end{tikzpicture}"


def _table(letters):
    columns = [(r"\textbf{Regular, proposed}", REST, path(PROPOSAL, "regular"), "regular"), ("Regular, now", PATCH, patched("regular"), "regular"),
               *((STYLE_LABEL[s], PATCH, patched(s), s) for s in STYLES[1:])]
    rows = [r"\begin{tabular}{@{}*{5}{l@{\hspace{20pt}}}@{}}", " & ".join(c[0] for c in columns) + r"\\\midrule"]
    for text in letters:
        cells = []
        for _, family, file, style in columns:
            m = Marks(file, style, text)
            cells.append(rf"{_sample(family, style, text, 36)}\ {m.picture(family == REST)}\ {{\footnotesize {m.gap}}}")
        rows.append(r"\rule{0pt}{50pt}" + " & ".join(cells) + r"\\[4pt]")
    return "\n".join([*rows, r"\end{tabular}\par"]) + "\n"


def write_second_marks_sheet():
    p = PROPOSAL
    gaps = " and ".join(str(Marks(path(p, "regular"), "regular", t).gap) for t in "ṺṎ")
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO.replace("@DIAERESIS@", gaps)]
    for title, letters in GROUPS:
        body += ["\\newpage\\subsection*{" + title + "}\n", _table(letters)]
    body.append("\\newpage\\subsection*{In a line, regular}\n\\begin{tabular}{@{}l@{\\hspace{14pt}}l@{}}\n")
    for size in (18, 10):
        body += [f"{label} & {_sample(family, 'regular', WORDS, size)}" + r"\\[6pt]" + "\n" for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH))]
    body.append("\\end{tabular}\\par\n\\end{document}\n")
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
