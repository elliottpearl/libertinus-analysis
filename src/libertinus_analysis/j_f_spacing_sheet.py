"""
Test sheet (2026-12-26), approved and in the patch: semibold italic j stood too far from the next letter (J_WIDTH in
font_patching_widths.py), and f from a e o c d q (SEMIBOLD_ITALIC_CHANGED in font_patching_kerning.py). Released fonts
against the patch. White space is the mean horizontal distance of the ink between the baseline and the x-height, with
default features. Writes no fonts.
"""

from pathlib import Path

import uharfbuzz as hb

from .bowl_outlines_sheet import _name
from .flat_stacks_sheet import SWITCH
from .font_patching_kerning import Gaps
from .kerning_sheet import COMPARISON, family, original, patched

STYLE = "semibold_italic"
CAP = 250      # a wider gap counts as this
PAIRS = ["ja", "ia", "je", "ie", "jo", "io", "fa", "fe", "fo", "na", "no"]


def white(font, pair):
    buffer = hb.Buffer()
    buffer.add_str(pair)
    buffer.guess_segment_properties()
    hb.shape(font.hb, buffer)
    order = font.tt.getGlyphOrder()
    (a, b), advance = (order[i.codepoint] for i in buffer.glyph_infos), buffer.glyph_positions[0].x_advance * font.scale
    left, right = font.profile(b)[0], font.profile(a)[1]
    rows = range(-font.LOW // font.STEP, (round(font.tt["OS/2"].sxHeight * font.scale) - font.LOW) // font.STEP)
    return round(sum(min(left[i] + advance - right[i], CAP) for i in rows) / len(rows))


def write_sheet():
    fonts = {s: Gaps(patched(s)) for s in SWITCH}
    names = ["Gentium", "Noto", "STIX", "Junicode", "Pagella", "Brill"]
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), SWITCH))
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}",
           r"\geometry{a4paper,landscape,left=1.1cm,right=0.9cm,top=0.9cm,bottom=0.7cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
           rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}", family(r"\Orig", "Released", [original(s) for s in SWITCH]), r"\begin{document}",
           r"\section*{Semibold italic: the space after j, and after f before a e o}",
           r"\textbf{Approved 2026-12-26, in the patch.} j is 28 narrower (advance 321, was 349), so that it stands to every next letter as i does; ĵ and ǰ follow. "
           r"ɉ keeps its width: its bar fills the space at the right. f before a e o c d q has a kern of −25; the released font had +36 before a, −36 before e and nothing before o.\par",
           r"Italic, regular and semibold needed nothing: their j already stands to the next letter as i does.\par\medskip",
           r"Mean white space between the letters, baseline to x-height, in thousandths of the type size:\par",
           r"\begin{tabular}{@{}l" + "r" * len(PAIRS) + "@{}}", " & " + " & ".join(f"{p[0]} {p[1]}" for p in PAIRS) + r"\\\hline\rule{0pt}{2.6ex}"]
    row = lambda label, values: out.append(f"{label} & " + " & ".join(map(str, values)) + r"\\")
    for s, f in fonts.items():
        if s == STYLE:
            row("Semibold italic, released", [white(Gaps(original(s)), p) for p in PAIRS])
            row(r"\textbf{Semibold italic, patch}", [rf"\textbf{{{white(f, p)}}}" if p[0] in "jf" else white(f, p) for p in PAIRS])
        else:
            row(_name(s), [white(f, p) for p in PAIRS])
    for n, c in zip(names, COMPARISON[STYLE]):
        f = Gaps(f"fonts/{c}")
        row(f"{n}, bold italic", [white(f, p) for p in PAIRS])
    out += [r"\end{tabular}\par", r"\newpage", r"\section*{Text}", r"\begin{tabular}{@{}ll@{}}"]
    for text in ("jazyk projekt major jeden joli injure ja ia", "fama facto fauna fero feudal fossa forma infans"):
        for size in (31, 12):
            rows = [("Italic", "italic", ""), ("Semibold italic, released", STYLE, r"\Orig"), ("Semibold italic, patch", STYLE, "")]
            out += [rf"{label} & {{\fontsize{{{size}}}{{{size * 1.2:.0f}}}\selectfont{command}{SWITCH[s]} {text}}}\\" + (r"[2ex]" if label.endswith("patch") else "")
                    for label, s, command in rows]
    out += [r"\end{tabular}", r"\end{document}"]
    Path("tex/j_f_spacing_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
