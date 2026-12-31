# nested_sheet.py
"""
Approved 2026-12-31 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: every nested pair of accents, on every letter that has it, in every style (2026-12-31). sisters_sheet.py had shown only
Ắ and ṧ. Also the tilde above breve and circumflex. The proposal is one distance along the slant in every style, 0 for dot and tilde. Test fonts by accent_proposal.build(); the rules are in
font_patching_besideaccents.py.
"""

from .accent_proposal import PATCH, REST, Proposal, _sample, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .font_patching_accents import _contour_bounds, _middle, _shifted
from .font_patching_capaccents import MIN_GAP, _gap
from .kerning_sheet import patched
from .precomposed_redraw_report import STYLE_LABEL, STYLES
from .sisters_sheet import Accents

TILDE = "ẴẪỄỖẵẫễỗ"
OVER = {"italic": {"Ắ": ("Ắ", "regular"), "Ằ": ("Ằ", "regular"), "ằ": ("ằ", "regular")},
        "semibold_italic": {"Ằ": ("Ằ", "semibold")}}
OVER = {s: {**OVER.get(s, {}), **{c: 0 for c in TILDE + ("Ṧṧ" if "italic" in s else "")}} for s in STYLES}
FOOT = {"italic": {"ṧ": 128}}
DRAWING = {"Ẵ": "Ã", "Ẫ": "Ã", "Ễ": "Ẽ", "Ỗ": "Õ"}
LEVEL = {"Ễ": "Ẫ", "Ỗ": "Ẫ", "ễ": "ẫ", "ỗ": "ẫ"}
PROPOSAL = Proposal("nested", "nested_test_sheet", "run_nested_sheet", "", [], (), beside_over=OVER, beside_foot=FOOT, beside_drawing=DRAWING, beside_level=LEVEL)
SCALE = 170

INTRO = r"""\section*{Two accents in one bowl, and the tilde above: every pair, letter and style (2026-12-31)}
The sheet on the sister letters showed only Ắ and ṧ. This one has every nested pair on each letter that has it (A and a, S and s), and the tilde above the breve and the circumflex, in the four styles.

\textbf{Recommended: one rule.} The second accent has the same distance from the first in every style, measured \emph{along the slant}: the acute 21 to 29 right, the grave 26 to 32 left, and the hook, the dot and the tilde on the axis of the first accent (0; the hook stays within 8). Changes of more than 2 are \textcolor{red}{in red} in the row ``Proposed''. The parts can be decided separately.
\begin{enumerate}\itemsep0pt
\item \textbf{Breve with acute or grave:} italic Ắ from 57 to 28; italic Ằ and ằ from 53 and 46 to 27 and 31, semibold italic Ằ from 53 to 26.
\item \textbf{Caron and dot, italic and semibold italic Ṧ ṧ:} the dot from 7 to 13 right of the slant axis to 0. The romans have it at 0 to 4. In Brill, Junicode and Noto Serif the dot is on the axis or up to 18 left of it, never right.
\item \textbf{Italic ṧ:} the dot goes 12 lower, so that it is as deep between the caron's arms as in semibold (15; now 3, the designer's height). Its gap to the caron stays 37. Semibold italic keeps its height (depth 13).
\item \textbf{Tilde, on Ẵ ẵ and Ẫ Ễ Ỗ ẫ ễ ỗ:} on the axis in every style; now from 25 left to 20 right. The single tilde of Ã ã already stands where the single breve and circumflex do.
\item \textbf{The tilde's drawing on Ẵ Ẫ Ễ Ỗ:} the one of Ã. The designer has a drawing of its own here, about 10\% wider and 5\% flatter than on Ã, Ñ, Õ and the lowercase. With Ã's it ends within 4 of the breve's ends, as on ẵ (now 15 to 19 outside them). The row ``On the axis only'' shows the present drawing moved to the axis, without this change.
\item \textbf{Circumflex and tilde, heights:} Ễ Ỗ as Ẫ and ễ ỗ as ẫ. The circumflex now stands at 664, 658 and 662 on Ẫ Ễ Ỗ, and the tilde of ễ 4 lower than on ẫ ỗ, so that the gaps differ by 2 to 6. Then they are equal in each style and case.
\end{enumerate}
\textbf{Along the slant:} an accent that stands 100 higher is about 20 further right in the italic styles. The \textcolor{blue}{blue line} is the slant axis through the middle of the first accent. The acute and the grave are beside it on purpose.

\textbf{The numbers:} the second accent's distance from that axis (minus is left); the nearest gap between the two; the second accent's foot above the first's. Units are per 1000.
"""

PAIRS = (("Breve and acute", "Ắắ"), ("Breve and grave", "Ằằ"), ("Caron and dot above", "Ṧṧ"), ("Breve and hook above", "Ẳẳ"),
         ("Breve and tilde", "Ẵẵ"),
         ("Circumflex and tilde, capitals", "ẪỄỖ"), ("Circumflex and tilde, lowercase", "ẫễỗ"))
WORDS = {"italic": "ĐẮK LẮK, BẰNG, HẰNG, bằng, rằng, Ṧ ṧ, NGUYỄN, MỄ, LẪN, Ẵ, những chỗ, dễ, lẫn, sẵn",
         "semibold": "NGUYỄN, MỄ, LẪN, NHỮNG CHỖ, Ẵ, những chỗ, dễ, lẫn, sẵn",
         "semibold_italic": "BẰNG, HẰNG, bằng, Ṧ ṧ, NGUYỄN, Ẵ, những chỗ, sẵn"}


def _axis(slope):
    height = 300 * SCALE / 1000
    return rf"\draw[blue,line width=0.3pt] (0pt,0pt)--({slope * height:.2f}pt,{height:.2f}pt);"


def _picture(paths):
    box = "(%.1fpt,0pt) rectangle (%.1fpt,%.1fpt)" % tuple(v * SCALE / 1000 for v in (-200, 250, 300))
    return r"\begin{tikzpicture}[baseline=0pt]\useasboundingbox " + box + ";" + "".join(paths) + r"\end{tikzpicture}"


class AxisOnly(Accents):
    """The accents as they are now, the second moved to the axis, and raised if it is then nearer than MIN_GAP."""

    def __init__(self, fonts, file, style, char):
        super().__init__(fonts, file, style, char)
        flat, rise = _shifted(self.high, round(_middle([self.low], self.slope) - _middle([self.high], self.slope)), 0), 0
        while _gap(self.low, _shifted(flat, round(rise * self.slope), rise)) < MIN_GAP - 0.5:
            rise += 1
        self.high = _shifted(flat, round(rise * self.slope), rise)
        self.offset = round(_middle([self.high], self.slope) - _middle([self.low], self.slope))
        self.gap = round(_gap(self.low, self.high))


def _numbers(a):
    foot = round(_contour_bounds([a.high])[1] - _contour_bounds([a.low])[1])
    return f"{a.offset:+d}, {a.gap}, {foot}".replace("-", "$-$")


def _width(a):
    return round(_contour_bounds([a.high])[2] - _contour_bounds([a.high])[0])


def _block(fonts, title, char):
    changed = set()
    for s in STYLES:
        new, now = Accents(fonts, path(PROPOSAL, s), s, char), Accents(fonts, patched(s), s, char)
        if abs(new.offset - now.offset) > 2 or abs(new.gap - now.gap) > 2 or _width(new) != _width(now):
            changed.add(s)
    versions = [(r"\textbf{Proposed}", REST, lambda s: path(PROPOSAL, s))] if changed else []
    if char in DRAWING:
        versions.append(("On the axis only", None, patched))
    versions.append(("Now", PATCH, patched))
    rows = [r"\begin{minipage}{\linewidth}" rf"\subsection*{{{title}: {char}}}", r"\begin{tabular}{@{}l*{4}{c@{\hspace{16pt}}}@{}}",
            " & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for label, family, file in versions:
        cells = []
        for s in STYLES:
            a = (Accents if family else AxisOnly)(fonts, file(s), s, char)
            red = family == REST and s in changed
            picture = _picture([a.path(c, "fill=" + ("red" if red and c is a.high else "black"), SCALE) for c in (a.low, a.high)]
                               + [_axis(a.slope)])
            cells.append(((_sample(family, s, char, 46) if family else r"\phantom{" + _sample(PATCH, s, char, 46) + "}") + picture, rf"\footnotesize\textcolor{{{'red' if red else 'black'}}}{{{_numbers(a)}}}"))
        rows += [r"\rule{0pt}{54pt}" f"{label} & " + " & ".join(c[0] for c in cells) + r"\\", " & " + " & ".join(c[1] for c in cells) + r"\\[7pt]"]
    return "\n".join([*rows, r"\end{tabular}\end{minipage}\par\medskip"]) + "\n"


def write_nested_sheet():
    p, fonts = PROPOSAL, {}
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO]
    for title, chars in PAIRS:
        body += ["\\newpage\n", *(_block(fonts, title, c) for c in chars)]
    body.append("\\newpage\\section*{In words}\n")
    for style, words in WORDS.items():
        rows = [f"{label} & {_sample(family, style, words, size)}" + r"\\[5pt]" for size in (18, 10) for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH))]
        body += [rf"\subsection*{{{STYLE_LABEL[style]}}}" "\n", r"\begin{tabular}{@{}l@{\hspace{14pt}}l@{}}" + "\n".join(rows) + r"\end{tabular}\par" "\n"]
    body.append("\\end{document}\n")
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
