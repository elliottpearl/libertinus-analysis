"""
Test sheet (2026-12-24): the patch's stacked flat marks on capitals and on letters
with an ascender, and the designer's precomposed letters whose accents are not the
flat drawings, against the same letters composed from marks. No test fonts.

The flat drawings were compared with the accents of every precomposed Latin letter:
with one accent, every capital has the flat one where the mark has a flat form. The
others are the double-accented capitals (OWN, VIETNAMESE; most have a
second accent drawn for the glyph; Ẩ Ẳ Ể Ổ have the flat hook) and the letters on h and k (ASCENDER).
"""

import unicodedata as ud
from pathlib import Path

from .flat_stacks_sheet import CGJ, FILES, SWITCH, composed, split, tex

CAPITALS = ["Ā́", "Ĩ́", "Ẽ̀", "Î́", "Ū̀", "Ṽ́", "V̄̀", "Ɔ̃́", "Ɔ̄́", "Ɛ̃̀", "Ɛ̂̃", "Ŋ̄́", "Ɨ̃́", "Ə̌̄"]
ASCENDERS = ["b̃́", "d̄́", "h̃́", "k̄̀", "l̃́", "l̄́", "ɓ̃́", "ɖ̄̀", "ɦ̃́", "ɬ̄́", "ʃ̃̀", "ʎ̃́", "β̃́", "θ̄̀"]
OWN = "Ḗ Ḕ Ṓ Ṑ Ṍ Ṏ Ṹ Ṻ Ǖ Ǘ Ǚ Ǜ Ḯ Ǟ Ȫ Ȭ Ǡ Ȱ Ǻ Ṥ Ṧ".split()
VIETNAMESE = "Ấ Ầ Ẩ Ẫ Ắ Ằ Ẳ Ẵ Ế Ề Ể Ễ Ố Ồ Ổ Ỗ".split()
ASCENDER = "ḱ ǩ ȟ ḧ ĥ ĺ".split()
SECOND = ["ĥ́", "ĺ̃", "ḱ̄", "ǩ́", "ȟ̃", "ḧ́", "ḹ́", "ḟ́", "ẛ́", "ḃ́", "ḋ̃", "ḣ̄", "ṫ́", "ẗ́"]


def from_marks(letter):
    """A letter with one accent, from the bare letter and the mark."""
    c, above, _ = split(letter)[0]
    return c + CGJ + "".join(above)


def table(blocks, size, gap, label_width="4.4cm"):
    """blocks: [(label, font, samples, f)], repeated per style."""
    out = [rf"\begin{{tabular}}{{@{{}}>{{\footnotesize}}p{{{label_width}}} l@{{}}}}"]
    for style in FILES:
        for k, (label, fam, samples, f) in enumerate(blocks):
            text = rf"\hspace{{{gap}}}".join(tex(f(ud.normalize("NFC", t))) for t in samples)
            out.append(rf"{style.replace('_', ' ')}{label} & {{{fam}\fontsize{{{size}}}{{{size * 1.2:.0f}}}\selectfont{SWITCH[style]} {text}}} \\[{9 if k == len(blocks) - 1 else 1}pt]")
    return "\n".join([*out, r"\end{tabular}\par"])


def write_sheet():
    same = lambda t: t
    options = "Path=../fonts/, UprightFont=LibertinusSerif-Regular-patch.otf, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf"
    against = lambda letters, f, label=", built from marks": [(", designer", r"\Orig", letters, same), (label, "", letters, f), (", Gentium Plus", r"\FGentium", letters, same)]
    Path("tex/capital_stacks_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[{options}]{{LibertinusSerifPatch}}",
        r"\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{Gentium Plus}",
        r"\newfontfamily\Orig[Path=../fonts/, UprightFont=LibertinusSerif-Regular.otf, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]{Original}",
        r"\begin{document}",
        r"\section*{Two above marks on capitals and ascenders: flat, in the patch}",
        r"No precomposed letter with both marks exists for these. Each mark that has a flat form takes it (the macron has none).\par\medskip",
        table([(", capitals", "", CAPITALS, same), (", ascenders", "", ASCENDERS, same)], 32, "0.42em"),
        r"\newpage",
        r"\section*{The designer's double-accented capitals}",
        r"The second accent is mostly drawn for the glyph, smaller than the flat mark, and often beside the first (Ṥ Ṧ: the usual acute or caron, with the dot beside or in it). Decided 2026-12-24: the patch splits 19 of them into the capital with its first accent and a flat mark above it, like Ā́; Ṥ Ṧ stay the designer's. Designer: the original fonts.\par\medskip",
        table(against(OWN, same, ", patch"), 26, "0.32em"),
        r"\newpage",
        r"\section*{The Vietnamese capitals}",
        r"Drawn in the Vietnamese manner, the second accent beside the circumflex or breve; Ẩ Ẳ Ể Ổ use the flat hook. They stay as they are. Built from marks: for comparison only, typed as Ê + CGJ (U+034F) + acute.\par\medskip",
        table(against(VIETNAMESE, composed), 28, "0.45em"),
        r"\newpage",
        r"\section*{The designer's accents on ascenders}",
        r"One accent. The designer's ḱ ǩ ȟ have the ordinary drawing (ĥ in regular its own), and they and ḧ stand beside the ascender or low over it; ĺ, and ĥ but in regular, are flat and above it. "
        r"The patch redraws ḱ ǩ ȟ ḧ ĥ to match the letters built from marks (stage 9-, 2026-12-26; precomposed\_redraw\_sheet.pdf).\par\medskip",
        table(against(ASCENDER, from_marks), 28, "0.6em"),
        r"\newpage",
        r"\section*{A second mark on precomposed letters with an ascender}",
        r"Stage 9a, since 2026-12-27: flat, above the first accent; on ḃ ḋ ḣ over the plain letter's anchor; on ṫ ẗ the ordinary mark. Not the apostrophe carons ď ľ ť.\par\medskip",
        table([("", "", SECOND, same)], 24, "0.6em"),
        r"\end{document}", ""]), encoding="utf-8")
