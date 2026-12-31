# grave_circumflex_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the grave of semibold italic Ầ Ề Ồ ầ ề ồ on the left of the circumflex, as in the
other three styles (font_patching_gravecircumflex.py). The test font is built by accent_proposal's _build().
"""

from .accent_proposal import FONTS, PATCH, REST, Proposal, _sample, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .precomposed_redraw_report import STYLE_LABEL, STYLES

STYLE = "semibold_italic"
PROPOSAL = Proposal("gravecirc", "grave_circumflex_test_sheet", "run_grave_circumflex_sheet", "", [], (),
                    grave_by_semibold={STYLE: "ẦỀỒầềồ"})
LETTERS = "ẦỀỒ\\,ầềồ\\quad ẤẾỐ\\,ấếố"
WORDS = r"cầu lần đầu về nhà hồ Tầm nền Hồng LẦN ĐỀ HỒ"
INTRO = r"""\section*{The grave of Ầ Ề Ồ ầ ề ồ in semibold italic (proposal, 2026-12-30)}
\textbf{Recommended:} the grave left of the circumflex, where the other three styles have it, at semibold's distance. On the capitals it is also a low grave like theirs, instead of the lowercase one. The acute of Ấ ấ \ldots\ stays.

\textbf{Not in the patch.} The test font is the whole patch with this change; the other styles do not change. Brill is not shown; it has the grave on the left. In STIX Two it is on the right in every style; Gentium Plus and Pagella set the second accent over the first.
"""


def _table(rows):
    return "\n".join([r"\begin{tabular}{@{}l@{\hspace{14pt}}l@{}}", *(f"{label} & {sample}" + r"\\[9pt]" for label, sample in rows), r"\end{tabular}\par"]) + "\n"


def write_grave_circumflex_sheet():
    p = PROPOSAL
    body = [_head((r"\Rest", p.name)), INTRO, "\\par\\bigskip\\noindent\n",
            _table([(r"\textbf{Proposed}", _sample(REST, STYLE, LETTERS, 34)), ("Now", _sample(PATCH, STYLE, LETTERS, 34)),
                    *((f"Patch, {STYLE_LABEL[s].lower()}", _sample(PATCH, s, LETTERS, 34)) for s in STYLES if s != STYLE)]),
            "\\newpage\\section*{In words}\n",
            _table([(r"\textbf{Proposed}", _sample(REST, STYLE, WORDS, 20)), ("Now", _sample(PATCH, STYLE, WORDS, 20)),
                    ("Patch, italic", _sample(PATCH, "italic", WORDS, 20))]),
            "\\section*{Comparison fonts, semibold or bold italic}\n",
            _table([(name, _sample(family, STYLE, LETTERS, 28)) for name, family in FONTS if family]), "\\end{document}\n"]
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
