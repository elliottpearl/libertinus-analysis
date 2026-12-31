# sisters_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the second accent in one place on a, e and o (proposal of 2026-12-30), after beside_sheet.py. In a group of sister letters
where one is 8 or more off, all go by one of them; groups that are nearer than that stay. Also two nested letters by the other
styles. Test fonts by accent_proposal.build(); the rules are in font_patching_besideaccents.py. The accents alone are drawn from the
outlines of the two fonts, so that the letter cannot mislead the eye.
"""

from fontTools.ttLib import TTFont

from .accent_proposal import PATCH, REST, Proposal, _sample, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .font_patching_accents import SLOPE, _contour_bounds, _middle, _shifted, split_accent
from .font_patching_capaccents import _gap
from .kerning_sheet import patched
from .precomposed_redraw_report import STYLE_LABEL, STYLES

AS = {
    "regular": {"ấ": "ế", "ố": "ế", "ề": "ầ", "ồ": "ầ", "ể": "ẩ", "ổ": "ẩ", "Ẩ": "Ể", "Ổ": "Ể"},
    "italic": {"Ấ": "Ế", "Ố": "Ế", "ầ": "ồ", "ề": "ồ", "ẩ": "ể", "ổ": "ể", "Ẩ": "Ể", "Ổ": "Ể"},
    "semibold": {"ấ": "ế", "ố": "ế", "ề": "ầ", "ồ": "ầ", "Ẩ": "Ể", "Ổ": "Ể"},
    "semibold_italic": {"ề": "ầ", "ồ": "ầ", "ẩ": ("ẩ", "semibold"), "ể": ("ẩ", "semibold"), "ổ": ("ẩ", "semibold"), "Ẩ": "Ổ", "Ắ": ("Ắ", "semibold")},
}
OVER = {"semibold_italic": {"Ễ": "Ẫ", "Ỗ": "Ẫ", "ễ": "ẫ", "ỗ": "ẫ"}}
RISE = {"regular": {"ṧ": 37}}
PROPOSAL = Proposal("sisters", "sisters_test_sheet", "run_sisters_sheet", "", [], (), beside_as=AS, beside_over=OVER, beside_rise=RISE)

INTRO = r"""\section*{Second accents: one place on a, e and o (proposal, 2026-12-30)}
\textbf{Recommended:} all of it. Each section can be decided separately.
\begin{enumerate}\itemsep0pt
\item \textbf{Sister letters:} seen without the letter, a pair of accents looks the same on a, e and o in one style. Where a letter was 8 or more units off, the whole group goes by one letter, named beside it.
\item \textbf{Semibold italic ẩ ể ổ} go by semibold ẩ, since 111, 131 and 144 gave no letter to follow: the hook is then 124 right, as in the other styles (124 to 127).
\item \textbf{The tilde} of semibold italic Ễ Ỗ ễ ỗ moves sideways only, over the circumflex as on Ẫ ẫ.
\item \textbf{Nested:} semibold italic Ắ gets its acute as far right of the breve's middle as semibold Ắ (29, now 1). The dot of regular ṧ rises 18, to the gap that italic and semibold have (37, now 23).
\end{enumerate}
\textbf{How to read the drawings.} The letters; then their accents alone; then the accents of the whole group laid over each other with the first accent (gray) in one place: the second accent of \textcolor{red}{a in red}, of \textcolor{blue}{e in blue}, of \textcolor{green!55!black}{o in green}. Where they agree, one outline is seen. The numbers are the second accent's distance sideways from the middle of the first (minus is left, measured along the slant), then the nearest gap between the two, per 1000.

\textbf{Unchanged:} the first accents, the drawing of all accents, and the groups that already agree within 7. \textbf{Not in the patch.} The test fonts are the whole patch with these changes.
"""

# (title, letters, {style: what the group goes by})
GROUPS = (
    ("Circumflex and acute, lowercase", "ấếố", {"regular": "ế", "semibold": "ế"}),
    ("Circumflex and acute, capitals", "ẤẾỐ", {"italic": "Ế"}),
    ("Circumflex and grave, lowercase", "ầềồ", {"regular": "ầ", "italic": "ồ", "semibold": "ầ", "semibold_italic": "ầ"}),
    ("Circumflex and hook, lowercase", "ẩểổ", {"regular": "ẩ", "italic": "ể", "semibold_italic": "semibold ẩ"}),
    ("Circumflex and hook, capitals", "ẨỂỔ", {"regular": "Ể", "italic": "Ể", "semibold": "Ể", "semibold_italic": "Ổ"}),
    ("Circumflex and tilde", "ẪỄỖ", {"semibold_italic": "Ẫ, sideways only"}),
    ("Circumflex and tilde, lowercase", "ẫễỗ", {"semibold_italic": "ẫ, sideways only"}),
)
WORDS = {"regular": "số, một số, tốt, bồi, hồ, nhiều, về, đổi, cổ, để, thể, HỔ, CỔ ĐIỂN", "italic": "cần, nhiều, về, hồ, ẩn, cẩn thận, SỐ, TỐT, CỔ ĐIỂN",
         "semibold": "số, tốt, đất, về, hồ, HỔ, CỔ ĐIỂN, CẨN THẬN", "semibold_italic": "về, hồ, đổi, cổ, để, thể, ẩn, CẨN THẬN, BẮC, ĐẮK LẮK, MỄ, những chỗ, dễ"}
COLOURS = ("red", "blue", "green!55!black")
ALONE, OVERLAY, NESTED = 115, 230, 150   # points per 1000 units


class Accents:
    """The two accents of a letter in a font."""

    def __init__(self, fonts, file, style, char):
        font = fonts.setdefault(file, TTFont(file))
        self.slope = SLOPE[style]
        _, found = split_accent(font.getBestCmap(), font.getGlyphSet(), char)
        self.low, self.high = sorted(found, key=lambda c: _contour_bounds([c])[1])
        # the first accent's middle at its foot, on the slant line through the origin
        self.dy = -_contour_bounds([self.low])[1]
        self.dx = -_middle([self.low], self.slope) + self.slope * self.dy
        self.offset = round(_middle([self.high], self.slope) - _middle([self.low], self.slope))
        self.gap = round(_gap(self.low, self.high))

    def path(self, contour, options, scale):
        point = lambda p: f"({p[0] * scale / 1000:.2f}pt,{p[1] * scale / 1000:.2f}pt)"
        out = []
        for op, points in _shifted(contour, self.dx, self.dy):
            out.append({"moveTo": lambda: point(points[0]), "lineTo": lambda: "--" + point(points[0]), "closePath": lambda: "--cycle ",
                        "curveTo": lambda: f"..controls {point(points[0])} and {point(points[1])}..{point(points[2])}"}[op]())
        return rf"\path[{options}]" + "".join(out) + ";"


def _picture(paths, scale):
    # the same box for every picture, so that rows and columns compare
    box = "(%.1fpt,%.1fpt) rectangle (%.1fpt,%.1fpt)" % tuple(v * scale / 1000 for v in (-270, 0, 270, 262))
    return r"\begin{tikzpicture}[baseline=0pt]\useasboundingbox " + box + ";" + "".join(paths) + r"\end{tikzpicture}"


def _alone(a):
    return _picture([a.path(c, "fill=black", ALONE) for c in (a.low, a.high)], ALONE)


def _overlay(group):
    return _picture([group[0].path(group[0].low, "fill=black!25", OVERLAY)]
                    + [a.path(a.high, f"draw={colour},line width=0.35pt", OVERLAY) for a, colour in zip(group, COLOURS)], OVERLAY)


def _numbers(group):
    return r"\quad ".join(f"{a.offset:+d}".replace("-", "$-$") + f", {a.gap}" for a in group)


def _group_block(fonts, title, chars, style, by):
    rows = [r"\begin{minipage}{\linewidth}" rf"\subsection*{{{title}: {STYLE_LABEL[style].lower()} \normalfont\normalsize (by {by})}}",
            r"\begin{tabular}{@{}lllll@{}}"]
    for label, family, file in ((r"\textbf{Proposed}", REST, path(PROPOSAL, style)), ("Now", PATCH, patched(style))):
        group = [Accents(fonts, file, style, c) for c in chars]
        rows.append(" & ".join((label, _sample(family, style, chars, 46), "".join(_alone(a) for a in group), _overlay(group),
                                rf"\footnotesize {_numbers(group)}")) + r"\\[5pt]")
    return "\n".join([*rows, r"\end{tabular}\end{minipage}\par"]) + "\n"


def _nested_block(fonts, char, style):
    head = " & " + " & ".join((r"\textbf{Proposed}", "Now", *(STYLE_LABEL[s] for s in STYLES if s != style))) + r"\\\midrule"
    cells = [(REST, path(PROPOSAL, style), style), (PATCH, patched(style), style), *((PATCH, patched(s), s) for s in STYLES if s != style)]
    accents = [Accents(fonts, file, s, char) for _, file, s in cells]
    foot = lambda a: round(_contour_bounds([a.high])[1] - _contour_bounds([a.low])[1])
    return "\n".join([
        rf"\subsection*{{{char}: {STYLE_LABEL[style].lower()}, beside the other styles as they are}}", r"\begin{tabular}{@{}l" + "c" * 5 + "@{}}", head,
        "Letter & " + " & ".join(_sample(family, s, char, 64) for family, _, s in cells) + r"\\[4pt]",
        "Accents & " + " & ".join(_picture([a.path(c, "fill=black", NESTED) for c in (a.low, a.high)], NESTED) for a in accents) + r"\\[4pt]",
        "Sideways, gap & " + " & ".join(_numbers([a]) for a in accents) + r"\\",
        "Foot above the first's & " + " & ".join(str(foot(a)) for a in accents) + r"\\", r"\end{tabular}\par\bigskip"]) + "\n"


def write_sisters_sheet():
    p, fonts = PROPOSAL, {}
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO, "\\newpage\\section*{1. Sister letters}\n"]
    body += [_group_block(fonts, title, chars, style, by) for title, chars, styles in GROUPS for style, by in styles.items()]
    body += ["\\newpage\\section*{2. Nested accents}\n", _nested_block(fonts, "Ắ", "semibold_italic"), _nested_block(fonts, "ṧ", "regular"),
             "\\newpage\\section*{3. In words}\n"]
    for style, words in WORDS.items():
        rows = [f"{label} & {_sample(family, style, words, size)}" + r"\\[5pt]" for size in (18, 10) for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH))]
        body += [rf"\subsection*{{{STYLE_LABEL[style]}}}" "\n", r"\begin{tabular}{@{}l@{\hspace{14pt}}l@{}}" + "\n".join(rows) + r"\end{tabular}\par" "\n"]
    body.append("\\end{document}\n")
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
