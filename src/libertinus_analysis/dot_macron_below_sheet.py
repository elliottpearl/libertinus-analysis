# dot_macron_below_sheet.py
"""
Approved 2026-12-27 with the alternative for the dot, -70, and with the wider band, and in the patch (font_patching_accents.py,
TOP); the sheet is a record. Run again, it would compare the patch with itself.

Test sheet (2026-12-27, proposal): the height of the dot below and the macron below, precomposed and combining, in all
four styles.

The top of the mark, from the baseline. Macron: -87 in every style, where the combining macron stands already, and
where the precomposed letters of regular and italic have it. Dot: -87 (recommended: level with the macron, decided for
the combining dot on 2026-11-12), or -70, as in Brill (the alternative). The diaeresis below follows the dot. Every mark
moves along the slant; its drawing stays.

Apart from that: below anchors that are 10 to 17 low, because the letter's overshoot is just outside the style's baseline
band (semibold b, ɯ ɹ ...), go to the baseline reference, as with semibold italic's band of -20.

Test fonts (the patch with these changes; the kerning is the patch's): fonts/*-belowmarks.otf, the dot at -87;
fonts/*-belowmarkshigh.otf, the dot at -70. The rest is the same in both.
"""

import unicodedata
from concurrent.futures import ProcessPoolExecutor
from statistics import median

from fontTools.ttLib import TTFont

from .accent_shift_sheet import ITALICS, ROMANS, Measured
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_hinting import fix_bowl_hints, hint_new_glyphs
from .font_naming import save_renamed
from .font_patching_accents import _contour_bounds, _shifted, dot_distance
from .font_patching_dotless import DOTLESS
from .font_patching_dotoutlines import _contours, _replay, _write
from .fontmetrics_helpers import ANCHOR_Y_REF_OPT
from .kerning_sheet import patched
from .precomposed_redraw_report import CGJ, SLOPE, STYLES, STYLE_LABEL, STYLE_TEX, Style, _letters

TEX_PATH = TEX_DIR / "dot_macron_below_test_sheet.tex"
DOT, MACRON, DIAERESIS = "\u0323", "\u0331", "\u0324"
LEVEL, HIGH = -87, -70
BAND = -20   # semibold italic's baseline band; the others end at -12
BASELINE = ANCHOR_Y_REF_OPT["regular"]["base"]
S, SI = "semibold", "semibold_italic"
SUFFIX = {LEVEL: "belowmarks", HIGH: "belowmarkshigh"}


def with_mark(mark):
    """The precomposed letters with that mark below, capitals first."""
    chars = [chr(cp) for cp, text in _letters().items() if mark in text[1:]]
    return sorted(chars, key=lambda c: (c.islower(), unicodedata.normalize("NFD", c)))


DOTS, MACRONS, DIAERESES = map(with_mark, (DOT, MACRON, DIAERESIS))


def _below(contours):
    """Indices of the mark's contours: wholly under the baseline and no higher than a dot (not y's tail)."""
    boxes = [_contour_bounds([c]) for c in contours]
    return [i for i, b in enumerate(boxes) if b[3] < -30 and b[3] - b[1] < 135]


def glyph_contours(font, name):
    return list(_contours(font.getGlyphSet(), name))


def top(font, char):
    """The top of the mark below in the precomposed glyph."""
    contours = glyph_contours(font, font.getBestCmap()[ord(char)])
    return round(max(_contour_bounds([contours[i]])[3] for i in _below(contours)))


def composed(style, base, mark):
    """(top of the combining mark on the letter, its nearest distance to the letter)."""
    shaped = [g for g in style.shape(base + chr(CGJ) + mark) if glyph_contours(style.ttfont, g[0])]
    (letter, lx, ly), (name, x, y) = shaped[0], shaped[-1]
    contours = [_shifted(c, x - lx, y - ly) for c in glyph_contours(style.ttfont, name)]
    near = min(dot_distance(glyph_contours(style.ttfont, letter), c) for c in contours)
    return round(max(_contour_bounds([c])[3] for c in contours)), near


def _move(font, name, target, slope, count):
    contours = glyph_contours(font, name)
    found = _below(contours)
    if len(found) != count:
        raise ValueError(f"{name}: {len(found)} contours below, not {count}")
    dy = round(target - max(_contour_bounds([contours[i]])[3] for i in found))
    if dy:
        for i in found:
            contours[i] = _shifted(contours[i], round(dy * slope), dy)
        _write(font, name, lambda pen: [_replay(c)(pen) for c in contours])
    return dy


def _subtables(font):
    """Every mark-to-base subtable: the main lookup's and the dot lookup's."""
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if hasattr(sub, "MarkCoverage") and hasattr(sub, "BaseCoverage"):
                yield sub


def _move_mark(font, glyph, dy, slope):
    """Raise the mark by dy along the slant: its anchor goes the other way."""
    for sub in _subtables(font):
        if dy and glyph in sub.MarkCoverage.glyphs:
            anchor = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(glyph)].MarkAnchor
            anchor.XCoordinate -= round(dy * slope)
            anchor.YCoordinate -= dy


def low_anchors(style):
    """{letter: (glyph, bottom, anchor Y)}: below anchors under the reference though the letter's bottom is within BAND."""
    out = {}
    for cp, name in style.cmap.items():
        anchor = style.anchors.get(name, {}).get(2)
        contours = glyph_contours(style.ttfont, name) if anchor is not None else []
        if contours and unicodedata.category(chr(cp))[0] == "L":
            low = _contour_bounds(contours)[1]
            if BAND <= low < -11 and BASELINE - 20 < anchor.YCoordinate < BASELINE:
                out[chr(cp)] = (name, round(low), anchor.YCoordinate)
    return out


def build_font(job):
    """One test font; (job, {letter or mark: dy})."""
    key, height = job
    style = Style(key)
    font, slope = TTFont(patched(key)), SLOPE[key]
    moves = {}
    for chars, mark, target, count in ((DOTS, DOT, height, 1), (MACRONS, MACRON, LEVEL, 1), (DIAERESES, DIAERESIS, height, 2)):
        for char in chars:
            name = style.cmap[ord(char)]
            moves[char] = _move(font, name, target, slope, count)
            if name in DOTLESS and DOTLESS[name] in font.getGlyphOrder():
                _move(font, DOTLESS[name], target, slope, count)
        moves[mark] = target - composed(style, "o", mark)[0]
        _move_mark(font, style.cmap[ord(mark)], moves[mark], slope)
    index, low = FONTS[f"{key}_patch"]["lookup_index"], low_anchors(style)
    for lookup_sub in font["GPOS"].table.LookupList.Lookup[index].SubTable:
        sub = getattr(lookup_sub, "ExtSubTable", lookup_sub)
        for name, _, y in low.values():
            if name in sub.BaseCoverage.glyphs:
                anchor = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(name)].BaseAnchor[2]
                anchor.XCoordinate += round((BASELINE - y) * slope)
                anchor.YCoordinate = BASELINE
    done, _ = hint_new_glyphs(font, lambda f: fix_bowl_hints(f, key))
    save_renamed(done, f"fonts/LibertinusSerif-{FILES[key]}-{SUFFIX[height]}.otf")
    return job, moves


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _num(value):
    return f"{value:g}".replace("-", "$-$")


def _spread(values):
    low, high = min(values), max(values)
    return _num(low) if low == high else f"{_num(low)} to {_num(high)}"


def _tex(text):
    return "".join(rf'\char"{ord(c):04X}\relax ' if unicodedata.combining(c) else c for c in text)


def _cgj(bases, mark):
    return " ".join(b + mark for b in bases)


def _line(text, style, size, family="", height=None):
    """A row of glyphs, with a thin line at `height` (font units)."""
    guide = (rf"\rlap{{\textcolor{{guide}}{{\rule[{height * size / 1000:.2f}pt]{{\wd0}}{{0.2pt}}}}}}" if height else "")
    return rf"\leavevmode\sbox0{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size}}}\selectfont {_tex(text)}}}{guide}\usebox0"


def _family(command, suffix):
    return (rf"{command}{{LibertinusSerif-Regular-{suffix}.otf}}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-{suffix}.otf, "
            rf"ItalicFont=LibertinusSerif-Italic-{suffix}.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-{suffix}.otf]")


OPEN_FONTS = [("Gentium Plus", "Gentium", "GentiumPlus-{}.ttf", ("Regular", "Italic", "Bold", "BoldItalic")),
              ("STIX Two", "Stix", "STIXTwoText-{}.ttf", ("Regular", "Italic", "Bold", "BoldItalic")),
              ("Noto Serif", "Noto", "NotoSerif-{}.ttf", ("Regular", "Italic", "Bold", "BoldItalic"))]


def _open_family(command, pattern, names):
    regular, italic, bold, both = (pattern.format(n) for n in names)
    return rf"\newfontfamily\{command}{{{regular}}}[Path=../fonts/, ItalicFont={italic}, BoldFont={bold}, BoldItalicFont={both}]"


HEAD = r"""% Generated by run_dot_macron_below_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\setlength{\tabcolsep}{5pt}
""" + "\n".join([_family(r"\setmainfont", "patch"), _family(r"\newfontfamily\New", SUFFIX[LEVEL]), _family(r"\newfontfamily\High", SUFFIX[HIGH])]
                + [_open_family(command, pattern, names) for _, command, pattern, names in OPEN_FONTS]) + r"""
\definecolor{guide}{RGB}{215,60,60}
\begin{document}
\section*{The height of the dot below and the macron below (proposal, 2026-12-27)}
"""


def _comparison(name, path):
    """The top of the dot and of the macron below, per 1000 units (medians of plain letters), as a table row."""
    m = Measured(path)

    def height(chars):
        return round(median(min(m._boxes(c), key=lambda b: b[3])[3] * m.scale for c in chars if ord(c) in m.cmap))
    dot, macron = height("ḍḥṭẓẠḌḤṬ"), height("ḏḵṉṯẕḎḴṮ")
    return f"{name} & {_num(dot)} & {_num(macron)} & {_num(dot - macron)}" + r"\\"


def write_sheet():
    jobs = [(s, h) for s in STYLES for h in (LEVEL, HIGH)]
    with ProcessPoolExecutor(4) as pool:
        moves = dict(pool.map(build_font, jobs))
    fonts = {"now": {s: Style(s) for s in STYLES}}
    for height in (HIGH, LEVEL):
        fonts[height] = {s: Style(s, TTFont(f"fonts/LibertinusSerif-{FILES[s]}-{SUFFIX[height]}.otf")) for s in STYLES}
    versions = (("now", "", fonts["now"]), (f"dot {_num(HIGH)}", r"\High", fonts[HIGH]),
                (rf"\textbf{{{_num(LEVEL)}}}", r"\New", fonts[LEVEL]))
    header = rf" & now & dot at {_num(HIGH)} & \textbf{{dot at {_num(LEVEL)}, recommended}}\\\midrule"
    out = [HEAD]

    def rows(sample, size, styles=STYLES, columns="lll", which=versions, height=None):
        """A table: per style, one line for each version."""
        out.append(rf"\begin{{tabular}}{{{columns}}}\toprule")
        for s in styles:
            for i, (label, family, _) in enumerate(which):
                out.append(rf"{STYLE_LABEL[s] if i == 0 else ''} & {label} & {_line(sample, s, size, family, height)}\\[2pt]")
            out.append(r"\midrule" if s != styles[-1] else r"\bottomrule\end{tabular}")

    def side_by_side(sample, size, height=LEVEL):
        out.append(r"\begin{tabular}{llll}\toprule" + header)
        for s in STYLES:
            out.append(f"{STYLE_LABEL[s]} & " + " & ".join(_line(sample, s, size, family, height) for _, family, _ in versions) + r"\\[14pt]")
        out.append(r"\bottomrule\end{tabular}")

    # 1. the proposal
    out.append(rf"""\textbf{{Recommended:}} the top of both marks at {_num(LEVEL)} (from the baseline) in all four styles, precomposed and combining.
(1) Dot below: the precomposed letters move to {_num(LEVEL)}; the combining dot, now within 3 units of it, exactly.
(2) Macron below: only the precomposed letters of the semibold styles move; regular, italic and the combining macron are there already.
(3) The diaeresis below (Ṳ ṳ) follows the dot.
The alternative for (1) and (3) is {_num(HIGH)}, Brill's height, with the macron still at {_num(LEVEL)}: the dot is then nearer the letter than the macron, as in every comparison font. Marks move along the slant; their size and drawing stay. A separate decision is in section 5.

\subsection*{{1. Dot and macron side by side}}
Precomposed; the red line is at {_num(LEVEL)}.
""")
    side_by_side("ḍḏ ṭṯ ḤḎ", 46)
    out.append("\n\nWhere the top of the mark is now (lowest to highest):\n\n" r"\begin{tabular}{l" + "r" * 6 + r"}\toprule & \multicolumn{2}{c}{dot} & \multicolumn{2}{c}{macron} & \multicolumn{2}{c}{diaeresis}\\"
               r" & precomposed & combining & precomposed & combining & precomposed & combining\\\midrule")
    for s in STYLES:
        st = fonts["now"][s]
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join(
            f"{_spread([top(st.ttfont, c) for c in chars])} & {_num(composed(st, 'o', mark)[0])}"
            for chars, mark in ((DOTS, DOT), (MACRONS, MACRON), (DIAERESES, DIAERESIS))) + r"\\")
    out.append(r"\bottomrule\end{tabular}")

    # 2. all letters
    plain = [c for c in DOTS if len(unicodedata.normalize("NFD", c)) == 2]
    out.append("\n\\newpage\\subsection*{2. All letters with a dot below}\nFirst those without a second accent or a horn, then the others at the recommended height.\n\n")
    rows(" ".join(plain), 19)
    out.append("\n\n" r"\begin{tabular}{lll}\toprule")
    for s in STYLES:
        out.append(rf"{STYLE_LABEL[s]} & \textbf{{{_num(LEVEL)}}} & {_line(' '.join(c for c in DOTS if c not in plain), s, 19, chr(92) + 'New')}\\[2pt]")
    out.append(r"\bottomrule\end{tabular}")

    out.append("\n\\newpage\\subsection*{3. All letters with a macron below}\nThe same in both versions; the letters of regular and italic are not changed. The red line is at " + _num(LEVEL) + ".\n\n"
               r"\begin{tabular}{lll}\toprule")
    for s, family, label in (("regular", "", "not changed"), ("italic", "", "not changed"), (S, "", "now"), (S, r"\New", r"\textbf{proposed}"),
                             (SI, "", "now"), (SI, r"\New", r"\textbf{proposed}")):
        out.append(rf"{STYLE_LABEL[s]} & {label} & {_line(' '.join(MACRONS), s, 28, family, LEVEL)}\\[6pt]")
    out.append(r"\bottomrule\end{tabular}" "\n\nHow far each letter moves (minus: down):\n\n" r"\begin{tabular}{l" + "r" * len(MACRONS) + r"}\toprule & " + " & ".join(MACRONS) + r"\\\midrule")
    for s in (S, SI):
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join(_num(moves[s, LEVEL][c]) for c in MACRONS) + r"\\")
    out.append(r"\bottomrule\end{tabular}")

    # 4. combining marks, tails
    out.append(rf"""
\newpage\subsection*{{4. Precomposed beside combining}}
Precomposed ọ ẹ ṇ, then the combining dot on ɔ ɛ ʌ; precomposed ṉ ḏ, then the combining macron on m a; ṳ, then the combining diaeresis on a. Now the two kinds differ; proposed, they are level.
""")
    sample = "ọẹṇ " + "".join(c + DOT for c in "ɔɛʌ") + "  ṉḏ " + "".join(c + MACRON for c in "ma") + "  ṳa" + DIAERESIS
    side_by_side(sample, 27)
    tails = "ypqþɲɳ"
    out.append("\n\n\\subsection*{The dot beside a tail}\nHere the dot stands beside the descender, so its height changes its distance to the tail. The nearest distance from the dot to the letter "
               "(ỵ precomposed; the others combining, by the dot lookup, whose sideways push was measured with the present height):\n\n"
               r"\begin{tabular}{ll" + "r" * (len(tails) + 1) + r"l}\toprule & & ỵ & " + " & ".join(("y, comb." if c == "y" else _tex(c + DOT)) for c in tails) + r" & \\\midrule")
    for s in STYLES:
        for i, (label, family, styles) in enumerate(versions):
            st = styles[s]
            contours = glyph_contours(st.ttfont, st.cmap[ord("ỵ")])
            (dot,) = _below(contours)
            own = dot_distance([c for k, c in enumerate(contours) if k != dot], contours[dot])
            out.append(f"{STYLE_LABEL[s] if i == 0 else ''} & {label} & {own} & " + " & ".join(str(composed(st, c, DOT)[1]) for c in tails)
                       + f" & {_line('ỵ ' + ' '.join(c + DOT for c in tails[1:]), s, 15, family)}" + r"\\")
        out.append(r"\midrule" if s != SI else r"\bottomrule\end{tabular}")

    # 5. low anchors
    low = {s: low_anchors(fonts["now"][s]) for s in STYLES}
    out.append(rf"""
\newpage\subsection*{{5. A separate decision: letters whose marks below are 10 to 17 low}}
Their overshoot ends up to 8 units outside the style's baseline band ($-12$), so stage 6 or 8 measures their below anchor from their lowest point and lowers it. In semibold italic the band goes to {_num(BAND)}, and no letter has this. Proposed: the same band in the other styles, which puts these anchors at {_num(BASELINE)} like the rest. It moves every below mark on them. The red line is at {_num(LEVEL)}.

\begin{{tabular}}{{llll}}\toprule & letter: its bottom, its anchor & now & \textbf{{proposed}}\\\midrule""")
    for s in STYLES:
        if low[s]:
            sample = "o" + MACRON + " " + _cgj(low[s], MACRON)
            out.append(f"{STYLE_LABEL[s]} & " + r"\parbox{7cm}{\raggedright " + "; ".join(f"{c} {_num(b)}, {_num(y)}" for c, (_, b, y) in low[s].items()) + "} & "
                       + " & ".join(_line(sample, s, 24, family, LEVEL) for family in ("", r"\New")) + r"\\[14pt]")
    out.append(r"\bottomrule\end{tabular}")

    # 6. words
    out.append("\n\\newpage\\subsection*{6. In words}\nVietnamese, Yoruba, Sanskrit, Arabic and Hebrew in transcription, IPA.\n\n")
    rows("một việc đẹp, Ọṣẹ́ ẹṣin, Kṛṣṇa; ḥadīṯ, ḏahab, ṣaḥīḥ, ṭaḇ, kōṯēḇ, ẖ; Ḥāfiẓ, Ḏū, Ṯābit; n̤a, a̱m̱i, ɔ̣ɛ̣", 16)

    # 7. comparison fonts
    out.append("\n\\newpage\\subsection*{7. The comparison fonts}\nThe top of the mark from the baseline, per 1000 units (median of plain letters), and how much nearer the letter the dot is than the macron. Brill is measured, not drawn.\n\n")
    for title, group, styles in (("roman", ROMANS, ("regular", S)), ("italic", ITALICS, ("italic", SI))):
        out.append(rf"\begin{{tabular}}[t]{{lrrr}}\toprule {title} & dot & macron & nearer\\\midrule")
        for bold in (False, True):
            out += [_comparison(name, f"fonts/{file}") for name, file in group if ("bold" in name) == bold]
            for (_, suffix), label in zip((("", "patch"), ("", SUFFIX[HIGH]), ("", SUFFIX[LEVEL])), [v[0] for v in versions]):
                s = styles[bold]
                out.append(_comparison(f"Libertinus {STYLE_LABEL[s].lower()}, {label}", f"fonts/LibertinusSerif-{FILES[s]}-{suffix}.otf"))
            out.append(r"\midrule" if not bold else r"\bottomrule\end{tabular}\hspace{1.2cm}")
    out.append("\n\n" r"\begin{tabular}{lllll}\toprule & Regular & Italic & Bold & Bold italic\\\midrule")
    for name, family in [(label, f) for label, f, _ in versions[1:]] + [(n, "\\" + c) for n, c, *_ in OPEN_FONTS]:
        out.append(f"{name} & " + " & ".join(_line("ḍḏ ṭṯ", s, 26, family) for s in STYLES) + r"\\[7pt]")
    out.append(r"\bottomrule\end{tabular}" "\n\\end{document}\n")
    TEX_PATH.write_text("\n".join(out), encoding="utf-8")
    for (s, h), moved in moves.items():
        print(s, h, {c: d for c, d in moved.items() if d and (unicodedata.combining(c) or c in "ḍỵṃḏḻṳ")})
    for h in (HIGH, LEVEL):
        for s in STYLES:
            st = fonts[h][s]
            wrong = [c for chars, t in ((DOTS + DIAERESES, h), (MACRONS, LEVEL)) for c in chars if abs(top(st.ttfont, c) - t) > 1]
            wrong += [c + m for c in "oanbd" for m, t in ((DOT, h), (MACRON, LEVEL), (DIAERESIS, h)) if abs(composed(st, c, m)[0] - t) > 1]
            print("check", s, h, "off height:", wrong)
    print({s: list(v) for s, v in low.items()})
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex {TEX_PATH.name}")
