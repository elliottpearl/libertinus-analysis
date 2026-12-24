"""
The comma above right U+0315 on capitals: the choice of 2026-12-24 (A, now in
the patch). Rows per style: the original font; A, the lowercase rule of
font_patching_aboveright.py (drawn height, moved right to MIN_GAP); and B, the
comma raised by the designer's difference between capitals and lowercase in
regular's above-right anchors (606 - 396). A and B are set with kerns,
no fonts are built. Writes tex/comma_capitals_test_sheet.tex; run after
run_patch_font.py.
"""

from pathlib import Path

from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_patching_aboveright import COMMA, MIN_GAP, ink_distance, leftmost_shift
from .font_patching_inherit import glyph_points

OUT = Path("tex/comma_capitals_test_sheet.tex")
CAPITALS = "PTCČKQLŁMNŊSŠXYWZŽ"
RAISE = 606 - 396
STYLES = [("regular", ""), ("italic", r"\itshape"), ("semibold", r"\bfseries"), ("semibold_italic", r"\bfseries\itshape")]


def shifts(style, rise):
    """{capital: how far right of its drawn position the comma, raised by rise, must go}"""
    font = TTFont(FONTS[f"{style}_patch"]["path"])
    glyphset, cmap = font.getGlyphSet(), font.getBestCmap()
    mark = [(x, y + rise) for x, y in glyph_points(glyphset, cmap[COMMA])[::2]]
    result = {}
    for ch in CAPITALS:
        glyph = cmap[ord(ch)]
        letter, advance = glyph_points(glyphset, glyph)[::2], font["hmtx"][glyph][0]
        clear = ink_distance(letter, mark, advance) >= MIN_GAP
        result[ch] = 0 if clear else max(0, round(leftmost_shift(letter, mark, MIN_GAP) - advance))
    return result


def set_row(values, rise):
    return r"\hspace{0.7em}".join(
        rf'\mbox{{{ch}\kern{dx / 1000}em\raisebox{{{rise / 1000}em}}{{\char"0315}}\kern-{dx / 1000}em a}}' for ch, dx in values.items())


def write_comma_capitals_sheet():
    rows, table = [], []
    for style, switch in STYLES:
        same, raised = shifts(style, 0), shifts(style, RAISE)
        now = r"\hspace{0.7em}".join(f'{ch}\\char"0315a' for ch in CAPITALS)
        name = style.replace("_", " ")
        rows.append(rf"\textbf{{{name}}}\par\begin{{tabular}}{{@{{}}>{{\footnotesize}}p{{3.2cm}} l@{{}}}}")
        for label, text in (("original", rf"\FOrig{switch} {now}"), ("A, in the patch", set_row(same, 0)), ("B, raised", set_row(raised, RAISE))):
            rows.append(rf"{label} & {{\Large{switch} {text}}} \\[5pt]")
        family = "FGentium"
        rows.append(rf"Gentium Plus & {{\{family}\large{switch} {now}}} \\ \end{{tabular}}\par\medskip")
        for label, values in (("A", same), ("B", raised)):
            table.append(f"{name}, {label} & " + " & ".join(str(v) for v in values.values()) + r" \\")
    body = "\n".join(rows)
    OUT.write_text(rf"""\documentclass[10pt]{{article}}
\usepackage{{fontspec}}\usepackage{{geometry}}\usepackage{{array}}
\geometry{{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1cm}}
\setlength{{\parindent}}{{0pt}}\setlength{{\parskip}}{{3pt}}
\setmainfont{{LibertinusSerif-Regular-patch.otf}}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{{Gentium Plus}}
\newfontfamily\FOrig[Path=../fonts/, UprightFont=LibertinusSerif-Regular.otf, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]{{Libertinus original}}
\begin{{document}}
\section*{{Comma above right U+0315 on capitals}}
\textbf{{A, in the patch}} (approved 2026-12-24): the rule of the lowercase letters, unchanged. The comma stays at the height it is drawn and moves right until it is {MIN_GAP} units from the letter.
\textbf{{B}}, not chosen: raised {RAISE}, as the designer's above-right anchors of C G O Q are higher than o's in regular, then moved right where needed; it stands above the capital, and meets the caron of Č Š Ž.
Each capital is followed by a.

{body}

\textbf{{How far right of its drawn position the comma moves}} (units)\par
{{\footnotesize\begin{{tabular}}{{@{{}}l *{{{len(CAPITALS)}}}{{r}}@{{}}}}
 & {" & ".join(CAPITALS)} \\ \hline
{chr(10).join(table)}
\end{{tabular}}}}
\end{{document}}
""", encoding="utf-8")
    print(f"wrote {OUT}")
