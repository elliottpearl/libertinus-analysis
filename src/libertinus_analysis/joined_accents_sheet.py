# joined_accents_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: italic Ấ ấ Ẳ and semibold italic ế, whose two accents are one outline, with the accents
separated (font_patching_joinedaccents.py). The test fonts are built by accent_proposal's _build().
"""

from .accent_proposal import FONTS, PATCH, REST, Proposal, _sample
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .grave_circumflex_sheet import _table
from .precomposed_redraw_report import STYLE_LABEL

PROPOSAL = Proposal("joined", "joined_accents_test_sheet", "run_joined_accents_sheet", "", [], (),
                    joined={"italic": {"Ấ": ("Â", "Ế", "italic"), "ấ": ("â", "ế", "italic"), "Ẳ": ("Ă", "Ẩ", "regular")},
                            "semibold_italic": {"ế": ("ê", "ấ", "semibold_italic")}})
CHANGED = {"italic": "Ấ\\,ấ\\,Ẳ", "semibold_italic": "ế"}
# the changed letter first, then letters with the same accents
ROWS = (("italic", "Ấ\\quad ẾỐ\\quad ấ\\quad ếố\\quad Ẳ\\quad ẨẰẴ"), ("semibold_italic", "ế\\quad ấố\\quad ềể"))
UPRIGHT = {"italic": "regular", "semibold_italic": "semibold"}
WORDS = {"italic": "ẤN ĐỘ, Ấn Độ, rất thấp, đất nước, tấm, chủ nhật, ẲM, Ẳng", "semibold_italic": "tiếng Việt, kết thúc, viết, thế giới, bến, chết"}
INTRO = r"""\section*{Joined accents: italic Ấ ấ Ẳ and semibold italic ế (proposal, 2026-12-30)}
\textbf{Recommended:} separate the accents. In these four letters the designer's two accents run into each other as one outline; all other Vietnamese letters have a gap of at least 14, by the decision on touching accents.

\begin{itemize}\itemsep0pt
\item The circumflex or breve is that of Â â Ă ê, in the same place.
\item The acute is that of a letter with the same accents in the same style, at the same distance: Ấ as Ế, ấ as ế, and semibold italic ế as ấ.
\item Ẳ takes the hook of italic Ẩ, over the breve as in regular Ẳ.
\end{itemize}
\textbf{Not in the patch.} The test fonts are the whole patch with this change. Regular and semibold do not change.
"""


def write_joined_accents_sheet():
    p = PROPOSAL
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO]
    for style, letters in CHANGED.items():
        label = STYLE_LABEL[style]
        body += [rf"\subsection*{{{label}}}" "\n", _table([
            (r"\textbf{Proposed}", _sample(REST, style, letters, 76)), ("Now", _sample(PATCH, style, letters, 76))])]
    body.append("\\newpage\\section*{Beside letters with the same accents}\n")
    for style, letters in ROWS:
        body += [rf"\subsection*{{{STYLE_LABEL[style]}: the changed letter first in each group}}" "\n" if style == "italic"
                 else rf"\subsection*{{{STYLE_LABEL[style]}: the changed letter first}}" "\n",
                 _table([(r"\textbf{Proposed}", _sample(REST, style, letters, 40)), ("Now", _sample(PATCH, style, letters, 40)),
                         (f"Patch, {STYLE_LABEL[UPRIGHT[style]].lower()}", _sample(PATCH, UPRIGHT[style], letters, 40))])]
    body.append("\\newpage\\section*{In words}\n")
    for style, words in WORDS.items():
        body += [rf"\subsection*{{{STYLE_LABEL[style]}}}" "\n",
                 _table([(name, _sample(family, style, words, size)) for size in (22, 11) for name, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH))])]
    body.append("\\newpage\\section*{Comparison fonts}\nBrill is not shown. The changed letters: italic, then semibold or bold italic.\\par\\medskip\n")
    both = lambda family: _sample(family, "italic", CHANGED["italic"], 36) + r"\quad " + _sample(family, "semibold_italic", "ế", 36)
    body += [_table([(r"\textbf{Proposed}", both(REST)), *((name, both(family)) for name, family in FONTS if family)]), "\\end{document}\n"]
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
