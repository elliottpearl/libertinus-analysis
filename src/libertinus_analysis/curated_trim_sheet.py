# curated_trim_sheet.py
"""
Approved 2026-12-31 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the curated anchors that another stage, or the designer's own anchor, reproduces
within about 10 units (AUDIT.md, finding 6). 34 anchors: DROPPED leave data/fontanchors_human/, STAY keep their place there.

The test fonts, fonts/*-curatedtrim.otf, are built by the whole patch with DROPPED left out of its data in memory
(accent_proposal.py), so they are what the patch would give. Each of the 34 was also removed alone; the values in STAY
are from those runs, and the 16 of DROPPED give the same alone and together.

Red line: the part of the letter that the anchor belongs over or under (reference()), along the slant. All distances
are from it, in font units, with semibold italic's shift K taken out.
"""

from functools import cache

from fontTools.ttLib import TTFont

from .accent_proposal import ABOVE, BELOW, Proposal, build, path
from .cap_anchors_sheet import Letters, _anchor, _head
from .config import TEX_DIR
from .font_patching_inherit import glyph_segments, intervals, stem_line
from .fontmetrics_helpers import SHIFT_K
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, STYLES

DROPPED = {
    "regular": {("Ʃ", ABOVE)},
    "italic": {("ɨ", ABOVE), ("ʉ", ABOVE), ("ʉ", BELOW)},
    "semibold": {("Ʃ", ABOVE), ("Ʃ", BELOW), ("Ƶ", ABOVE), ("Ƶ", BELOW), ("ɨ", ABOVE), ("ɶ", ABOVE), ("ɶ", BELOW), ("ʀ", ABOVE), ("ʓ", ABOVE)},
    "semibold_italic": {("ɭ", ABOVE), ("ʑ", ABOVE), ("ʒ", ABOVE)},
}
NAME = "curatedtrim"
PROPOSAL = Proposal(NAME, "curated_trim_test_sheet", "run_curated_trim_sheet", "", [], (), dropped=DROPPED)
TEX_PATH = TEX_DIR / f"{PROPOSAL.tex}.tex"
SIDE = {ABOVE: "above", BELOW: "below"}
MARKS = {ABOVE: ("\u0302", "\u0304"), BELOW: ("\u0325", "\u0331")}
DOT_KEPT = {"ɨ": ("\u033f",)}   # its other above marks go on the dotless form, which has its own anchor

# (title, what the red line is, [(letter, class, style)], why)
GROUPS = (
    ("The curated anchor is off its own feature; without it the mark is nearer", (
        ("Ʃ", ABOVE, "regular", "middle of the letter",
         "Below was dropped for the candidate already. Brill, Gentium Plus and Noto Serif stand 4 to 12 right of the middle."),
        ("Ʃ", ABOVE, "semibold", "middle of the letter", "As regular. The same fonts stand between 15 left and 12 right."),
        ("Ʃ", BELOW, "semibold", "middle of the letter", "As regular, where the candidate already sets it."),
        ("Ƶ", ABOVE, "semibold", "Z's anchor", "Inherited from Z, as regular Ƶ above."),
        ("Ƶ", BELOW, "semibold", "Z's anchor", "Inherited from Z. The curated X was meant to be Z's, and is not."),
        ("ɨ", ABOVE, "italic", "i's anchor, moved with the dot",
         "Out of date: it was i's anchor + 14, and i has moved 12 left since. Seen only under U+033F and U+0342."),
        ("ʀ", ABOVE, "semibold", "middle of the letter", "Brill, Gentium Plus, STIX Two and Junicode stand 11 to 30 left, Noto Serif 2 right."),
        ("ʓ", ABOVE, "semibold", "ʒ's anchor", "Meant to be ʒ's; the candidate is nearer to it."),
        ("ɭ", ABOVE, "semibold_italic", "axis of the stem", "Inherited from l."),
        ("ʑ", ABOVE, "semibold_italic", "middle of the top bar", "Meant to be the middle of the bar; the candidate is nearer to it."),
        ("ʒ", ABOVE, "semibold_italic", "middle of the letter",
         "The curated X was the candidate's for a height of 667, and was kept when the height became 645. Moves ǯ with it."),
    )),
    ("The curated anchor is on its feature; the difference is 3 to 4 units", (
        ("ʉ", ABOVE, "italic", "middle between the stems", ""),
        ("ʉ", BELOW, "italic", "middle between the stems", ""),
        ("ɶ", ABOVE, "semibold", "stroke shared by o and E", ""),
        ("ɶ", BELOW, "semibold", "stroke shared by o and E", ""),
        ("ɨ", ABOVE, "semibold", "i's anchor, moved with the dot", "Seen only under U+033F."),
    )),
)

# (letters, class, style, what comes without it, why it stays); one row may hold several letters
STAY = (
    ("A", ABOVE, "regular", "designer's, 7 left; candidate 15 left", r"On the middle of the cut apex; decided 2026-12-29."),
    ("f", BELOW, "regular", "designer's, 4 left; candidate 72 right", r"On the stem's axis; decided 2026-12-03."),
    ("r", BELOW, "regular", "designer's, 5 left; candidate 50 right", r"On the stem's axis, as semibold r. \emph{Has no reason in the file.}"),
    ("į", ABOVE, "regular", "designer's, 10 left and 9 lower; no candidate",
     "i's own anchor. Seen only under U+033F and U+0342."),
    ("ʳʷʸᵐᵖ", ABOVE, "regular", "designer's: 9, 10, 3 and 10 left, 4 right; no candidate",
     r"On the middle of the letter, as all 22 curated superscripts are, within 1. Deliberate, not rounding (an open question in \texttt{TODO.md}). "
     r"\emph{They have no reason in the file.}"),
    ("V", BELOW, "semibold", "designer's, 9 left; candidate 6 right", "On the vertex; decided 2026-12-29."),
    ("ɟ", BELOW, "semibold", "inherited from ȷ, 12 left", "At the counter apex of the hook, as j f ʄ; decided 2026-12-22. Over 10 when removed alone."),
    ("ɮ", BELOW, "semibold", "candidate, 9 left", "Under the ezh, where ʒ has it, as in the other three styles."),
    ("æ", ABOVE, "semibold_italic", "designer's, 8 left; candidate 19 left", "Decided 2026-12-30."),
    ("ŋ", ABOVE, "semibold_italic", "designer's, 8 left; candidate 19 left", "On the middle between the stems, exactly n's anchor."),
    ("ƈ", ABOVE, "semibold_italic", "inherited from c, 5 right and 10 higher", "At the x-height reference, as in the other styles; decided 2026-12-28."),
    ("Ƣ", BELOW, "semibold_italic", "designer's, 9 right; candidate 62 right and 117 lower", "Same rule in every style; decided 2026-11-18."),
    ("ɜ", BELOW, "semibold_italic", "designer's, 9 left; candidate 10 right",
     "About 10 left of the bowl's lowest point, as in the other three styles, and as ə is to the right of its own."),
    ("ʀ", ABOVE, "semibold_italic", "candidate, 8 right and 3 lower",
     "Unlike semibold ʀ: the candidate is off the x-height reference and further from the other fonts, most of which stand 30 to 48 left of the middle."),
)
SAMPLE, KEPT = 66, 25


@cache
def _read(kind, style):
    file = patched(style) if kind == "now" else path(PROPOSAL, style)
    return Letters(file, SLOPE[style]), TTFont(file)


def _axis(kind, style, char, side):
    """(where the mark's axis meets the baseline, along the slant, K taken out; the anchor)."""
    x, y = _anchor(_read(kind, style)[1], style, char, SIDE[side])
    return x + SHIFT_K.get(style, {}).get(str(side), 0) - y * SLOPE[style], (x, y)


def _spans(style, char, height):
    """Ink intervals at that fraction of the letter's height."""
    m, _ = _read("now", style)
    top = max(b[3] for b in m._boxes(char))
    return intervals(glyph_segments(m.glyphset, m.cmap[ord(char)]), m.slope, height * top + .37)


def _mid(*spans):
    return (spans[0][0] + spans[-1][1]) / 2


def reference(style, char, side, what):
    """X of the red line at the baseline."""
    m, _ = _read("now", style)
    if what == "middle of the letter":
        return m.ink(char)
    if what.endswith("'s anchor"):
        return _axis("now", style, what[0], side)[0]
    if what.startswith("i's anchor"):
        return _axis("now", style, "i", side)[0] + _mid(*_spans(style, char, .9)) - _mid(*_spans(style, "i", .9))
    if what == "middle between the stems":
        first, *_, last = _spans(style, char, .5)
        return (sum(first) + sum(last)) / 4
    if what == "stroke shared by o and E":
        return _mid(_spans(style, char, .3)[1])
    if what == "middle of the top bar":
        return _mid(*_spans(style, char, .87))
    if what == "axis of the stem":
        midline, _, top = stem_line(m.glyphset, m.cmap[ord(char)])
        return midline(top) - top * m.slope
    raise ValueError(what)


def _signed(value):
    value = round(value)
    return "0" if not value else f"{value:+d}".replace("-", "$-$")


def _font(family, style, size, text):
    return rf"{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}"


def _marks(char, side):
    return DOT_KEPT.get(char, MARKS[side])


def _lined(family, style, char, side, mark, x):
    """The letter with the mark, and the red line on the mark's side."""
    m, k = _read("now", style)[0], SAMPLE / 1000
    top, bottom = max(b[3] for b in m._boxes(char)), min(b[1] for b in m._boxes(char))
    y0, y1 = (bottom - 260, bottom - 20) if side == BELOW else (top + 20, top + 330)
    line = rf"\draw[red,line width=.3pt] ({(x + y0 * m.slope) * k:.2f}pt,{y0 * k:.2f}pt) -- ({(x + y1 * m.slope) * k:.2f}pt,{y1 * k:.2f}pt);"
    text = _font(family, style, SAMPLE, rf"{char}\cgj {mark}")
    return rf"\mbox{{\rlap{{{text}}}\begin{{tikzpicture}}[overlay]{line}\end{{tikzpicture}}\phantom{{{_font(family, style, SAMPLE, char)}}}}}"


def _overlay(style, char, side, mark):
    now, new = (_font(family, style, SAMPLE, rf"{char}\cgj {mark}") for family in (r"\color{red}\Patch", r"\Trim"))
    return rf"\mbox{{\rlap{{{now}}}{new}}}"


def _the(what):
    return what if "'s anchor" in what else f"the {what}"


def _dropped_rows(rows):
    out = [r"\begin{longtable}{@{}>{\raggedright\arraybackslash}p{2.5cm}>{\raggedright\arraybackslash}p{4.4cm}lll>{\raggedright\arraybackslash}p{6.2cm}@{}}\toprule "
           r"& anchor; distance from the line & now & \textbf{proposed} & both & \\\midrule\endhead"]
    for char, side, style, what, why in rows:
        x = reference(style, char, side, what)
        (now, a), (new, b) = (_axis(kind, style, char, side) for kind in ("now", "new"))
        print(f"{style} {char} {SIDE[side]}: {a} -> {b}; from {_the(what)}: {now - x:+.1f} -> {new - x:+.1f}")
        marks = _marks(char, side)
        cells = [r"\hspace{10pt}".join(_lined(family, style, char, side, mark, x) for mark in marks) for family in (r"\Patch", r"\Trim")]
        cells.append(_overlay(style, char, side, marks[0]))
        strut = r"\rule[-%.0fpt]{0pt}{%.0fpt}" % ((23, 56) if side == BELOW else (4, 67))
        out.append(rf"{{\Patch\large {char}}} {SIDE[side]}\newline {STYLE_LABEL[style].lower()} & X {a[0]} $\to$ \textbf{{{b[0]}}}\newline "
                   rf"{_signed(now - x)} $\to$ \textbf{{{_signed(new - x)}}} from {{\Patch {_the(what)}}} & " + strut + " & ".join(cells) + rf" & {{\Patch {why}}}\\")
    return "\n".join([*out, r"\bottomrule\end{longtable}"])


def _at_text_size():
    out = [r"\begin{tabular}{@{}ll@{\hspace{18pt}}l@{}}\toprule & now & \textbf{proposed}\\\midrule"]
    for style in STYLES:
        words = r"\quad ".join(char + mark for char, side in sorted(DROPPED[style], key=lambda d: (d[1], d[0])) for mark in _marks(char, side))
        words += r"\quad ǯ" if style == "semibold_italic" else ""
        out.append(rf"{STYLE_LABEL[style]} & {_font(chr(92) + 'Patch', style, 11, words)} & {_font(chr(92) + 'Trim', style, 11, words)}\\[5pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _stay_table():
    out = [r"\begin{longtable}{@{}l>{\raggedright\arraybackslash}p{3.1cm}l>{\raggedright\arraybackslash}p{6.2cm}>{\raggedright\arraybackslash}p{11.4cm}@{}}\toprule "
           r"& & anchor & without it & why it stays\\\midrule\endhead"]
    for chars, side, style, without, why in STAY:
        anchors = r"\newline ".join(str(_axis("now", style, c, side)[1]) for c in chars[:1])
        anchors = anchors if len(chars) == 1 else "five"
        # į keeps its dot, and shows this anchor, only under U+033F and U+0342
        mark = "\u033f" if chars == "į" else MARKS[side][1]
        sample = r"\,".join(_font(r"\Patch", style, KEPT, rf"{c}\cgj {mark}") for c in chars)
        strut = r"\rule[-%dpt]{0pt}{%dpt}" % ((11, 25) if side == BELOW else (3, 27))
        out.append(rf"{strut}{sample} & {SIDE[side]}, {STYLE_LABEL[style].lower()} & {anchors} & {{\Patch {without}}} & {{\Patch {why}}}\\")
    return "\n".join([*out, r"\bottomrule\end{longtable}"])


INTRO = r"""\section*{Curated anchors that the patch reproduces within about 10 units}
\textbf{Approved 2026-12-31: the @GO@ are dropped.} This sheet is the record; its text is the proposal as it stood.

\textbf{Recommended: @GO@ of the @ALL@ leave the data files, @STAY@ stay.} (\texttt{AUDIT.md}, finding 6.) The test fonts are the whole patch without the @GO@.
\begin{enumerate}\itemsep0pt
\item \textbf{@OFF@ go because they are off the feature they were set for} (section 1), and what replaces them is nearer to it.
\item \textbf{@ON@ go although they are on their feature} (section 2): the mark moves by only 3 to 4 units, too little to need a curated anchor.
\item \textbf{@STAY@ stay} (section 3): what replaces them is further off, and in most cases it is the designer's anchor and not one of the model's.
\end{enumerate}
No deletion entry is needed: under none of the @GO@ does a designer's anchor come back.

\textbf{To look at:} section 2, if you would rather keep the exact values; then {\Patch ʀ}, which goes in semibold and stays in semibold italic.

\textcolor{red}{Red line:} the part of the letter named in the second column, along the slant. Distances are from it, in units (1000 to the em); minus is left. In the column \emph{both}, the mark as it is now is red, under the proposed one.

\subsection*{At 11 pt}
"""


def write_sheet():
    listed = {(char, side, style) for _, rows in GROUPS for char, side, style, *_ in rows}
    dropped = {(char, side, style) for style, anchors in DROPPED.items() for char, side in anchors}
    if listed != dropped:
        raise ValueError(f"GROUPS and DROPPED differ: {sorted(listed ^ dropped)}")
    off, on = (len(rows) for _, rows in GROUPS)
    stay = sum(len(chars) for chars, *_ in STAY)
    counts = {"@GO@": off + on, "@STAY@": stay, "@ALL@": off + on + stay, "@OFF@": off, "@ON@": on}
    intro = INTRO
    for key, value in counts.items():
        intro = intro.replace(key, str(value))
    body = [_head((r"\Trim", NAME)).replace("run_cap_anchors_sheet", PROPOSAL.script).replace(
        r"\usepackage{booktabs}", r"\usepackage{booktabs}\usepackage{longtable}"), intro, _at_text_size(), "\n\\newpage\n"]
    for number, (title, rows) in enumerate(GROUPS, 1):
        body += ["\\newpage\n" if number > 1 else "", rf"\section*{{{number}. {title}}}" "\n", _dropped_rows(rows), "\n"]
    body += ["\\newpage\n\\section*{3. The anchors that stay}\nShown as they are now.\n\n", _stay_table(), "\n\\end{document}\n"]
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"{counts}; wrote {TEX_PATH.name}")


def build_fonts():
    build(PROPOSAL)
