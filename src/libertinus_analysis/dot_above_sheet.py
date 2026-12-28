# dot_above_sheet.py
"""
Approved 2026-12-27, with the capitals at 712 and italic ḟ added, and in the patch (font_patching_accents.py, FOOT); the
sheet is a record. Run again, it would compare the patch with itself.

Test sheet (2026-12-27, proposal): the clearance under the dot above, precomposed and combining, in all four styles.

Capitals: the foot of the dot at 712 in every style (recommended) or at 702, regular's present height (the
alternative); dotaccent.cap goes to the same height. Semibold lowercase: level with the dot of i (530). Semibold
italic ȯ: level with ȧ. Bold ḟ ẛ and semibold ṫ: where the composed dot stands on the same letter. Every dot moves
along the slant; its drawing stays.

Test fonts (the patch with these changes, and the stacking anchors of stage 9a set again; the kerning is the patch's):
fonts/*-dotabove.otf, capitals at 712; fonts/*-dotabovelow.otf, capitals at 702. The rest is the same in both.
"""

import unicodedata
from concurrent.futures import ProcessPoolExecutor

from fontTools.ttLib import TTFont

from .accent_shift_sheet import ITALICS, ROMANS, Measured
from .config import TEX_DIR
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

TEX_PATH = TEX_DIR / "dot_above_test_sheet.tex"
CAPITALS = "ȦḂĊḊĖḞĠḢİṀṄȮṖṘṠṨṪẆẊẎŻ"
SMALL = "ȧḃċḋėġḣṁṅȯṗṙṡṩẇẋẏż"
HIGH, LOW = 712, 702
CAP_MARK = "dotaccent.cap"
S, SI = "semibold", "semibold_italic"
TALL = {S: "ḟẛṫ", SI: "ḟẛ"}


def dot(font, char):
    """(the glyph's contours, the index of the dot: the contour whose foot is highest)."""
    contours = list(_contours(font.getGlyphSet(), font.getBestCmap()[ord(char)]))
    return contours, max(range(len(contours)), key=lambda i: _contour_bounds([contours[i]])[1])


def foot(font, char):
    contours, i = dot(font, char)
    return round(_contour_bounds([contours[i]])[1])


def gap(font, char):
    base = unicodedata.normalize("NFD", char)[0].replace("i", "ı")
    glyph = font.getBestCmap()[ord(base)]
    return foot(font, char) - round(_contour_bounds(list(_contours(font.getGlyphSet(), glyph)))[3])


def composed_foot(style, base):
    """The foot of the combining dot on the letter, as the font sets it."""
    name, _, y = style.shape(base + chr(CGJ) + "\u0307")[-1]
    return round(_contour_bounds(list(_contours(style.glyphset, name)))[1] + y)


def _raise(font, char, target, slope):
    contours, i = dot(font, char)
    dy = target - round(_contour_bounds([contours[i]])[1])
    if dy:
        dx = round(dy * slope)
        contours[i] = [(op, tuple((x + dx, y + dy) for x, y in args)) for op, args in contours[i]]
        _write(font, font.getBestCmap()[ord(char)], lambda pen: [_replay(c)(pen) for c in contours])
    return dy


def _raise_mark(font, lookup_index, dy, slope):
    """Lower the mark anchor of dotaccent.cap by dy along the slant, which raises the mark."""
    found = 0
    for sub in find_mark_to_base_subtables(font, lookup_index):
        if CAP_MARK in sub.MarkCoverage.glyphs:
            anchor = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(CAP_MARK)].MarkAnchor
            anchor.XCoordinate -= round(dy * slope)
            anchor.YCoordinate -= dy
            found += 1
    if found != 1:
        raise ValueError(f"{CAP_MARK} found in {found} subtables")


def build_font(job):
    """One test font; (job, {letter: dy})."""
    key, height = job
    style = Style(key)
    font, slope = TTFont(patched(key)), SLOPE[key]
    index = FONTS[f"{key}_patch"]["lookup_index"]
    rise = height - composed_foot(style, "E")
    targets = {c: height for c in CAPITALS}
    if key == S:
        targets |= {c: foot(font, "i") for c in SMALL}
    if key == SI:
        targets["ȯ"] = foot(font, "ȧ")
    for c in TALL.get(key, ""):
        base = unicodedata.normalize("NFD", c)[0]
        on_capital_form = style.shape(base + chr(CGJ) + "\u0307")[-1][0] == CAP_MARK
        # as recommended in both fonts, so that only the capitals differ
        targets[c] = composed_foot(style, base) + (HIGH - composed_foot(style, "E") if on_capital_form else 0)
    moves = {c: _raise(font, c, y, slope) for c, y in targets.items()}
    moves[CAP_MARK] = rise
    _raise_mark(font, index, rise, slope)
    patch_stacking_anchors(font, key, index)
    done, _ = hint_new_glyphs(font, lambda f: fix_bowl_hints(f, key))
    save_renamed(done, f"fonts/LibertinusSerif-{FILES[key]}-dotabove{'low' if height == LOW else ''}.otf")
    return job, moves


def _num(value):
    return f"{value}".replace("-", "$-$")


def _line(text, style, size, family="", height=None):
    """A row of glyphs, with a thin line at `height` (font units)."""
    guide = (rf"\rlap{{\textcolor{{guide}}{{\rule[{height * size / 1000:.2f}pt]{{\wd0}}{{0.2pt}}}}}}" if height else "")
    return rf"\leavevmode\sbox0{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}{guide}\usebox0"


def _family(command, regular, bold):
    def files(name):
        return f"LibertinusSerif-{name}"
    return (rf"{command}{{{files('Regular-' + regular)}.otf}}[Path=../fonts/, BoldFont={files('Semibold-' + bold)}.otf, "
            rf"ItalicFont={files('Italic-' + regular)}.otf, BoldItalicFont={files('SemiboldItalic-' + bold)}.otf]")


HEAD = r"""% Generated by run_dot_above_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\setlength{\tabcolsep}{5pt}
""" + "\n".join((_family(r"\setmainfont", "patch", "patch"), _family(r"\newfontfamily\New", "dotabove", "dotabove"),
                 _family(r"\newfontfamily\Low", "dotabovelow", "dotabovelow"))) + r"""
\definecolor{guide}{RGB}{215,60,60}
\begin{document}
\section*{The clearance under the dot above (proposal, 2026-12-27)}
"""


def _comparison(name, path):
    """Gaps under the dot, per 1000 units, as table cells; "" where a font lacks the letter."""
    m = Measured(path)
    cells = []
    for char in "ĖİȮȧėȯ":
        base = unicodedata.normalize("NFD", char)[0]
        if ord(char) not in m.cmap:
            cells.append("")
            continue
        low = max(b[1] for b in m._boxes(char))
        cells.append(_num(round((low - max(b[3] for b in m._boxes(base))) * m.scale)))
    return f"{name} & " + " & ".join(cells) + r"\\"


def write_sheet():
    jobs = [(s, h) for s in STYLES for h in (HIGH, LOW)]
    with ProcessPoolExecutor(4) as pool:
        moves = dict(pool.map(build_font, jobs))
    now = {s: TTFont(patched(s)) for s in STYLES}
    new = {s: TTFont(f"fonts/LibertinusSerif-{FILES[s]}-dotabove.otf") for s in STYLES}
    low = {s: TTFont(f"fonts/LibertinusSerif-{FILES[s]}-dotabovelow.otf") for s in STYLES}
    spaced, New, Low = " ".join, r"\New", r"\Low"
    versions = (("now", "", now), (str(LOW), Low, low), (rf"\textbf{{{HIGH}}}", New, new))
    tall = {s: moves[s, HIGH] for s in (S, SI)}
    out = [HEAD]

    # 1. capitals
    out.append(rf"""\textbf{{Recommended:}}
(1) capitals: the foot of the dot at {HIGH} in all four styles, precomposed and combining;
(2) semibold lowercase: the dot raised to the height of i's;
(3) semibold italic ȯ: lowered {-moves[SI, HIGH]['ȯ']}, level with ȧ ė;
(4) tall letters: ḟ ẛ raised in both bold styles, ṫ in semibold.
Dots move along the slant; their size and drawing stay. The alternative for (1) is {LOW}, regular's present height.

\subsection*{{1. Capitals}}
The red line is at {HIGH}.

\begin{{tabular}}{{llll}}\toprule & now & {LOW} & \textbf{{{HIGH}, recommended}}\\\midrule""")
    for s in STYLES:
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join(
            _line("ĖȮİṠṄ", s, 58, family, HIGH) for _, family, _ in versions) + r"\\[10pt]")
    out.append(r"\bottomrule\end{tabular}")

    everything = spaced(CAPITALS) + r"\quad ÄȦ ËĖ ÖȮ ÉĖ ŽŻ"
    out.append("\n\\newpage\\subsection*{All capitals, beside other accents}\n" r"\begin{tabular}{lll}\toprule")
    for s in STYLES:
        for label, family, _ in versions:
            out.append(rf"{STYLE_LABEL[s] if family == '' else ''} & {label} & "
                       rf"{_line(everything, s, 21, family)}\\[1pt]")
        out.append(r"\midrule" if s != SI else r"\bottomrule\end{tabular}")

    out.append("\n\\newpage The gap between the top of the letter and the foot of the dot:\n\n"
               r"\begin{tabular}{ll" + "r" * len(CAPITALS) + r"}\toprule & & " + " & ".join(CAPITALS) + r"\\\midrule")
    for s in STYLES:
        for label, family, fonts in versions:
            out.append(f"{STYLE_LABEL[s] if family == '' else ''} & {label} & "
                       + " & ".join(_num(gap(fonts[s], c)) for c in CAPITALS) + r"\\")
        out.append(r"\midrule" if s != SI else r"\bottomrule\end{tabular}")
    out.append("\n\nṪ and Ẇ: the letter's highest points are its serifs, beside the dot, so the visible gap is larger.\n\n"
               "\\subsection*{In words}\n" r"\begin{tabular}{lll}\toprule")
    for s in STYLES:
        for label, family, _ in versions:
            out.append(rf"{STYLE_LABEL[s] if family == '' else ''} & {label} & {_line('ĠENITURI, ĊENTRU, ŻMIEN, İSTANBUL, DİL, ĖJIMAS, ṢAṄKARA; Ġużeppi, İzmir', s, 16, family)}\\[1pt]")
        out.append(r"\midrule" if s != SI else r"\bottomrule\end{tabular}")

    # 2. the combining dot
    out.append(rf"""
\newpage\subsection*{{2. The combining dot on capitals}}
Precomposed Ė Ȯ Ż, then the combining dot (\texttt{{dotaccent.cap}}) on letters without a precomposed form, and on f l ß, where it takes the same capital form and rises with it.

\begin{{tabular}}{{llll}}\toprule & now & {LOW} & \textbf{{{HIGH}, recommended}}\\\midrule""")
    sample = "ĖȮŻ " + "".join(c + "\u0307" for c in "ƐƆVKJ") + " " + "".join(c + "\u0307" for c in "flß")
    for s in STYLES:
        out.append(f"{STYLE_LABEL[s]} & " + " & ".join(_line(sample, s, 34, family, HIGH) for _, family, _ in versions) + r"\\[8pt]")
    out.append(r"\bottomrule\end{tabular}")

    # 3. lowercase
    i_foot = foot(now[S], "i")
    out.append(rf"""
\newpage\subsection*{{3. Lowercase}}
The red line is the foot of i's dot in each style. Only in semibold are the other dots lower than it (now {foot(now[S], 'ȧ')}, i {i_foot}). Regular and italic are not changed; in semibold italic only ȯ is.

\begin{{tabular}}{{lll}}\toprule""")
    rows = [("regular", "", "not changed"), ("italic", "", "not changed"), (S, "", "now"), (S, New, r"\textbf{proposed}"),
            (SI, "", "now"), (SI, New, r"\textbf{proposed}")]
    for s, family, label in rows:
        out.append(rf"{STYLE_LABEL[s]} & {label} & {_line('i j ' + spaced(SMALL), s, 32, family, foot(now[s], 'i'))}\\[4pt]")
    out.append(r"\bottomrule\end{tabular}" "\n\nThe gap between the top of the letter and the foot of the dot (ḃ ḋ ḣ, beside the ascender, left out); last, the combining dot on a and o:\n\n")
    plain = [c for c in SMALL if c not in "ḃḋḣ"]
    out.append(r"\begin{tabular}{ll" + "r" * len(plain) + r"rr}\toprule & & " + " & ".join(plain) + r" & a\char"
               '"0307' r" & o\char" '"0307' r"\\\midrule")
    for s, family, label in rows:
        fonts, style = (new if family else now), Style(s)
        combining = [composed_foot(style, c) - round(_contour_bounds(list(_contours(style.glyphset, style.cmap[ord(c)])))[3]) for c in "ao"]
        out.append(f"{STYLE_LABEL[s]} & {label} & " + " & ".join(_num(gap(fonts[s], c)) for c in plain) + " & "
                   + " & ".join(map(_num, combining)) + r"\\")
    out.append(r"\bottomrule\end{tabular}" "\n\nIn words:\n\n" r"\begin{tabular}{lll}\toprule")
    for s, family, label in rows[2:]:
        out.append(rf"{STYLE_LABEL[s]} & {label} & {_line('ġenituri, ċentru, żmien, ėjimas, didžiąją, viṡi, ṅi, aṁiṣa, ȧȯi, ḃiḋiḣi', s, 22, family)}\\[2pt]")
    out.append(r"\bottomrule\end{tabular}")

    # 4. tall letters
    def rises(s):
        return ", ".join(f"{c} by {tall[s][c]}" for c in TALL[s])
    out.append(rf"""
\newpage\subsection*{{4. Tall letters: ḟ ẛ ṫ}}
Raised to where the combining dot stands on the same letter, with the capital form at {HIGH}: semibold {rises(S)}; semibold italic {rises(SI)}. Last in each row, ḃ and i.

\begin{{tabular}}{{lll}}\toprule & now & \textbf{{proposed}}\\\midrule""")
    for s in STYLES:
        after = _line("ḟ ẛ ṫ ḃ i", s, 58, New) if s in TALL else "not changed"
        out.append(rf"{STYLE_LABEL[s]} & {_line('ḟ ẛ ṫ ḃ i', s, 58)}\hspace{{1cm}} & {after}\\[12pt]")
    out.append(r"\bottomrule\end{tabular}\hfill\begin{tabular}{llrrr}\toprule gap & & ḟ & ẛ & ṫ\\\midrule")
    for s in STYLES:
        for label, fonts in (("now", now), (r"\textbf{proposed}", new)):
            if fonts is now or s in TALL:
                out.append(f"{STYLE_LABEL[s] if fonts is now else ''} & {label} & " + " & ".join(_num(gap(fonts[s], c)) for c in "ḟẛṫ") + r"\\")
    out.append(r"\bottomrule\end{tabular}" + rf"""

Italic ḟ is tight too ({gap(now['italic'], 'ḟ')}) and is not in the proposal.

\subsection*{{Not changed: dots with a second accent}}
In Ṥ Ṧ Ǡ Ȱ ṥ ṧ ǡ ȱ the dot stands over, under or in the other accent, and has no room to follow the single dots. Shown as they are:

""")
    for s in STYLES:
        out.append(_line(spaced("ṤṦǠȰṥṧǡȱ"), s, 28, New) + r"\qquad")

    # 5. comparison fonts
    out.append(r"""
\newpage\subsection*{5. The comparison fonts}
The gap between the top of the letter and the foot of the dot, per 1000 units. Brill is measured, not drawn. Bold dots are 12 to 16\% of the em high, light ones 10 to 12\%.

""")
    for title, group, styles in (("roman", ROMANS, ("regular", S)), ("italic", ITALICS, ("italic", SI))):
        out.append(r"\begin{tabular}[t]{l" + "r" * 6 + rf"}}\toprule {title} & " + " & ".join("ĖİȮȧėȯ") + r"\\\midrule")
        for bold in (False, True):
            out += [_comparison(name, f"fonts/{file}") for name, file in group if ("bold" in name) == bold]
            for label, _, fonts in versions:
                s = styles[bold]
                out.append(f"Libertinus {STYLE_LABEL[s].lower()}, {label} & "
                           + " & ".join(_num(gap(fonts[s], c)) for c in "ĖİȮȧėȯ") + r"\\")
            out.append(r"\midrule" if not bold else r"\bottomrule\end{tabular}\hspace{1.2cm}")
    out.append("\n\\end{document}\n")
    TEX_PATH.write_text("\n".join(out), encoding="utf-8")
    for job, moved in moves.items():
        print(job, {c: d for c, d in moved.items() if d})
    print(f"wrote {TEX_PATH.name}; PDF: cd tex && xelatex {TEX_PATH.name}")
