# beside_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.
One change at the approval: semibold italic Ấ and Ố both by Ế, not Ố by Ấ.

Test sheet: the second accent beside the first (proposal of 2026-12-30): the dot of Ṥ ṥ level with the single dot, the small acute and
grave of the semibold capitals as heavy as the single ones, and four Vietnamese letters whose second accent stands apart from their
sisters'. The test fonts are built by accent_proposal.build(); the rules are in font_patching_besideaccents.py.
"""

from .accent_proposal import FONTS, PATCH, REST, Proposal, _has, _sample
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .grave_circumflex_sheet import _table
from .precomposed_redraw_report import STYLE_LABEL, STYLES

WEIGHT = (("ẤẾỐ", "acute.cap", "Ế"), ("ẦỀỒ", "grave.cap", "Ề"), ("Ắ", "acute.cap", "Ắ"), ("Ằ", "grave.cap", "Ằ"))
PROPOSAL = Proposal("beside", "beside_test_sheet", "run_beside_sheet", "", [], (),
                    beside_weight={"semibold": WEIGHT, "semibold_italic": WEIGHT},
                    beside_as={"italic": {"Ầ": "Ề"}, "semibold_italic": {"Ố": "Ấ", "ố": "ấ", "Ể": "Ổ"}},
                    beside_dot={"Ṥ": ("Ṡ", 30), "ṥ": ("ṡ", 30)})

INTRO = r"""\section*{The second accent beside the first (proposal, 2026-12-30)}
\textbf{Recommended:} all three changes. They can be decided separately. Units are per 1000; the gap is the nearest distance between the two accents.
\begin{enumerate}\itemsep0pt
\item \textbf{Ṥ ṥ, every style:} the dot stands at the height it has alone, on Ṡ ṡ, with a gap of 30 to the acute. Now its height differs from style to style: on Ṥ its middle is below the acute's in regular and semibold italic and above it in the other two; on ṥ it is level in regular and 36 to 40 above in the others.
\item \textbf{Semibold and semibold italic Ấ Ế Ố Ầ Ề Ồ Ắ Ằ:} the small acute and grave become heavier, in the proportion of the full-size ones: ink +34\% and +26\% beside a circumflex in semibold, +13\% and +9\% in semibold italic. The designer has them hardly heavier than in regular and italic, and the change of 2026-12-28 to the capital accents (stage 3c) did not reach them.
\item \textbf{Four letters whose second accent stands apart from their sisters':} semibold italic Ố as Ấ, ố as ấ, Ể as Ổ; italic Ầ as Ề.
\end{enumerate}
\textbf{Unchanged:} the acute of Ṥ ṥ, the circumflexes and breves, the size of the dots, and the drawing of the small accents in regular and italic. \textbf{Not in the patch.} The test fonts are the whole patch with these changes.
"""

WORDS = {"semibold": "ẤN ĐỘ, HÀ NỘI, SỐ MỘT, VIỆT NAM KẾT NỐI, TẤT CẢ, CẦN THƠ, ĐỀN, HỒ, BẮC, BẰNG",
         "semibold_italic": "ẤN ĐỘ, SỐ MỘT, KẾT NỐI, CẦN THƠ, ĐỀN, HỒ, BẮC, BẰNG, KỂ, một số, bốn, tối, muốn",
         "italic": "CẦN THƠ, Ầm ĩ, ĐẦU, CẦU, ĐỀN, HỒ"}
SMALL_CAPITALS = "ẤẾỐ\\quad ẦỀỒ\\quad ẮẰ"
SISTERS = (("semibold_italic", "Ố as Ấ", "Ố\\quad ẤẾ"), ("semibold_italic", "ố as ấ", "ố\\quad ấế"),
           ("semibold_italic", "Ể as Ổ", "Ể\\quad ỔẨ"), ("italic", "Ầ as Ề", "Ầ\\quad ỀỒ"))


def _dot_rows(char, log):
    """One row: the letter in the four styles, and below it what changes."""
    head = " & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"
    rows = [r"\begin{tabular}{@{}l" + "c" * 4 + r"@{}}\toprule", head]
    alone = {"Ṥ": "ṠŚ", "ṥ": "ṡś"}[char]
    for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH)):
        rows.append(label + " & " + " & ".join(_sample(family, s, f"{char}", 100) for s in STYLES) + r"\\[4pt]")
    rows.append("Dot or acute alone & " + " & ".join(_sample(PATCH, s, alone, 50) for s in STYLES) + r"\\[4pt]")
    values = []
    for s in STYLES:
        foot, sideways, gap = log[s][char]
        values.append(rf"\footnotesize \shortstack{{dot's foot {foot}\\sideways {sideways}, gap {gap}}}")
    return "\n".join([*rows, " & " + " & ".join(values) + r"\\\bottomrule\end{tabular}\par\bigskip"]) + "\n"


def _measured():
    """{style: {letter: (foot, sideways, gap)}} of the dots, now -> proposed, as text."""
    from fontTools.ttLib import TTFont
    from .accent_proposal import path
    from .font_patching_accents import SLOPE, _contour_bounds, _middle, dot_distance, split_dot
    from .kerning_sheet import patched
    out = {}
    for style in STYLES:
        for char in "Ṥṥ":
            found = []
            for file in (patched(style), path(PROPOSAL, style)):
                font = TTFont(file)
                others, dot = split_dot(font.getBestCmap(), font.getGlyphSet(), char)
                acute = max(others, key=lambda c: _contour_bounds([c])[1])
                found.append((round(_contour_bounds([dot])[1]), _middle([dot], SLOPE[style]), dot_distance([acute], dot)))
            (foot, x, gap), (foot2, x2, gap2) = found
            dx = round(x2 - x)
            out.setdefault(style, {})[char] = (rf"{foot} $\to$ {foot2}", f"{dx:+d}".replace("-", "$-$"), rf"{gap} $\to$ {gap2}")
    return out


def _pair(style, text, size):
    return _table([(label, _sample(family, style, text, size)) for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH))])


def write_beside_sheet():
    p, log = PROPOSAL, _measured()
    semibolds = ("semibold", "semibold_italic")
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO,
            *(f"\\newpage\\section*{{1. The dot of {char}}}\n" + _dot_rows(char, log) for char in "Ṥṥ"),
            "\\newpage\\subsection*{Comparison fonts}\nBrill (not shown) also has the dot left of the acute, but 100 to 125 higher than the acute's foot.\\par\\medskip\n",
            _table([(name, r"\quad ".join(_sample(family, s, "Ṥṥ", 52) for s in STYLES)) for name, family in
                    ((r"\textbf{Proposed}", REST), *((n, f) for n, f in FONTS if f and _has(n, "regular", "Ṥ")))]),
            "\\newpage\\section*{2. Small acute and grave of the semibold capitals}\n"
            ]
    for s in semibolds:
        body += [rf"\subsection*{{{STYLE_LABEL[s]}}}" "\n", _pair(s, SMALL_CAPITALS, 74), "For comparison, unchanged:\\par\\smallskip\n",
                 _sample(PATCH, s, "ÁÀ\\quad ấầắằ", 50), "\n\\newpage\n" if s == "semibold" else "\n"]
    body.append("\\newpage\\section*{3. Four letters by their sisters}\nThe changed letter first, then the letters it should agree with. "
                "On capitals the accents also have the weight of section 2.\\par\\medskip\n")
    for i, (style, title, letters) in enumerate(SISTERS):
        body += ["\\newpage\n" if i == 2 else "", rf"\subsection*{{{STYLE_LABEL[style]}: {title}}}" "\n", _pair(style, letters, 74)]
    body.append("\\newpage\\section*{In words}\n")
    for style, words in WORDS.items():
        body.append(rf"\subsection*{{{STYLE_LABEL[style]}}}" "\n")
        body += [_pair(style, words, size) for size in (16, 10)]
    body.append("\\end{document}\n")
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
