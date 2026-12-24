"""
Test sheet for a second above mark on a precomposed letter (č̓, Č̓): stage 9a of
the patch (font_patching_stacking.py), against Gentium Plus. Page 1: the letters
whose second mark moved most when the rule changed from the base letter's axis
("before", fonts/*-stackbase.otf) to the drawn accent's ("after", the patch);
then a set of capitals and one of lowercase letters. Combinations that Unicode has as one character, where the
designer's glyph is shown whatever the rule, are blue.
"""

import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_sortcoverage import sort_mark_to_base_coverage
from .font_patching_stacking import CAPITAL_CLEARANCE, CLEARANCE, capital_letters, lowercase_letters, set_stacking_anchors

FILES = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}
MOVED = 18  # letters per style on page 1


def build_before(style):
    """Write fonts/*-stackbase.otf, the patch with the first version of the rule. Returns [(shift, letter)], largest first."""
    patch = FONTS[f"{style}_patch"]
    font = TTFont(patch["path"])
    cmap, moves = font.getBestCmap(), []
    for letters, clearance in ((lowercase_letters(cmap), CLEARANCE), (capital_letters(cmap), CAPITAL_CLEARANCE)):
        for letter, _, after, before, _ in set_stacking_anchors(font, style, patch["lookup_index"], letters, clearance, use_accent=False):
            if before is not None:
                moves.append((after[0] - before[0], letter))
    sort_mark_to_base_coverage(font, patch["lookup_index"])
    save_renamed(font, Path(f"fonts/LibertinusSerif-{FILES[style]}-stackbase.otf"))
    return sorted(moves, key=lambda m: (-abs(m[0]), m[1]))


def _with_second_mark(letter):
    """The letter with the first of these marks that gives no precomposed character."""
    return next(letter + m for m in "\u0300\u0301\u0302" if len(unicodedata.normalize("NFC", letter + m)) == 2)


LOWER = ["č\u0313", "š\u0313", "ž\u0313", "ǰ\u0313", "ä\u0300", "ö\u0301", "ü\u0304", "ā\u0301", "ō\u0301", "ē\u0302", "ī\u0300",
         "ã\u0301", "ẽ\u0300", "õ\u0304", "ñ\u0301", "á\u0304", "à\u0303", "é\u030a", "ě\u0301", "ė\u0301", "ẅ\u0301", "ý\u0304"]
UPPER = ["Ĵ\u0301", "Č\u0313", "Š\u0313", "Ž\u0313", "Ä\u0300", "Ö\u0301", "Ü\u0304", "Ā\u0301", "Ō\u0301", "Ē\u0302", "Ī\u0300",
         "Ã\u0301", "Ẽ\u0300", "Õ\u0304", "Ñ\u0301", "Á\u0304", "É\u030c", "Ê\u0304", "Ě\u0301", "Ė\u0301", "Ẅ\u0301", "Ý\u0304"]


def _samples(samples):
    cells = []
    for s in samples:
        text = s[0] + f'\\char"{ord(s[1]):04X}'
        cells.append(rf"\textcolor{{blue}}{{{text}}}" if len(unicodedata.normalize("NFC", s)) == 1 else text)
    return r"\hspace{0.5em} ".join(cells)


def _tables(samples, rows):
    text, out = _samples(samples), []
    for name, switch in (("regular", ""), ("italic", r"\itshape"), ("semibold", r"\bfseries"), ("semibold italic", r"\bfseries\itshape")):
        out.append(rf"\subsection*{{{name}}}\begin{{tabular}}{{@{{}}>{{\footnotesize}}p{{3cm}} l@{{}}}}")
        out += [rf"{label} & {{{font}\LARGE{switch} {text}}} \\[{skip}]" for label, font, skip in rows]
        out.append(r"\end{tabular}\par")
    return "\n".join(out)


def _moved_tables(moves):
    out = []
    for (style, switch) in (("regular", ""), ("italic", r"\itshape"), ("semibold", r"\bfseries"), ("semibold_italic", r"\bfseries\itshape")):
        top = moves[style][:MOVED]
        rows = [("before", r"\Before"), ("after", ""), ("Gentium Plus", r"\FGentium")]
        out.append(rf"\subsection*{{{style.replace('_', ' ')}}}\begin{{tabular}}{{@{{}}>{{\footnotesize}}p{{2.2cm}} *{{{len(top)}}}{{c}}@{{}}}}")
        for label, font in rows:
            cells = " & ".join(rf'{{{font}\LARGE{switch} {s[0]}\char"{ord(s[1]):04X}}}' for s in (_with_second_mark(l) for _, l in top))
            out.append(rf"{label} & {cells} \\[3pt]")
        out.append(r"moved & " + " & ".join(rf"\footnotesize ${d:+d}$" for d, _ in top) + r" \\")
        out.append(r"\end{tabular}\par")
    return "\n".join(out)


def write_sheet():
    moves = {style: build_before(style) for style in FILES}
    Path("tex/stacking_anchors_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.7cm,bottom=0.5cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{0pt}\pagestyle{empty}",
        r"\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]",
        r"\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{Gentium Plus}",
        r"\newfontfamily\Before[Path=../fonts/, UprightFont=LibertinusSerif-Regular-stackbase.otf, BoldFont=LibertinusSerif-Semibold-stackbase.otf, ItalicFont=LibertinusSerif-Italic-stackbase.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-stackbase.otf]{Before}",
        r"\begin{document}",
        r"\section*{A second above mark: before and after the change of axis}",
        rf"Before: the second mark on the base letter's axis. After, in the patch: on the axis of the accent drawn on the letter. The {MOVED} letters per style that moved most; units, + is right.",
        _moved_tables(moves),
        r"\newpage",
        r"\section*{A second above mark on a precomposed capital}",
        r"The second mark takes its flatter capital form, except the hook and marks without one (U+0313). "
        r"\textcolor{blue}{Blue}: Unicode has the letter with both marks as one character, so each font shows its designer's own glyph and no rule applies.",
        _tables(UPPER, [("patch", "", "10pt"), ("Gentium Plus", r"\FGentium", "2pt")]),
        r"\newpage",
        r"\section*{A second above mark on a lowercase precomposed letter}",
        r"\textcolor{blue}{Blue}: Unicode has the letter with both marks as one character, so each font shows its designer's own glyph and no rule applies.",
        _tables(LOWER, [("patch", "", "10pt"), ("Gentium Plus", r"\FGentium", "2pt")]),
        r"\end{document}", ""]), encoding="utf-8")
