# first_accent_sheet.py
"""
Test sheet: the first accent of Ẫ Ễ Ỗ Ẵ, and of semibold italic Ẳ and Ṥ, as high as it is alone (proposal of 2026-12-31). Test fonts by
accent_proposal.build(); the rule is BESIDE_FIRST in font_patching_besideaccents.py.
"""

import math

from .accent_proposal import PATCH, REST, Proposal, _sample, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .font_patching_accents import _contour_bounds, _shifted, split_accent
from .font_patching_nestedcaron import points
from .kerning_sheet import patched
from .precomposed_redraw_report import STYLE_LABEL, STYLES
from fontTools.ttLib import TTFont

FIRST = {"Ẫ": "Â", "Ễ": "Ê", "Ỗ": "Ô", "Ẵ": "Ă"}
FIRST = {s: {**FIRST, **({"Ẳ": "Ă", "Ṥ": "Ś"} if s == "semibold_italic" else {})} for s in STYLES}
PROPOSAL = Proposal("firstaccent", "first_accent_test_sheet", "run_first_accent_sheet", "", [], (), beside_first=FIRST)
SCALE, LOW, HIGH = 170, 630, 960   # points per 1000 units; the heights shown

INTRO = r"""\section*{The first accent as high as alone: Ẫ Ễ Ỗ Ẵ, and semibold italic Ẳ Ṥ (proposal, 2026-12-31)}
In letters with two accents the first one stands as high as it does alone, except in these. The released fonts have it so, and on 2026-12-26 it was left (``the lower accent makes room for the upper''). This sheet reopens that decision.

\textbf{Recommended:} parts 1 and 2; part 3 is optional. They can be decided separately. In parts 1 and 2 both accents move together, along the slant, so that the approved gap between them stays.
\begin{enumerate}\itemsep0pt
\item \textbf{Ẫ Ễ Ỗ and Ẵ, every style:} Ẫ Ễ Ỗ 26 higher (italic 32), Ẵ 19 higher. The circumflex is then as far from the letter as on Â Ê Ô, the breve as on Ă.
\item \textbf{Ẳ, semibold italic:} 19 higher. The other styles already have the breve as on Ă.
\item \textbf{Ṥ, semibold italic:} the acute 7 lower, as on Ś; the dot stays level with that of Ṡ, and moves sideways to keep its gap of 30.
\end{enumerate}
\textbf{The cost is height:} @HEIGHTS@

\textbf{Other fonts:} Gentium, Noto Serif and Pagella do not lower the first accent; Brill and STIX Two lower it by 5 to 17, Junicode by up to 28.

\textbf{How to read it.} Each cell has the letter, then its accents alone, larger. The \textcolor{blue}{blue line} is the top of the letter without accents; the \textcolor{gray}{gray line} is the foot of the first accent where it is alone. The last row of each block is the letter with the first accent alone. Accents that move are \textcolor{red}{red}. The numbers: the nearest distance from the letter to the accents; the gap between the two accents; the height of the top. Units are per 1000. \textbf{Not in the patch.} The test fonts are the whole patch with these changes.
"""

BLOCKS = (("Ẫ", "Ễ"), ("Ỗ", "Ẵ"), ("Ẳ", "Ṥ"))
SINGLE = {"Ẫ": "Â", "Ễ": "Ê", "Ỗ": "Ô", "Ẵ": "Ă", "Ẳ": "Ă", "Ṥ": "Ś"}
PLAIN = {"Ẫ": "A", "Ễ": "E", "Ỗ": "O", "Ẵ": "A", "Ẳ": "A", "Ṥ": "S"}
WORDS = "NGUYỄN, NHỮNG CHỖ, LẪN, LẤN, LÂN, MỄ, MẾ, MÊ, SẴN, SẮN, SĂN, Ẳ, Ṥ Ś, Nguyễn, Ẫ Ấ Ầ Ẩ Â"
TALL = ("Ṏ", "Ȱ", "Ṍ", "Ǘ")


def _distance(one, two):
    return round(min(math.dist(p, q) for p in points(one) for q in points(two)))


class Letter:
    fonts = {}

    def __init__(self, file, char, plain):
        font = self.fonts.setdefault(file, None) or self.fonts.__setitem__(file, TTFont(file)) or self.fonts[file]
        cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
        letter, self.accents = split_accent(cmap, glyphs, char)
        self.accents = sorted(self.accents, key=lambda c: _contour_bounds([c])[1])
        self.letter_top, self.foot = _contour_bounds(letter)[3], _contour_bounds(self.accents)[1]
        self.top = round(_contour_bounds(self.accents)[3])
        self.clearance = _distance(letter, self.accents)
        self.gap = _distance(self.accents[:1], self.accents[1:]) if len(self.accents) > 1 else None

    def key(self):
        return repr(self.accents)

    def numbers(self):
        return ", ".join(str(n) for n in (self.clearance, self.gap, self.top) if n is not None)

    def picture(self, colours, line):
        box = _contour_bounds(self.accents)
        dx = -(box[0] + box[2]) / 2
        point = lambda p: f"({p[0] * SCALE / 1000:.2f}pt,{(p[1] - LOW) * SCALE / 1000:.2f}pt)"
        out = [rf"\useasboundingbox {point((-190, LOW))} rectangle {point((190, HIGH))};"]
        for y, colour in ((self.letter_top, "blue"), (line, "gray")):
            out.append(rf"\draw[{colour},line width=0.3pt] {point((-190, y))}--{point((190, y))};")
        for contour, colour in zip(self.accents, colours):
            path_ = ""
            for op, p in _shifted(contour, dx, 0):
                path_ += {"moveTo": lambda: point(p[0]), "lineTo": lambda: "--" + point(p[0]), "closePath": lambda: "--cycle ",
                          "curveTo": lambda: f"..controls {point(p[0])} and {point(p[1])}..{point(p[2])}"}[op]()
            out.append(rf"\path[fill={colour}]{path_};")
        return r"\begin{tikzpicture}[baseline=0pt]" + "".join(out) + r"\end{tikzpicture}"


def _block(char):
    single, plain, title = SINGLE[char], PLAIN[char], {"Ẳ": "2. ", "Ṥ": "3. "}.get(char, "1. ")
    rows = [r"\begin{minipage}{\linewidth}" rf"\subsection*{{{title}{char}, beside {single}}}", r"\begin{tabular}{@{}l*{4}{c@{\hspace{16pt}}}@{}}",
            " & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for label, family, file, text in ((r"\textbf{Proposed}", REST, lambda s: path(PROPOSAL, s), char), ("Now", PATCH, patched, char), (f"{single}", PATCH, patched, single)):
        cells = []
        for s in STYLES:
            a, now, alone = Letter(file(s), text, plain), Letter(patched(s), text, plain), Letter(patched(s), single, plain)
            old = {repr(c) for c in now.accents}
            red = family == REST and a.key() != now.key()
            colours = ["red" if red and repr(c) not in old else "black" for c in a.accents]
            cells.append((_sample(family, s, text, 46) + a.picture(colours, alone.foot), rf"\footnotesize\textcolor{{{'red' if red else 'black'}}}{{{a.numbers()}}}"))
        rows += [r"\rule{0pt}{60pt}" f"{label} & " + " & ".join(c[0] for c in cells) + r"\\", " & " + " & ".join(c[1] for c in cells) + r"\\[4pt]"]
    return "\n".join([*rows, r"\end{tabular}\end{minipage}\par\medskip"]) + "\n"


def write_first_accent_sheet(tall):
    """tall: {style: (lowest, highest)}, the tops of the letters of TALL as the font stacks them."""
    p = PROPOSAL
    heights = "; ".join(f"{STYLE_LABEL[s].lower()} " + ", ".join(f"{c} {Letter(patched(s), c, 'A').top} to {Letter(path(p, s), c, 'A').top}" for c in "ẪẴ")
                        + f" (stacks such as {' '.join(TALL)} already reach {tall[s][0]} to {tall[s][1]})" for s in STYLES)
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO.replace("@HEIGHTS@", heights + ".")]
    for chars in BLOCKS:
        body += ["\\newpage\n", *(_block(c) for c in chars)]
    body.append("\\newpage\\section*{In words}\n")
    for style in STYLES:
        rows = [f"{label} & {_sample(family, style, WORDS, size)}" + r"\\[5pt]" for size in (16, 10) for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH))]
        body += [rf"\subsection*{{{STYLE_LABEL[style]}}}" "\n", r"\begin{tabular}{@{}l@{\hspace{14pt}}l@{}}" + "\n".join(rows) + r"\end{tabular}\par" "\n"]
    body.append("\\end{document}\n")
    (TEX_DIR / f"{p.tex}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
