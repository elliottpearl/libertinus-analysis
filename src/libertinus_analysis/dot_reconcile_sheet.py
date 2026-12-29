# dot_reconcile_sheet.py
"""
Approved 2026-12-29 and in the patch (round_dots in font_patching_dotoutlines.py, SHIFT and FOOT in
data/precomposed_redraw.py, STEM_DOTS, the curated anchor of U+0307); the sheet is a record. Run again, it would
compare the patch with itself.

Test sheet (2026-12-29, proposal): one dot in each style, and precomposed and combining dots at the same place.

1. Shape. In the italic styles i j ʝ, U+0307, ġ (and italic ė) have a round dot; the other precomposed letters, the
   dots below, U+02D9 and dotaccent.cap (and italic U+0358) a leaning oval of the same area. All get the round one.
2. Height. U+0307 on lowercase: its foot at the height of i's dot, as the precomposed letters have it.
3. Sideways. The dots of the precomposed letters go where the patched anchors put the combining dot.
4. Semibold į ɨ ʝ and Cyrillic і ј: the dot raised to the height of i's.

Test fonts (the patch with these changes, and the stacking anchors of stage 9a set again; the kerning is the patch's):
fonts/*-dotreconcile.otf.
"""

import math
import unicodedata
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.ttLib import TTFont

from .config import TEX_DIR
from .dot_above_sheet import _family, _line, dot, foot
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_hinting import fix_bowl_hints, hint_new_glyphs
from .font_naming import save_renamed
from .font_patching_accents import _contour_bounds
from .font_patching_dotoutlines import _contours, _replay, _write
from .font_patching_inherit import find_mark_to_base_subtables
from .font_patching_stacking import patch_stacking_anchors
from .kerning_sheet import patched
from .precomposed_redraw_report import CGJ, SLOPE, STYLES, STYLE_LABEL, STYLE_TEX, Style

TEX_PATH = TEX_DIR / "dot_reconcile_test_sheet.tex"
SMALL = "ȧḃċḋėḟġḣṁṅȯṗṙṡṫẇẋẏżẛ"
CAPITALS = "ȦḂĊḊĖḞĠḢİṀṄȮṖṘṠṪẆẊẎŻ"
FOLLOW = {"ṩ": "ṡ", "Ṩ": "Ṡ"}     # with a dot below too: moved as the letter without it
NESTED = "ṤṥṦṧ"                   # the dot at 90%, beside an accent: only the shape
LOW_I = {"semibold": "įɨʝіј"}
MARK, OVAL = "uni0307", "dotaccent"
FAR = 15


def _moments(contour):
    """(centre x, centre y, area, long axis / short axis) of a contour."""
    pen = StatisticsPen()
    _replay(contour)(pen)
    middle = (pen.varianceX + pen.varianceY) / 2
    spread = math.hypot((pen.varianceX - pen.varianceY) / 2, pen.covariance)
    return pen.meanX, pen.meanY, abs(pen.area), math.sqrt((middle + spread) / (middle - spread))


def round_dots(font):
    """Every contour that is the style's leaning dot, at any place (and the 90% dots of NESTED, U+0358), as a circle of
    the same area, its centre kept. Returns the glyphs changed."""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    circle = next(_contours(glyphs, MARK))
    cx, cy, circle_area, _ = _moments(circle)
    area = _moments(next(_contours(glyphs, OVAL)))[2]
    scaled = {cmap[ord(c)] for c in NESTED + "\u0358"}
    accented = {cmap[c] for c in cmap if "\u0307" in unicodedata.normalize("NFD", chr(c))
                or "\u0323" in unicodedata.normalize("NFD", chr(c))}
    names = accented | scaled | {OVAL, "dotaccent.cap", "dotbelowcomb", cmap[0x0323], "zdotaccent.sc", "uni1ECB.dotless"}
    changed = []
    for name in sorted(names & set(font.getGlyphOrder())):
        contours, hit = list(_contours(font.getGlyphSet(), name)), False
        for i, contour in enumerate(contours):
            box = _contour_bounds([contour])
            if box[2] - box[0] > 160 or box[3] - box[1] > 160:
                continue
            x, y, a, ratio = _moments(contour)
            if not 1.05 < ratio < 1.3 or not (abs(a - area) < 0.02 * area or name in scaled):
                continue
            k = math.sqrt(a / circle_area) if name in scaled else 1
            contours[i] = [(op, tuple((round(x + (px - cx) * k), round(y + (py - cy) * k)) for px, py in pts))
                           for op, pts in circle]
            hit = True
        if hit:
            _write(font, name, lambda pen: [_replay(c)(pen) for c in contours])
            changed.append(name)
    return changed


def composed(style, char):
    """(centre x, centre y, foot) of the combining dot on the letter, as the font sets it."""
    base = unicodedata.normalize("NFD", char)[0]
    name, dx, dy = style.shape(base + chr(CGJ) + "\u0307")[-1]
    contour = next(_contours(style.glyphset, name))
    x, y, *_ = _moments(contour)
    return x + dx, y + dy, _contour_bounds([contour])[1] + dy


def offset(style, char):
    """Precomposed minus combining: (sideways, along the slant; height of the foot)."""
    contours, i = dot(style.ttfont, char)
    x, y, *_ = _moments(contours[i])
    cx, cy, low = composed(style, char)
    return round(x - cx - (y - cy) * style.slope), round(_contour_bounds([contours[i]])[1] - low)


def lower_mark(font, key, dy):
    """Raise the combining dot by dy along the slant: its mark anchors on letters go down by as much."""
    found = 0
    for index, lookup in enumerate(font["GPOS"].table.LookupList.Lookup):
        subtables = [getattr(s, "ExtSubTable", s) for s in lookup.SubTable]
        if any(s.LookupType == 4 for s in subtables):
            for sub in find_mark_to_base_subtables(font, index):
                if MARK in sub.MarkCoverage.glyphs:
                    anchor = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(MARK)].MarkAnchor
                    anchor.XCoordinate -= round(dy * SLOPE[key])
                    anchor.YCoordinate -= dy
                    found += 1
    if not found:
        raise ValueError(f"{MARK} has no mark anchor")


def move_dot(font, char, dx, dy, slope):
    contours, i = dot(font, char)
    shift = dx + round(dy * slope)
    contours[i] = [(op, tuple((x + shift, y + dy) for x, y in pts)) for op, pts in contours[i]]
    _write(font, font.getBestCmap()[ord(char)], lambda pen: [_replay(c)(pen) for c in contours])


def build_font(key):
    """One test font; (style, {what: report})."""
    font, report = TTFont(patched(key)), {}
    if key.endswith("italic"):
        report["round"] = round_dots(font)
    report["mark"] = foot(font, "i") - round(composed(Style(key), "ȯ")[2])
    lower_mark(font, key, report["mark"])
    style, moves = Style(key, font), {}
    for char in SMALL + CAPITALS:
        dx, dy = offset(style, char)
        moves[char] = (-dx, -dy)
    for char, like in FOLLOW.items():
        moves[char] = moves[like]
    for char in LOW_I.get(key, ""):
        moves[char] = (0, foot(font, "i") - foot(font, char))
    for char, (dx, dy) in moves.items():
        if dx or dy:
            move_dot(font, char, dx, dy, SLOPE[key])
    report["moves"] = moves
    patch_stacking_anchors(font, key, FONTS[f"{key}_patch"]["lookup_index"])
    done, _ = hint_new_glyphs(font, lambda f: fix_bowl_hints(f, key))
    save_renamed(done, f"fonts/LibertinusSerif-{FILES[key]}-dotreconcile.otf")
    return key, report


HEAD = r"""% Generated by run_dot_reconcile_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\setlength{\tabcolsep}{4pt}
""" + "\n".join((_family(r"\setmainfont", "patch", "patch"),
                 _family(r"\newfontfamily\New", "dotreconcile", "dotreconcile"))) + r"""
\definecolor{guide}{RGB}{215,60,60}
\begin{document}
"""
NEW = r"\New"
VERSIONS = (("now", ""), (r"\textbf{proposed}", NEW))
OTHERS = (("Gentium Plus", "GentiumPlus-Regular.ttf", "GentiumPlus-Italic.ttf"),
          ("Noto Serif", "NotoSerif-Regular.ttf", "NotoSerif-Italic.ttf"),
          ("STIX Two", "STIXTwoText-Regular.ttf", "STIXTwoText-Italic.ttf"),
          ("Junicode", "JunicodeTwoBeta-Regular.otf", "JunicodeTwoBeta-Italic.otf"))


def combining(text):
    return "".join(unicodedata.normalize("NFD", c)[0] + r"\char" + '"034F' + r"\char" + '"0307{}'
                   if unicodedata.normalize("NFD", c)[1:] == "\u0307" else c for c in text)


def signed(value):
    return f"${value:+d}$" if value else "0"


def rows(out, text, size, styles=STYLES, guide=None, gap=4):
    """Now and proposed, a pair of lines for each style."""
    out.append(r"\begin{tabular}{lll}\toprule")
    for n, s in enumerate(styles):
        for label, family in VERSIONS:
            out.append(rf"{STYLE_LABEL[s] if not family else ''} & {label} & "
                       rf"{_line(text, s, size, family, guide and guide[s])}\\[{gap}pt]")
        out.append(r"\midrule" if n < len(styles) - 1 else r"\bottomrule\end{tabular}")


def write_sheet():
    with ProcessPoolExecutor(4) as pool:
        reports = dict(pool.map(build_font, STYLES))
    now = {s: Style(s) for s in STYLES}
    i_foot = {s: foot(now[s].ttfont, "i") for s in STYLES}
    italics, spaced = ("italic", "semibold_italic"), " ".join
    mark = ", ".join(f"{STYLE_LABEL[s].lower()} {signed(reports[s]['mark'])}" for s in STYLES)
    far = {s: [c for c in CAPITALS + SMALL if abs(reports[s]["moves"][c][0]) >= FAR] for s in STYLES}
    out = [HEAD, rf"""\section*{{One dot in each style, precomposed and combining at the same place (proposal, 2026-12-29)}}
\textbf{{Recommended:}}

(1) \textbf{{Shape}}, italic styles: the round dot of i on every letter, above and below, instead of a leaning oval on most.

(2) \textbf{{Height}}: the combining dot on lowercase at the height of i's dot ({mark}). This replaces the decision of 2026-11-12, the same clearance in every style.

(3) \textbf{{Sideways}}: the precomposed dots go where the anchors put the combining dot. {FAR} units or more: {", ".join(f"{STYLE_LABEL[s].lower()} {len(far[s])}" for s in STYLES)}, of {len(SMALL + CAPITALS)} letters. ḟ ẛ Ḃ move most: judge them on the page “To judge by eye”.

(4) Semibold į ɨ ʝ and Cyrillic і ј: the dot raised to the height of i's.

\subsection*{{1. Shape, italic styles}}
"""]
    rows(out, "i j ȧ ė ġ ż Ȧ Ż ạ ị Ṣ", 54, italics)
    out.append(r"""
The alternative would be to make every dot the leaning oval, i and j too: the full stop and the colon of both italics are such ovals. The round dot is recommended because i, j, U+0307 and the diaeresis of ä ë ï ö ü have it, so the common letters stay as they are. In Gentium Plus, Noto Serif, STIX Two, Junicode and Brill the combining dot has the precomposed letters' shape in every style.

\newpage\subsection*{2. Height on lowercase}
The red line is the foot of i's dot. In each group: i, the precomposed letter, the same letter with the combining dot.

""")
    groups = r"\quad ".join("i" + c + combining(c) for c in "ȧėṅȯżḃṫ")
    rows(out, groups, 34, guide=i_foot, gap=6)
    out.append("\n\\newpage\\subsection*{3. Sideways: precomposed letters}\n")
    rows(out, spaced(SMALL), 27)
    out.append("\n\n")
    rows(out, spaced(CAPITALS), 22, gap=2)
    out.append(rf"\newpage How far each dot moves sideways, in units, to the right if positive; bold from {FAR}:" + "\n\n")
    for letters in (SMALL, CAPITALS):
        out.append(r"\begin{tabular}{l" + "r" * len(letters) + r"}\toprule & " + " & ".join(letters) + r"\\\midrule")
        for s in STYLES:
            cells = [(reports[s]["moves"][c][0]) for c in letters]
            out.append(f"{STYLE_LABEL[s]} & " + " & ".join(
                rf"\textbf{{{signed(v)}}}".replace("$", "") .replace("-", "−") if abs(v) >= FAR else signed(v) for v in cells) + r"\\")
        out.append(r"\bottomrule\end{tabular}" + "\n\n")
    out.append("Up or down (the foot of the dot):\n\n" r"\begin{tabular}{l" + "r" * len(SMALL) + r"}\toprule & " + " & ".join(SMALL) + r"\\\midrule")
    for s in STYLES:
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join(signed(reports[s]["moves"][c][1]) for c in SMALL) + r"\\")
    out.append(r"\bottomrule\end{tabular}" "\n\nṩ and Ṩ move as ṡ and Ṡ. Letters whose dot stands beside or on another accent (ṥ ṧ Ṥ Ṧ ǡ ȱ) only change shape.\n")

    out.append("\n\\newpage\\subsection*{To judge by eye: ḟ ẛ Ḃ}\nIf the dot looks better where it is now, the anchor of that letter is what should change.\n\n"
               r"\begin{tabular}{lll}\toprule & now & \textbf{proposed}\\\midrule")
    for s in STYLES:
        out.append(rf"{STYLE_LABEL[s]} & " + r"\hspace{1cm} & ".join(_line("ḟ ẛ Ḃ", s, 56, f) for _, f in VERSIONS) + r"\\[10pt]")
    out.append(r"\bottomrule\end{tabular}\hfill\begin{tabular}{lll}\toprule other fonts & roman & italic\\\midrule")
    for name, *files in OTHERS:
        cells = []
        for file in files:
            cmap = TTFont(f"fonts/{file}", lazy=True).getBestCmap()
            text = " ".join(c for c in "ḟẛḂ" if ord(c) in cmap)
            cells.append(rf"{{\fontspec{{{file}}}[Path=../fonts/]\fontsize{{38}}{{38}}\selectfont {text}}}")
        out.append(f"{name} & " + " & ".join(cells) + r"\\[8pt]")
    out.append(r"\bottomrule\end{tabular}")

    out.append("\n\n\\newpage\\subsection*{4. Semibold į ɨ ʝ, Cyrillic і ј}\nThe red line is the foot of i's dot.\n\n")
    rows(out, "i j į ɨ ʝ і ј", 54, ("semibold",), i_foot)
    out.append("\n\n\\subsection*{5. In words}\n")
    rows(out, "ġenituri, ċentru, żmien, ėjimas, viṡi, ṅi, aṁiṣa, ṙiṫi, ẇiẋiẏi; ĠENITURI, ŻMIEN, İZMİR, ṠṪṘḂ", 16, gap=0)
    out.append("\n\nWith the combining dot:\n\n")
    rows(out, combining("ġi ċi żi ėi ṡi ṅi ṁi ṙi ṫi ẇi ẋi ẏi") + r"\quad ɔ̇i ɛ̇i ə̇i ʃ̇i", 16, gap=0)
    out.append("\n\\end{document}\n")
    TEX_PATH.write_text("\n".join(out), encoding="utf-8")
    for s in STYLES:
        print(s, "mark", reports[s]["mark"], "round", len(reports[s].get("round", [])), {c: m for c, m in reports[s]["moves"].items() if any(m)})
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex {TEX_PATH.name}")
