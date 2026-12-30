# ring_circumflex_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: ǻ and the circumflex below, two older decisions that no longer agree with the rest.
The test fonts are built by accent_proposal.build().

    ǻ                   its ring where å has it (å's was moved on 2026-12-29), and the acute at one distance from the ring's middle in
                        every style; the designer's low acute and its gap stay, as in the comparison fonts
    circumflex below    the 12 letters with it at the combining mark's height, -59, in every style
"""

from data.precomposed_redraw import CIRCUMFLEX_BELOW

from .accent_heights_sheet import Heights
from .accent_proposal import FONTS, PATCH, REST, Proposal, _comparison_paths, _sample, _signed, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .kerning_sheet import patched
from .precomposed_redraw_report import ALL, SLOPE, STYLE_LABEL, STYLES

ACUTE_RIGHT = 14   # as the designer has it in both roman styles
CIRCUMFLEX_TOP = -59
PLACED = "ḒḘḼṊṰṶ"   # redrawn in semibold italic, already at -59 there
UNEVEN = "circumflex at another height than the combining one"
PROPOSAL = Proposal(
    "ringcirc", "ring_circumflex_test_sheet", "run_ring_circumflex_sheet", "", [], (),
    top=[(PLACED, ("regular", "italic", "semibold"), CIRCUMFLEX_TOP, UNEVEN),
         ("".join(c for c in CIRCUMFLEX_BELOW if c not in PLACED), ALL, CIRCUMFLEX_TOP, UNEVEN)],
    nested_acute={"ǻ": ("å", ACUTE_RIGHT)},
)
INTRO = r"""\section*{ǻ, and the circumflex below (proposal, 2026-12-30)}
\textbf{Recommended:}\begin{enumerate}\itemsep0pt
\item \textbf{ǻ:} its ring where å has it, and the acute 14 right of the ring's middle in every style. Only the italic styles change. The ring moves 27 and 29 right; the acute 16 left in italic and 44 right in semibold italic. In italic both also go 11 up, to the height of å's ring. The designer's low acute, close to the ring, stays: most of the comparison fonts have one like it.
\item \textbf{Circumflex below:} its top at $-59$ on all 12 letters in every style, where the combining one (U+032D) stands. In regular the letters go down 18; in the other styles 1 to 6, and semibold italic ṷ goes up 12.
\end{enumerate}
\textbf{Not in the patch.} The test fonts are the whole patch with these changes added.
"""


def _table(fonts, text, number, composed="", size=25):
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH), *FONTS):
        cells = []
        for style in STYLES:
            m = fonts[style][label]
            shown = "".join(c for c in text if ord(c) in m.cmap) + (composed if family in (REST, PATCH) else "")
            cells.append(rf"\shortstack[l]{{{_sample(family, style, shown, size) if family else ''}\\{{\footnotesize {number(m)}}}}}")
        out.append(f"{label} & " + " & ".join(cells) + r"\\[3pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"]) + "\n"


def _parts(m, char):
    """(middle of the ring, across the slant, its top, middle of the acute, its foot), or None where they are joined."""
    boxes = sorted((b for b in m.contours(char) or [] if b[1] > 440), key=lambda b: b[1])
    if len(boxes) != 3 or boxes[-1][1] < boxes[0][3]:
        return None
    middle = [(b[0] + b[2]) / 2 - m.slope * (b[1] + b[3]) / 2 for b in boxes]
    return middle[0], boxes[0][3], middle[-1], boxes[-1][1]


def write_ring_circumflex_sheet():
    p = PROPOSAL
    fonts = {style: {"Now": Heights(patched(style), SLOPE[style]), r"\textbf{Proposed}": Heights(path(p, style), SLOPE[style]),
                     **{name: Heights(f"fonts/{_comparison_paths(name)[i]}", SLOPE[style]) for name, _ in FONTS}} for i, style in enumerate(STYLES)}

    def ring(m):
        found = _parts(m, "ǻ")
        if not found:
            return "beside" if ord("ǻ") in m.cmap else "--"
        boxes = [b for b in m.contours("å") if b[1] > 440]
        plain = min(boxes, key=lambda b: b[1])
        off = found[0] - ((plain[0] + plain[2]) / 2 - m.slope * (plain[1] + plain[3]) / 2)
        return f"ring {_signed(round(off))}, acute {_signed(round(found[2] - found[0]))}, gap {round(found[3] - found[1])}"

    def circumflex(m):
        tops = [t for t in (m.top_below(c) for c in CIRCUMFLEX_BELOW) if t]
        return "--" if not tops else _signed(tops[0]) if len(set(tops)) == 1 else f"{_signed(min(tops))} to {_signed(max(tops))}"

    body = [_head((r"\Rest", p.name)), INTRO,
            r"\newpage\section*{1. ǻ}" "\n" "Ring: how far its middle is from that of å's ring. Acute: its middle from the ring's middle; plus is right. Gap: between the two. Brill in the numbers only. The figures are of the outlines' boxes, so in the italics 14 reads as 12 and 11. Beside: the acute overlaps the ring in height.\n\n",
            _table(fonts, "åǻá", ring, size=34),
            r"\newpage\section*{2. The circumflex below}" "\n" "The number is the circumflex's top on the letters listed, per 1000. After the bar: the combining circumflex on t e o.\n\n",
            _table(fonts, "ḒḓḙḽṊṱṷ", circumflex, r"\,\textbar\," + r"\,".join(rf'{b}\cgj \char"032D\relax' for b in "teo")), "\\end{document}\n"]
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
