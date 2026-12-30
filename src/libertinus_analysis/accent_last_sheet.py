# accent_last_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the last 30 precomposed letters whose accent is 20 or more units from the patched anchor,
after accent_rest_sheet.py. Built and drawn by accent_proposal.py.

Three of them showed something else that is off:
    U+0326          the combining comma below stands about 20 right of where the comparison fonts have the comma of ș ț, in every
                    style, while the designer's ș Ț have it there. The mark moves, and then the letters go to it.
    U X v above     the anchors (U in semibold, X in the italic styles, v in semibold italic).
    ẗ               its diaeresis is 28 to 44 lower than the combining one on t, as the dot of ṫ was (FOOT, 2026-12-27): PLACE.
"""

from .accent_proposal import ABOVE, BELOW, FONTS, PATCH, REST, Proposal, _comparison_paths, _has, _sample, _signed, path
from .cap_anchors_sheet import CGJ, Letters
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLES

ROMANS = ("regular", "semibold")
NOT_SI = ("regular", "italic", "semibold")
OFF_ANCHOR = "accent off the letter's anchor"

DELETIONS = {"italic": {("X", ABOVE)}, "semibold_italic": {("X", ABOVE), ("v", ABOVE)}}
CURATED = {"semibold": {"U": {ABOVE: 351}}}   # the middle between the stems, as in the other styles
COMMA_LEFT = 20
COMMA = {"regular": (-255, -82), "italic": (-272, -82), "semibold": (-255, -73), "semibold_italic": (-255, -82)}   # its anchor now
MARKS = {style: {"\u0326": {BELOW: (x + COMMA_LEFT, y)}} for style, (x, y) in COMMA.items()}
SHIFT = [
    ("ÕõṽẽĞŭëöḦẌẻỎỏẘȇȒȓ", STYLES, "above", OFF_ANCHOR),
    ("ŐȌȐ", NOT_SI, "above", OFF_ANCHOR),
    ("ÙÚÛÜŨŬŮǓȖỦŰȔ", ROMANS, "above", OFF_ANCHOR),   # Ū is in stage 9- already
    ("ṲḀȘșȚ", STYLES, "below", OFF_ANCHOR),
    ("Ḓ", ("italic",), "below", OFF_ANCHOR),
    ("ḼḚ", NOT_SI, "below", OFF_ANCHOR),
]
GROUPS = (("Tilde", "above", "\u0303"), ("Diaeresis", "above", "\u0308"), ("Hook above", "above", "\u0309"), ("Inverted breve", "above", "\u0311"),
          ("Double acute", "above", "\u030b"), ("Double grave", "above", "\u030f"), ("Breve", "above", "\u0306"), ("Ring", "above", "\u030a"),
          ("Comma below", "below", "\u0326"), ("Circumflex below", "below", "\u032d"), ("Diaeresis below", "below", "\u0324"),
          ("Ring below", "below", "\u0325"), ("Tilde below", "below", "\u0330"))
INTRO = "".join((
    r"\section*{The last accents to the anchors (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:}\begin{enumerate}\itemsep0pt" "\n",
    r"\item \textbf{The combining comma below, U+0326, 20 to the left} in every style; ș ț Ș Ț then have their comma where it is." "\n",
    r"\item \textbf{@ANCHORS@ base anchors:} U above in semibold, to the middle between its stems; X above in both italic styles and v above in semibold italic, the metric candidate." "\n",
    r"\item \textbf{ẗ:} the combining diaeresis at t's anchor, 28 to 44 higher than now, as the dot of ṫ." "\n",
    r"\item \textbf{@ACCENTS@ accents moved sideways to the anchors}, in every style: the last 30 letters, and all of U's." "\n",
    r"\end{enumerate}" "\n",
    r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
    r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
))


def _comma(m, base, ours):
    """The comma's middle from the middle of the letter's ink."""
    if not ours:
        return m.offset({"S": "Ș", "s": "ș", "T": "Ț", "t": "ț"}[base], "below")
    return round(m.composed(base, "\u0326", CGJ)[0] + (m.middle(base) - m.ink(base)) * m.scale)


def _gap(m):
    """The foot of ẗ's diaeresis above t's top."""
    if ord("ẗ") not in m.cmap:
        return None
    top = max(b[3] for b in m._boxes("t"))
    return round((min(b[1] for b in m._boxes("ẗ") if b[1] >= top - 60 / m.scale) - top) * m.scale)


def _table(rows, number):
    """rows: (label, family or None, comparison font or None, text); number(style, label) goes under each sample."""
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{16pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for label, family, font, text in rows:
        cells = []
        for style in STYLES:
            shown = text if font is None else "".join(c for c in text if _has(font, style, c))
            sample = _sample(family, style, shown, 26) if family else ""
            cells.append(rf"\shortstack[l]{{{sample}\\{{\footnotesize {number(style, label)}}}}}")
        out.append(f"{label} & " + " & ".join(cells) + r"\\[4pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"])


def extra_section(p):
    fonts = {}
    for i, style in enumerate(STYLES):
        fonts[style] = {"Now": Letters(patched(style), SLOPE[style]), r"\textbf{Proposed}": Letters(path(p, style), SLOPE[style]),
                        **{name: Letters(f"fonts/{_comparison_paths(name)[i]}") for name, _ in FONTS}}
    ours = ("Now", r"\textbf{Proposed}")

    def comma(style, label):
        values = {b: _comma(fonts[style][label], b, label in ours) for b in "SsTt"}
        return ", ".join(f"{b} {_signed(v)}" for b, v in values.items() if v is not None)

    def gap(style, label):
        value = _gap(fonts[style][label])
        return "--" if value is None else f"gap {value}"

    composed = "".join(rf'{b}\cgj \char"0326\relax\,' for b in "SsTtdm")
    others = [(name, family, name) for name, family in FONTS]
    return "".join((
        r"\newpage\section*{The comma below}" "\n",
        "Composed with U+0326 in our fonts, precomposed in the others (Brill in the numbers only). The number is the comma's middle from the middle of the letter's ink, per 1000.\n\n",
        _table([(ours[1], REST, None, composed), (ours[0], PATCH, None, composed), *((n, f, g, "ȘșȚț") for n, f, g in others)], comma),
        r"\newpage\section*{ẗ, and italic Ḉ}" "\n", "ẗ: the gap between the top of t and the diaeresis.\n\n",
        _table([(ours[1], REST, None, "ẗṫ"), (ours[0], PATCH, None, "ẗṫ"), *((n, f, g, "ẗṫ") for n, f, g in others)], gap),
        r"\par\medskip Italic Ḉ had no acute in the released font; repaired in the patch (stage 2): "
        r"{\Patch\itshape\fontsize{26}{30}\selectfont ÇĆḈ}\par" "\n", r"\newpage" "\n"))


PROPOSAL = Proposal("accentlast", "accent_last_test_sheet", "run_accent_last_sheet", INTRO, SHIFT, GROUPS, DELETIONS, CURATED,
                    marks=MARKS, place="ẗ", extra_section=extra_section)
