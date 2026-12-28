# stacked_dot_sheet.py
"""
Approved 2026-12-27: the dot at 90%, and ǡ ȱ ḗ ḕ ṓ ṑ ṍ ṏ ṹ ṻ ǟ ȫ ǖ ȭ stacked in every style; in the patch
(font_patching_accents.py, NESTED_DOT; ccmp_split_lowercase). The sheet is a record. Run again, it would compare the
patch with itself.

Test sheet (2026-12-27, proposal): precomposed letters with a dot and a second accent above, and other pairs of accents.

1. The dot of Ṥ Ṧ ṥ ṧ in the semibold styles at 100, 90 and 85% of the style's single dot (diameter), about its own centre
   (higher where it would be nearer the caron than semibold's Ṧ is, 16); in the italic styles the dot of Ṧ ṧ goes onto the caron's axis.
2. ǡ ȱ in every style: the dot as on ȧ ȯ, the macron where the font stacks it (mark on ȧ), as Ǡ Ȱ are shown already
   (split in ccmp).
3. Survey, nothing drawn: the other lowercase letters with two accents above, against the same accents stacked by the font.

Test fonts (the patch with these changes; anchors and kerning are the patch's): fonts/*-stackdot{100,90,85}.otf. In regular
and italic the dots keep their size in all three, and in ǡ ȱ the size changes in the semibold styles only.
"""

import math
import unicodedata
from concurrent.futures import ProcessPoolExecutor

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .accent_shift_sheet import ITALICS, ROMANS, Measured
from .config import TEX_DIR
from .dot_above_sheet import _num
from .flat_stacks_sheet import FILES
from .font_hinting import fix_bowl_hints, hint_new_glyphs
from .font_naming import save_renamed
from .font_patching_accents import _contour_bounds
from .font_patching_dotoutlines import _contours, _replay, _write
from .kerning_sheet import patched
from .precomposed_redraw_report import CGJ, SLOPE, STYLES, STYLE_LABEL, STYLE_TEX, Style

TEX_PATH = TEX_DIR / "stacked_dot_test_sheet.tex"
SIZES = (100, 90, 85)
BOLD = ("semibold", "semibold_italic")
S_LETTERS = "ṤṦṥṧ"
MACRON = {"ǡ": "ȧ", "ȱ": "ȯ"}
SINGLE = {"Ṥ": "Ṡ", "Ṧ": "Ṡ", "ṥ": "ṡ", "ṧ": "ṡ", "ǡ": "ȧ", "ȱ": "ȯ"}
NEAREST = 16   # of the dot to the caron in Ṧ ṧ: semibold Ṧ now
SURVEY = "ǟȫǖṻȭṓḗṑḕṍṹṏǘǜǚḯǻ"


def moved(contours, dx, dy):
    return [[(op, tuple((x + dx, y + dy) for x, y in args)) for op, args in c] for c in contours]


def middle(box, slope):
    """The box's middle across the slant."""
    return (box[0] + box[2]) / 2 - slope * (box[1] + box[3]) / 2


def split_dot(style, char):
    """(other contours, dot) of a precomposed letter: the dot is the roundish contour above the letter, under 130 wide."""
    contours = list(_contours(style.glyphset, style.cmap[ord(char)]))
    boxes = [_contour_bounds([c]) for c in contours]
    (i,) = [i for i, b in enumerate(boxes) if b[1] > 400 and b[2] - b[0] < 130 and b[3] - b[1] < 130]
    return contours[:i] + contours[i + 1:], contours[i]


def single_dot(style, char, percent):
    """The dot of the one-accent letter, scaled; its middle at (0, 0)."""
    _, dot = split_dot(style, SINGLE[char])
    x0, y0, x1, y1 = _contour_bounds([dot])
    k, pen = percent / 100, RecordingPen()
    _replay(dot)(TransformPen(pen, (k, 0, 0, k, -k * (x0 + x1) / 2, -k * (y0 + y1) / 2)))
    return pen.value


def _points(contour):
    out, last = [], None
    for op, args in contour:
        if op == "curveTo":
            for i in range(1, 13):
                t = i / 12
                out.append(tuple((1 - t) ** 3 * last[k] + 3 * (1 - t) ** 2 * t * args[0][k] + 3 * (1 - t) * t * t * args[1][k] + t ** 3 * args[2][k] for k in (0, 1)))
        elif op == "lineTo":
            out += [tuple(last[k] + (args[0][k] - last[k]) * i / 12 for k in (0, 1)) for i in range(1, 13)]
        elif op == "moveTo":
            out.append(args[0])
        if args:
            last = args[-1]
    return out


def distance(style, char):
    """The nearest distance from the dot to the rest of the glyph."""
    return nearest(*split_dot(style, char))


def nearest(rest, dot):
    points = _points(dot)
    return round(min(math.dist(a, b) for c in rest for b in _points(c) for a in points))


def accents(style, text, top):
    """Boxes of the contours above the letter in shaped text, lowest first."""
    boxes = []
    for name, x, y in style.shape(text):
        for c in _contours(style.glyphset, name):
            b = _contour_bounds([c])
            boxes.append((b[0] + x, b[1] + y, b[2] + x, b[3] + y))
    return [b for b in sorted(boxes, key=lambda b: b[1]) if b[1] > top - 15]


def pair(style, char, stacked=False):
    """Of a letter with two accents: first accent's foot over the letter, gap between the accents, lean of the second."""
    base, first, second = unicodedata.normalize("NFD", char)
    letter = {"i": "ı"}.get(base, base)
    top = _contour_bounds(list(_contours(style.glyphset, style.cmap[ord(letter)])))[3]
    one = unicodedata.normalize("NFC", base + first)
    boxes = accents(style, one + chr(CGJ) + second if stacked else char, top)
    parts = 2 if first in "\u0308\u030A" else 1   # two dots; the ring's two contours
    low, high = boxes[:parts], boxes[parts:]

    def union(group):
        return tuple(f(b[i] for b in group) for i, f in enumerate((min, min, max, max)))
    a, b = union(low), union(high)
    return round(a[1] - top), round(b[1] - a[3]), round(middle(b, style.slope) - middle(a, style.slope))


def build_font(job):
    key, percent = job
    style, font = Style(key), TTFont(patched(key))
    size = percent if key in BOLD else None
    for char in S_LETTERS:
        rest, dot = split_dot(style, char)
        box = _contour_bounds([dot])
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        if char in "Ṧṧ" and style.slope:
            caron = max((_contour_bounds([c]) for c in rest), key=lambda b: b[1])
            cx = middle(caron, style.slope) + style.slope * cy
        new = (moved([single_dot(style, char, size)], round(cx), round(cy)) if size
               else moved([dot], round(cx - (box[0] + box[2]) / 2), 0))
        rise, start = 0, new
        while size and char in "Ṧṧ" and nearest(rest, new[0]) < NEAREST:   # up along the slant, clear of the caron
            rise += 1
            new = moved(start, round(rise * style.slope), rise)
        _write(font, style.cmap[ord(char)], lambda pen: [_replay(c)(pen) for c in rest + new])
    for char, one in MACRON.items():
        letter, dot = split_dot(style, one)
        old = max((_contour_bounds([c]) for c in _contours(style.glyphset, style.cmap[ord(char)]) if _contour_bounds([c])[1] < 100), key=lambda b: b[2] - b[0])
        base = max((_contour_bounds([c]) for c in letter), key=lambda b: b[2] - b[0])
        name, x, y = style.shape(one + chr(CGJ) + "\u0304")[-1]
        if size:
            box = _contour_bounds([dot])
            (dot,) = moved([single_dot(style, char, size)], round((box[0] + box[2]) / 2), round((box[1] + box[3]) / 2))
        whole = letter + [dot] + moved(list(_contours(style.glyphset, name)), x, y)
        whole = moved(whole, round(old[0] - base[0]), 0)   # the letter stays where it is in the glyph
        _write(font, style.cmap[ord(char)], lambda pen: [_replay(c)(pen) for c in whole])
    done, _ = hint_new_glyphs(font, lambda f: fix_bowl_hints(f, key))
    save_renamed(done, f"fonts/LibertinusSerif-{FILES[key]}-stackdot{percent}.otf")
    return job


def _family(command, build):
    return (rf"{command}{{LibertinusSerif-Regular-{build}.otf}}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-{build}.otf, "
            rf"ItalicFont=LibertinusSerif-Italic-{build}.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-{build}.otf]")


FAMILY = {100: r"\DotFull", 90: r"\DotNinety", 85: r"\DotLess"}
HEAD = r"""% Generated by run_stacked_dot_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\setlength{\tabcolsep}{6pt}
""" + "\n".join([_family(r"\setmainfont", "patch")] + [_family(rf"\newfontfamily{c}", f"stackdot{p}") for p, c in FAMILY.items()]) + r"""
\definecolor{guide}{RGB}{215,60,60}\newcommand{\bad}[1]{\textcolor{guide}{\textbf{#1}}}
\begin{document}
\section*{Dots with a second accent, and other pairs of accents (proposal, 2026-12-27)}
"""


def _set(text, style, size, family=""):
    return rf"{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size * 1.15:.0f}}}\selectfont {text}}}"


def _dot_size(style, char):
    b = _contour_bounds([split_dot(style, char)[1]])
    return b[2] - b[0], b[3] - b[1]


def write_sheet():
    jobs = [(s, p) for s in STYLES for p in SIZES]
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(build_font, jobs))
    now = {s: Style(s) for s in STYLES}
    new = {(s, p): Style(s, TTFont(f"fonts/LibertinusSerif-{FILES[s]}-stackdot{p}.otf")) for s, p in jobs}
    out = [HEAD, r"""\textbf{Recommended:}
(1) in the semibold styles the dot of Ṥ Ṧ ṥ ṧ at 90\% of the single dot (ṥ ṧ and semibold Ṧ have it already);
(2) in the italic styles the dot of Ṧ ṧ on the caron's axis;
(3) ǡ ȱ in every style: the dot as on ȧ ȯ, at full size, and the macron stacked over it as on Ǡ Ȱ;
(4) of the other pairs (section 3), stack only the faulty ones, as in (3): ṍ ṏ in regular, italic and semibold; ṓ ṑ in italic; ṹ in semibold; ḗ ḕ in semibold italic.

\subsection*{1. Dot with acute or caron}
\begin{tabular}{lllll}\toprule & now & 100\% & \textbf{90\%, recommended} & 85\%\\\midrule"""]
    for s in STYLES:
        cells = [_set(S_LETTERS, s, 50)]
        if s in BOLD:
            cells += [_set(S_LETTERS, s, 50, FAMILY[p]) for p in SIZES]
        else:
            cells += ["", _set(S_LETTERS, s, 50, FAMILY[90]) if s == "italic" else "not changed", ""]
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join(cells) + r"\\[8pt]")
    out.append(r"\bottomrule\end{tabular}" "\n\nIn italic only the place of the dot of Ṧ ṧ changes, not its size.\n\n"
               r"\newpage Beside the single dot, at text size: " "\n\n" r"\begin{tabular}{lll}\toprule")
    sample = "ṠṤ ṠṦ ŚṤ ŠṦ ṡṥ ṡṧ śṥ šṧ"
    for s in STYLES:
        for label, family in [("now", "")] + ([(rf"{p}\%", FAMILY[p]) for p in SIZES] if s in BOLD else [("on the axis", FAMILY[90])] if s == "italic" else []):
            out.append(f"{STYLE_LABEL[s] if not family else ''} & {label} & {_set(sample, s, 25, family)}" r"\\")
        out.append(r"\midrule" if s != "semibold_italic" else r"\bottomrule\end{tabular}")
    out.append("\n\n\\newpage The dot (width × height, and in \\% of the single dot's width), its middle right of the caron's across the slant, and the nearest distance from the dot to the other ink:\n\n"
               r"\begin{tabular}{llrrrrrrrrrr}\toprule & & \multicolumn{4}{c}{size} & \multicolumn{2}{c}{off the axis} & \multicolumn{4}{c}{distance}\\ & & "
               + " & ".join(S_LETTERS + "Ṧṧ" + S_LETTERS) + r"\\\midrule")
    for s in STYLES:
        rows = [("now", now[s])] + ([(rf"{p}\%", new[s, p]) for p in SIZES] if s in BOLD else [("on the axis", new[s, 90])] if s == "italic" else [])
        for label, st in rows:
            sizes = []
            for c in S_LETTERS:
                w, h = _dot_size(st, c)
                sizes.append(rf"{w:.0f}×{h:.0f} ({100 * w / _dot_size(now[s], SINGLE[c])[0]:.0f})")
            axis = []
            for c in "Ṧṧ":
                rest, dot = split_dot(st, c)
                caron = max((_contour_bounds([k]) for k in rest), key=lambda b: b[1])
                axis.append(_num(round(middle(_contour_bounds([dot]), st.slope) - middle(caron, st.slope))))
            out.append(f"{STYLE_LABEL[s] if label == 'now' else ''} & {label} & " + " & ".join(sizes + axis + [str(distance(st, c)) for c in S_LETTERS]) + r"\\")
        out.append(r"\midrule" if s != "semibold_italic" else r"\bottomrule\end{tabular}")
    out.append("\n\n\\subsection*{The comparison fonts}\nThe height of the dot in \\% of the single dot's on Ṡ or ṡ. Brill is measured, not drawn.\n\n")
    for title, group in (("roman", ROMANS), ("italic", ITALICS)):
        out.append(r"\begin{tabular}[t]{lrrrrrr}\toprule " + title + r" & Ṥ & Ṧ & ṥ & ṧ & Ǡ & ǡ\\\midrule")
        for name, file in group:
            m = Measured(f"fonts/{file}")
            cells = [_relative(m, c, one) for c, one in zip("ṤṦṥṧǠǡ", "ṠṠṡṡȦȧ")]
            if any(cells):
                out.append(f"{name} & " + " & ".join(cells) + r"\\")
        out.append(r"\bottomrule\end{tabular}\hspace{1.5cm}")

    # 2. dot and macron
    out.append(r"""
\newpage\subsection*{2. Dot with macron}
Ǡ and Ȱ are not shown with the designer's glyphs, in which the macron is cut in two round the dot: since 2026-12-24 the font splits them into Ȧ Ȯ and a macron. ǡ and ȱ do show the designer's glyphs, and these disagree with ȧ ȯ and with each other. Proposed: ǡ ȱ built the same way as Ǡ Ȱ.

\begin{tabular}{lllllll}\toprule & ȧ ȯ & now & \textbf{100\%, recommended} & 90\% & 85\% & Ǡ Ȱ\\\midrule""")
    for s in STYLES:
        smaller = [_set("ǡȱ", s, 58, FAMILY[p]) for p in SIZES[1:]] if s in BOLD else ["", ""]
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join([_set("ȧȯ", s, 58), _set("ǡȱ", s, 58), _set("ǡȱ", s, 58, FAMILY[100]), *smaller, _set("ǠȰ", s, 50)]) + r"\\[10pt]")
    out.append(r"\bottomrule\end{tabular}" "\n\n\\newpage The foot of the dot over the letter (on ȧ ȯ, then on ǡ ȱ), the gap between dot and macron, and the macron's middle right of the dot's:\n\n"
               r"\begin{tabular}{llrrrrrrrr}\toprule & & \multicolumn{4}{c}{foot of the dot} & \multicolumn{2}{c}{gap} & \multicolumn{2}{c}{lean}\\ & & ȧ & ȯ & ǡ & ȱ & ǡ & ȱ & ǡ & ȱ\\\midrule")
    for s in STYLES:
        single = []
        for c in "ȧȯ":
            top = _contour_bounds(list(_contours(now[s].glyphset, now[s].cmap[ord({"ȧ": "a", "ȯ": "o"}[c])])))[3]
            single.append(round(_contour_bounds([split_dot(now[s], c)[1]])[1] - top))
        for label, st in (("now", now[s]), (r"\textbf{proposed}", new[s, 100])):
            a, o = pair(st, "ǡ"), pair(st, "ȱ")
            out.append(f"{STYLE_LABEL[s] if label == 'now' else ''} & {label} & " + " & ".join(map(_num, (*single, a[0], o[0], a[1], o[1], a[2], o[2]))) + r"\\")
    out.append(r"\bottomrule\end{tabular}" "\n\nThe gap between dot and macron in the comparison fonts:\n\n")
    for title, group in (("roman", ROMANS), ("italic", ITALICS)):
        out.append(r"\begin{tabular}[t]{lrrrr}\toprule " + title + r" & Ǡ & Ȱ & ǡ & ȱ\\\midrule")
        for name, file in group:
            m = Measured(f"fonts/{file}")
            cells = [_other_gap(m, c) for c in "ǠȰǡȱ"]
            if any(cells):
                out.append(f"{name} & " + " & ".join(cells) + r"\\")
        out.append(r"\bottomrule\end{tabular}\hspace{1.5cm}")

    # 3. survey
    out.append(r"""
\newpage\subsection*{3. The other lowercase pairs: designer's glyph, and the same accents stacked by the font}
In each cell the designer's letter (now), then the letter with one accent and a combining mark, as the font stacks them. The Vietnamese pairs are left out: their accents belong side by side.

""")
    half = (len(SURVEY) + 1) // 2
    for chars in (SURVEY[:half], SURVEY[half:]):
        out.append(r"\begin{tabular}{l" + "l" * len(chars) + r"}\toprule")
        for s in STYLES:
            cells = []
            for c in chars:
                d = unicodedata.normalize("NFD", c)
                one = unicodedata.normalize("NFC", d[:2])
                cells.append(_set(c + r"\hspace{1pt}" + one + chr(CGJ) + d[2], s, 27))
            out.append(f"{STYLE_LABEL[s]} & " + " & ".join(cells) + r"\\[4pt]")
        out.append(r"\bottomrule\end{tabular}" "\n\n")
    out.append(r"""\newpage Three numbers: how much lower or higher the first accent stands than on the letter with that accent alone; the gap between the two accents (negative: the second dips into the first); how far the second leans right of the first, across the slant. Small, the gap and lean as the font stacks them. \bad{Red}: first accent moved by 8 or more, gap 0 to 15, or lean 30 or more from the stacked one.

\begin{tabular}{l""" + "l" * 4 + r"}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule")
    flagged = []
    for c in SURVEY:
        cells = []
        for s in STYLES:
            a, b = pair(now[s], c), pair(now[s], c, True)
            step = a[0] - b[0]
            marks = [abs(step) >= 8, 0 <= a[1] < 16, abs(a[2] - b[2]) >= 30]
            if any(marks):
                flagged.append((c, s, step, a[1:], b[1:]))
            shown = [rf"\bad{{{_num(v)}}}" if m else _num(v) for v, m in zip((step, a[1], a[2]), marks)]
            cells.append(", ".join(shown) + rf" {{\footnotesize\textcolor{{gray}}{{({_num(b[1])}, {_num(b[2])})}}}}")
        out.append(f"{c} & " + " & ".join(cells) + r"\\")
    out.append(r"""\bottomrule\end{tabular}

\subsection*{What stands out}
\textbf{ṍ ṏ}: in regular, italic and semibold the tilde is 22 lower than on õ (in ṹ and ȭ it is not); in italic ṏ the diaeresis also stands 39 right of the tilde.\\
\textbf{ṓ ṑ, italic}: the macron is as high as on ō, but the accent is not raised with it: gaps 12 and 2.\\
\textbf{ṹ, semibold}: the acute nearly touches the tilde (5).\\
\textbf{ḗ ḕ, semibold italic}: the accents stand 50 left of where the font stacks them, and of ṓ ṑ in the same style. Italic ḗ ḕ have the same fault, 32 left.\\
\textbf{ǘ ǜ ḯ}: the accent dips between the two dots in every style, on purpose; not a fault. ǚ is close, but alike in the four styles.\\
\textbf{ǟ ȫ ǖ ȭ}: consistent within each style, but tight in the semibold styles (18 to 29, where the font stacks at 60). They could be stacked too, for the same look as ǡ ȱ as proposed.
\end{document}
""")
    TEX_PATH.write_text("\n".join(out), encoding="utf-8")
    for f in flagged:
        print(*f)
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex {TEX_PATH.name}")


def _above(m, char):
    top = max(b[3] for b in m._boxes(unicodedata.normalize("NFD", char)[0]))
    return [b for b in m._boxes(char) if b[1] > top - 15 / m.scale]


def _is_dot(b):
    w, h = b[2] - b[0], b[3] - b[1]
    return 0.7 < w / h < 1.4


def _relative(m, char, one):
    if ord(char) not in m.cmap or ord(one) not in m.cmap:
        return ""
    single = _above(m, one)[0]
    dots = [b for b in _above(m, char) if _is_dot(b) and (b[3] - b[1]) <= 1.05 * (single[3] - single[1])]
    return f"{100 * (dots[0][3] - dots[0][1]) / (single[3] - single[1]):.0f}" if len(dots) == 1 else "?"


def _other_gap(m, char):
    if ord(char) not in m.cmap:
        return ""
    low, high = sorted(_above(m, char), key=lambda b: b[1])
    return str(round((high[1] - low[3]) * m.scale))
