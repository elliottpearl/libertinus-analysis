# ring_height_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: one height for the ring above, its foot at 500 in every style, drawn (å ů ẘ ẙ, and ǻ, whose ring is
å's) and combining (U+030A). The test fonts are built by accent_proposal.build().

Before, the drawn rings stood at 484 to 510 and the combining one at 500 to 507.
"""

from .accent_heights_sheet import Heights, _table
from .accent_proposal import ABOVE, FONTS, Proposal, _comparison_paths, _signed, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .kerning_sheet import patched
from .precomposed_redraw_report import ALL, SLOPE, STYLES

RINGS = {"å": "a", "ů": "u", "ẘ": "w", "ẙ": "y"}
RING_FOOT = 500
MARK = {"regular": (-182, 713), "italic": (-35, 715), "semibold_italic": (-175, 715)}   # anchor of U+030A: 5, 7 and 1 higher, along the slant
PROPOSAL = Proposal(
    "ringheight", "ring_height_test_sheet", "run_ring_height_sheet", "", [], (),
    marks={style: {"\u030a": {ABOVE: xy}} for style, xy in MARK.items()},
    foot=[("".join(RINGS), ALL, RING_FOOT, "ring at uneven heights")],
)
INTRO = r"""\section*{The height of the ring above: å ů ẘ ẙ (proposal, 2026-12-30)}
\textbf{Recommended:} the foot of the ring at 500 in every style, on the drawn letters and for the combining ring (U+030A).
\begin{itemize}\itemsep0pt
\item \textbf{Semibold italic} is the one that shows: å ů ẙ go up 15 to 16, ẘ 9. Its rings are the closest to the letter now.
\item \textbf{Italic:} å goes down 10, level with ů ẘ ẙ, which stay; the combining ring goes down 7.
\item \textbf{Regular and semibold:} at most 3; regular's combining ring goes down 5.
\item ǻ keeps å's ring, and its acute goes with it.
\end{itemize}
\textbf{The choice in semibold italic:} the comparison fonts do not decide it. Their gap over å is 26 to 55, median 44; ours is 37 now and would be 53. The other way to make the drawn and combining rings agree is to lower the combining one by 17. Recommended is the higher place, because it is where the other three styles have the ring.

\textbf{Not in the patch.} The test fonts are the whole patch with these changes added.
"""


def write_ring_height_sheet():
    p = PROPOSAL
    fonts = {style: {"Now": Heights(patched(style), SLOPE[style]), r"\textbf{Proposed}": Heights(path(p, style), SLOPE[style]),
                     **{name: Heights(f"fonts/{_comparison_paths(name)[i]}", SLOPE[style]) for name, _ in FONTS}} for i, style in enumerate(STYLES)}

    def feet(m):
        return ", ".join(f"{c} {_signed(v)}" for c, base in RINGS.items() if (v := m.foot_above(c, base)) is not None) or "--"

    bar = r"\,\textbar\," + r"\,".join(rf'{b}\cgj \char"030A\relax' for b in "auo")
    body = [_head((r"\Rest", p.name)), INTRO,
            r"\newpage\section*{å ů ẘ ẙ ǻ}" "\n" "The gap between the letter's top and the ring's foot, per 1000. After the bar: the combining ring on a u o. Brill in the numbers only.\n\n",
            _table(fonts, "åůẘẙǻ", feet, bar), "\\end{document}\n"]
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
