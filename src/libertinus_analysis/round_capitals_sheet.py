# rround_capitals_sheet.py
"""
Test sheet: anchor X of the round capitals O C G Q, above and below (proposed 2026-12-17; the peak rule approved 2026-12-17):
tex/round_capitals_test_sheet.tex, run by run_round_capitals_sheet.py after run_patch_font.py.

Two proposals, compared:
    peak rule      (recommended) halfway between O's middle and the letter's peak: its highest point for the
                   above anchor, its lowest for the below anchor (de-slanted outline extremes). Q takes O's.
    precomposed    the median of the symmetric accents of the letter's precomposed forms (O: Ô Õ Ö Ō Ŏ Ǒ Ȯ Ȏ,
                   C: Ĉ Ċ Č, G: Ĝ Ğ Ġ Ǧ Ḡ; below O: Ọ); C and Q below take O's, G below its above X.
All positions are measured across the slant (de-slanted about half the cap height) relative to O's middle (a copy
of O set against the letter's left side, edge to edge); Y is the patch's.

Evidence: Libertinus's precomposed letters and their SFD references (whose accent offsets in semibold, and in
italic for C and G, are regular's, copied), the designer's anchors of every class, O's counter; the comparison
fonts (as rounded_letter_rule_sheet.COMPARE; Brill measured in memory, never drawn; Junicode italic left out).
Writes no fonts. PDF: cd tex && xelatex round_capitals_test_sheet.tex
"""

import math
import statistics
from pathlib import Path

from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op, simplify

from .font_context import FONTS
from .fontmetrics_helpers import SLOPE
from .rounded_letter_rule_sheet import COMPARE, SKIP_ITALIC, _pts
from .round_rule_sheet import LABEL, STYLES, _attachment, _cut, _deslanted_mid, _off, _path, _tikz_outline

OUT = Path("tex/round_capitals_test_sheet.tex")
LETTERS = "OCGQ"
PRE_ABOVE = {"O": "ÔÕÖŌŎǑȮȎ", "C": "ĈĊČ", "G": "ĜĞĠǦḠ"}   # symmetric accents only
PRE_BELOW = {"O": "Ọ"}
PROBE = {0: 0x0302, 2: 0x0331}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
SCALE = "x=0.0029cm,y=0.0029cm"
# where a style's precomposed letters disagree with the other three styles, that style takes their median
# (cross-style consistency, as for the mark zones): semibold italic Ọ (+31 against 0 to +4) and Ĉ Ċ Č (spread 57)
OUTLIERS = {("semibold_italic", "O", 2), ("semibold_italic", "C", 0)}


# ---------------------------------------------------------------- measuring

def _frame(f, t):
    ym = f["OS/2"].sCapHeight / 2
    return ym, (1, 0, -t, 1, t * ym, 0)


def _slope(f, st=None):
    return SLOPE[st] if st else math.tan(math.radians(-f["post"].italicAngle))


def _probe(f, base, cls):
    """The mark glyph a capital takes (the .cap form where the font attaches one) and its attachment."""
    cm = f.getBestCmap()
    if PROBE[cls] not in cm:
        return None
    g = cm[PROBE[cls]]
    for name in ((g + ".cap", "circumflex.cap") if cls == 0 else ()) + (g,):
        if name in f.getGlyphOrder():
            att = _attachment(f, base, name)
            if att:
                return name, att
    return None


def _landing(f, t, ch, cls):
    """De-slanted x of the middle of the mark's ink, where the font's GPOS puts it on ch; None if no anchor."""
    pr = _probe(f, f.getBestCmap()[ord(ch)], cls)
    if pr is None:
        return None
    g, (ba, (mx, my)) = pr
    ym, _ = _frame(f, t)
    return _deslanted_mid(_path(f.getGlyphSet(), g, (1, 0, 0, 1, ba.XCoordinate - mx, ba.YCoordinate - my)), t, ym)


def _pre(f, t, ch, pre, cls):
    """De-slanted x of the accent of precomposed pre above (cls 0) or below (2) the base ch, corrected for where
    the base sits in the precomposed glyph (semibold italic builds some with the base moved)."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    if ord(pre) not in cm:
        return None
    ym, D = _frame(f, t)
    raw = _path(gs, cm[ord(ch)]).bounds
    q = _path(gs, cm[ord(pre)])
    a = _cut(q, raw[3] + 5, 9999) if cls == 0 else _cut(q, -9999, raw[1] - 5)
    if not a.contours:
        return None
    base = SkPath()
    _cut(q, raw[1] - 5, raw[3] + 5).draw(TransformPen(base.getPen(), D))
    b2, bb = base.bounds, _path(gs, cm[ord(ch)], D).bounds
    return _deslanted_mid(a, t, ym) - (b2[0] + b2[2] - bb[0] - bb[2]) / 2


def _geom(f, t, ch):
    """De-slanted: O's middle in ch (O set against ch's left side), bbox middle, ink centroid in O's band."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    _, D = _frame(f, t)
    ob = _path(gs, cm[0x4F], D).bounds
    p = _path(gs, cm[ord(ch)], D)
    b = p.bounds
    sp = StatisticsPen()
    simplify(_cut(p, ob[1], ob[3])).draw(sp)
    xo, xm = b[0] + (ob[2] - ob[0]) / 2, (b[0] + b[2]) / 2
    rounded = sp.meanX if ch in "OQ" else (xo + xm) / 2   # the lowercase rounded letter rule, carried over
    return dict(xo=xo, xm=xm, ink=sp.meanX, halfway=(xo + xm) / 2, rounded=rounded, b=b)


def _counter_extremes(f, t):
    """O's counter: de-slanted x of its top and bottom extremes."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    _, D = _frame(f, t)
    cs = sorted(simplify(_path(gs, cm[0x4F], D)).contours,
                key=lambda c: (c.bounds[2] - c.bounds[0]) * (c.bounds[3] - c.bounds[1]))
    P = _pts(cs[0])
    top, bot = max(y for _, y in P), min(y for _, y in P)
    return (statistics.mean(x for x, y in P if y > top - 2), statistics.mean(x for x, y in P if y < bot + 2))


def _peaks(f, t, ch):
    """De-slanted x of the letter's highest and lowest outline points (mean x of the vertical cuts within 2 units
    of the extreme)."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    _, D = _frame(f, t)
    p = _path(gs, cm[ord(ch)], D)
    b = p.bounds
    tops, bots = [], []
    x = b[0] + 2
    while x < b[2] - 2:
        r = SkPath()
        pen = r.getPen()
        pen.moveTo((x, -9999)); pen.lineTo((x + 1, -9999)); pen.lineTo((x + 1, 9999)); pen.lineTo((x, 9999)); pen.closePath()
        cs = [c.bounds for c in op(p, r, PathOp.INTERSECTION).contours]
        if cs:
            tops.append((x, max(c[3] for c in cs)))
            bots.append((x, min(c[1] for c in cs)))
        x += 2
    hi, lo = max(y for _, y in tops), min(y for _, y in bots)
    return (statistics.mean(x for x, y in tops if y >= hi - 2), statistics.mean(x for x, y in bots if y <= lo + 2))


def _med(v):
    v = [x for x in v if x is not None]
    return statistics.median(v) if v else None


def _evidence(f, t):
    """Everything relative to O's middle in each letter, per 1000 em: landings, precomposed, models."""
    sc = 1000 / f["head"].unitsPerEm
    G = {ch: _geom(f, t, ch) for ch in LETTERS if ord(ch) in f.getBestCmap()}
    rel = lambda ch, x: None if x is None else (x - G[ch]["xo"]) * sc
    E = {"G": G, "sc": sc}
    for ch in G:
        for cls in (0, 2):
            E[("land", ch, cls)] = rel(ch, _landing(f, t, ch, cls))
        E[("model", ch)] = {k: rel(ch, G[ch][k]) for k in ("xm", "ink", "halfway", "rounded")}
    for ch, s in PRE_ABOVE.items():
        E[("pre", ch, 0)] = [(c, rel(ch, _pre(f, t, ch, c, 0))) for c in s if _pre(f, t, ch, c, 0) is not None]
    E[("pre", "O", 2)] = [(c, rel("O", _pre(f, t, "O", c, 2))) for c in PRE_BELOW["O"] if _pre(f, t, "O", c, 2) is not None]
    E["Ộ"] = (rel("O", _pre(f, t, "O", "Ộ", 0)), rel("O", _pre(f, t, "O", "Ộ", 2)))
    E["Ģ"] = rel("G", _pre(f, t, "G", "Ģ", 2))
    for ch in G:
        pk = _peaks(f, t, ch)
        E[("peak", ch)] = (rel(ch, pk[0]), rel(ch, pk[1]))
    ce = _counter_extremes(f, t)
    E["counter"] = (rel("O", ce[0]), rel("O", ce[1]))
    return E


def _peak_rule(E):
    """{(ch, cls): target relative to O's middle in ch, per 1000 em}: halfway to the letter's peak; Q takes O's."""
    T = {}
    for ch in "OCG":
        T[(ch, 0)], T[(ch, 2)] = E[("peak", ch)][0] / 2, E[("peak", ch)][1] / 2
    T[("Q", 0)], T[("Q", 2)] = T[("O", 0)], T[("O", 2)]
    return T


def _proposal(E):
    """{(ch, cls): target relative to O's middle in ch, per 1000 em}: the precomposed letters."""
    m = lambda key: _med(v for _, v in E.get(key, []))
    T = {("O", 0): m(("pre", "O", 0)), ("C", 0): m(("pre", "C", 0)), ("G", 0): m(("pre", "G", 0)),
         ("O", 2): m(("pre", "O", 2))}
    T[("Q", 0)] = T[("O", 0)]
    T[("C", 2)] = T[("Q", 2)] = T[("O", 2)]
    T[("G", 2)] = T[("G", 0)]
    return T


# ---------------------------------------------------------------- comparison

def _comparison():
    rows = []
    for name, pat, rom, ita in COMPARE:
        for sty, label in ((rom, "roman"), (ita, "italic")):
            if label == "italic" and name in SKIP_ITALIC:
                continue
            f = TTFont(pat % sty)
            rows.append((name, label, _evidence(f, _slope(f))))
    return rows


def _fit(rows, label, letters, model):
    """Median |landing - model| per 1000 em over the cases (letter, side) of the fonts of this label."""
    d = []
    for _, lab, E in rows:
        if lab != label:
            continue
        T = _proposal(E) if model == "proposal" else _peak_rule(E)
        for ch in letters:
            for cls in (0, 2):
                L = E.get(("land", ch, cls))
                if L is None or ("model", ch) not in E:
                    continue
                if model in ("proposal", "peak"):
                    x = T.get((ch, cls))
                elif model == "xo":
                    x = 0
                else:
                    x = E[("model", ch)][model]
                if x is not None:
                    d.append(abs(L - x))
    if not d:
        return "–"
    return f"{statistics.median(d):.0f} ({sum(v <= 10 for v in d)}/{len(d)})"


# ---------------------------------------------------------------- drawing

def _composite(f, st, ch, targets, label, pre=None):
    """ch with a circumflex (.cap) above and a macron below, each mark's de-slanted ink middle at targets[cls]
    (font units, de-slanted); Y as the patch has it. pre: the precomposed letter instead."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    t = SLOPE[st]
    ym, _ = _frame(f, t)
    L = [rf"\begin{{tikzpicture}}[{SCALE}]"]
    if pre:
        L.append(rf"\fill[black] {_tikz_outline(gs, cm[ord(pre)], [])};")
    else:
        g = cm[ord(ch)]
        L.append(rf"\fill[black] {_tikz_outline(gs, g, [])};")
        for cls, x in targets.items():
            pr = _probe(f, g, cls)
            if x is None or pr is None:
                continue
            mg, (ba, (mx, my)) = pr
            m = (1, 0, 0, 1, ba.XCoordinate - mx, ba.YCoordinate - my)
            now = _deslanted_mid(_path(gs, mg, m), t, ym)
            L.append(rf"\fill[black] {_tikz_outline(gs, mg, [(1, 0, 0, 1, m[4] + x - now, m[5])])};")
    L.append(r"\path (-40,-420) (820,1130);")
    L.append(r"\end{tikzpicture}")
    return (r"\begin{minipage}[t]{0.098\textwidth}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.98\linewidth}}{{\centering\scriptsize {label}}}\end{{minipage}}")


def _peak_figure(f, st, ch, E, T):
    """ch in gray: O's middle (dashed), the letter's top and bottom peaks (red dots), the peak rule above and
    below (blue), each carried at the slant."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    t = SLOPE[st]
    ym, _ = _frame(f, t)
    sc = E["sc"]
    xo = E["G"][ch]["xo"]
    P = lambda x, y: x + t * (y - ym)
    ab = lambda r: xo + r / sc
    b = _path(gs, cm[ord(ch)]).bounds
    pt, pb = E[("peak", ch)]
    L = [r"\begin{tikzpicture}[x=0.0052cm,y=0.0052cm]", rf"\fill[black!22] {_tikz_outline(gs, cm[ord(ch)], [])};",
         rf"\draw[dim,densely dashed] ({P(xo, -150):.1f},-150) -- ({P(xo, b[3] + 150):.1f},{b[3] + 150:.0f});",
         rf"\fill[red!70!black] ({P(ab(pt), b[3]):.1f},{b[3]:.0f}) circle (13);",
         rf"\fill[red!70!black] ({P(ab(pb), b[1]):.1f},{b[1]:.0f}) circle (13);"]
    for cls, y0, y1, yl in ((0, b[3] - 40, b[3] + 150, b[3] + 150), (2, b[1] - 150, b[1] + 40, b[1] - 150)):
        x = ab(T[(ch, cls)])
        L.append(rf"\draw[rec,line width=1pt] ({P(x, y0):.1f},{y0:.0f}) -- ({P(x, y1):.1f},{y1:.0f});")
        L.append(rf"\node[font=\scriptsize,anchor={'south' if cls == 0 else 'north'},inner sep=1pt] at "
                 rf"({P(x, yl):.1f},{yl:.0f}) {{{_off(T[(ch, cls)], 0)}}};")
    L.append(r"\path (-60,-260) (900,950);")
    L.append(r"\end{tikzpicture}")
    cap = rf"{LABEL[st]} {ch}: peaks {_off(pt, 0)} / {_off(pb, 0)}"
    return (r"\begin{minipage}[t]{0.155\textwidth}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.97\linewidth}}{{\centering\scriptsize {cap}}}\end{{minipage}}")


SFD = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}
SFD_GLYPHS = [("Ô", "Ocircumflex", "O"), ("Õ", "Otilde", "O"), ("Ö", "Odieresis", "O"), ("Ō", "Omacron", "O"),
              ("Ŏ", "Obreve", "O"), ("Ĉ", "Ccircumflex", "C"), ("Ċ", "Cdotaccent", "C"), ("Č", "Ccaron", "C"),
              ("Ĝ", "Gcircumflex", "G"), ("Ğ", "Gbreve", "G"), ("Ġ", "Gdotaccent", "G"), ("Ǧ", "Gcaron", "G")]


def _sfd_offsets(st):
    """{glyph name: x offset of the accent reference} in fonts/LibertinusSerif-{style}.sfd (read only); the
    accent is the reference that is not the base letter (whose Unicode is the base's)."""
    want = {g: b for _, g, b in SFD_GLYPHS}
    out, cur = {}, None
    for line in Path(f"fonts/LibertinusSerif-{SFD[st]}.sfd").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("StartChar: "):
            cur = line[11:].strip()
        elif line.startswith("Refer:") and cur in want:
            parts = line.split()
            if int(parts[2]) != ord(want[cur]):
                out[cur] = int(float(parts[8]))
    return out


def _designer_anchors(f, st):
    """{letter: {class: de-slanted x relative to O's middle}} of every base anchor in the style's original
    mark-to-base lookup."""
    cm, gs = f.getBestCmap(), f.getGlyphSet()
    t = SLOPE[st]
    ym, D = _frame(f, t)
    oh = (_path(gs, cm[0x4F], D).bounds[2] - _path(gs, cm[0x4F], D).bounds[0]) / 2
    lk = f["GPOS"].table.LookupList.Lookup[FONTS[st]["lookup_index"]]
    out = {}
    for ch in LETTERS:
        xo = _path(gs, cm[ord(ch)], D).bounds[0] + oh
        for sub in lk.SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            g = cm[ord(ch)]
            if g not in sub.BaseCoverage.glyphs:
                continue
            for c, a in enumerate(sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(g)].BaseAnchor):
                if a is not None:
                    out.setdefault(ch, {})[c] = (a.XCoordinate, a.YCoordinate, a.XCoordinate - t * (a.YCoordinate - ym) - xo)
    return out


# ---------------------------------------------------------------- the sheet

def _c(v):
    return "–" if v is None else _off(v, 0)


def _prelist(E, ch, cls):
    v = E.get(("pre", ch, cls), [])
    return " ".join(rf"{c}\,{_c(x)}" for c, x in v) if v else "–"


def write_round_capitals_sheet():
    comp = _comparison()
    lib = {st: TTFont(str(FONTS[st + "_patch"]["path"])) for st in STYLES}
    orig = {st: TTFont(str(FONTS[st]["path"])) for st in STYLES}
    EL = {st: _evidence(lib[st], SLOPE[st]) for st in STYLES}
    PK = {st: _peak_rule(EL[st]) for st in STYLES}
    TL = {st: _proposal(EL[st]) for st in STYLES}
    for st, ch, cls in OUTLIERS:
        TL[st][(ch, cls)] = statistics.median(TL[o][(ch, cls)] for o in STYLES if o != st)
        if (ch, cls) == ("O", 2):
            TL[st][("C", 2)] = TL[st][("Q", 2)] = TL[st][("O", 2)]
    offs = {st: _sfd_offsets(st) for st in STYLES}
    DA = {st: _designer_anchors(orig[st], st) for st in STYLES}

    pm = lambda st, ch: _med(v for _, v in EL[st][("pre", ch, 0)])
    fitrow = lambda st: ", ".join(f"{ch} {_c(PK[st][(ch, 0)])} vs {_c(pm(st, ch))}" for ch in "OCG")
    copied_sb = sum(offs["semibold"].get(g) == offs["regular"].get(g) for _, g, _ in SFD_GLYPHS)
    copied_it = [c for c, g, b in SFD_GLYPHS if b in "CG" and offs["italic"].get(g) == offs["regular"].get(g)]

    L = [r"""% Generated by run_round_capitals_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}\usepackage{tikz}\usepackage{enumitem}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}
\newcommand{\hd}[1]{\textbf{\color{rec}#1}}
\begin{document}
\section*{Anchor X for the round capitals O C G Q (the peak rule approved and in the patch, 2026-12-17)}"""]
    L.append(rf"""\fbox{{\parbox{{0.97\textwidth}}{{All positions are measured across the slant, per 1000 em, from \textbf{{O's middle}}: the middle of a copy of O set against the letter's left side, edge to edge (for O, its bbox middle). Y stays as the patch has it. The lowercase rounded letter rule does not carry over: it puts C's marks at its halfway point, 10--28 left of where Libertinus and every comparison roman put them.
\begin{{enumerate}}[nosep,leftmargin=*]
\item \textbf{{Approved 2026-12-17: the peak rule.}} O, C and G: halfway between O's middle and the letter's \emph{{peak}}, its highest point for the above anchor and its lowest for the below anchor (the outline's extremes, across the slant). Q takes O's (its bowl is O's; its lowest point is the tail).
\item \textbf{{Not chosen: the precomposed letters.}} Above, the median of the symmetric accents of Ô Õ Ö Ō Ŏ Ǒ Ȯ Ȏ, Ĉ Ċ Č, Ĝ Ğ Ġ Ǧ Ḡ; below, O from Ọ, C and Q from O, G on its above line; Q above from O; semibold italic's outliers from the other styles.
\end{{enumerate}}}}}}

\hd{{The peak rule reproduces the designer's own placements.}} The precomposed letters are the designer's evidence, but not all of it is independent. In the SFDs each precomposed capital is the base letter plus an accent reference at a hand-set offset. Semibold has regular's offsets ({copied_sb} of {len(SFD_GLYPHS)} the same, table) with its own accents, which sit at other positions in their glyphs, so the same offset lands the accent elsewhere. Italic has them for {" ".join(copied_it)}. So the designer placed the accents of O, C and G in regular, and of O in italic; elsewhere the positions are copies. On those placements the peak rule fits: regular {fitrow("regular")}; italic O {_c(PK["italic"][("O", 0)])} vs {_c(pm("italic", "O"))}. In regular the accents step right from O to C to G (offsets 479, 489, 496 for the circumflex), and so do the peaks.

\hd{{The humanist slant.}} The peak carries the humanist effect. O's thin stroke is at its upper left, so its highest point is left of its middle ({_c(EL["regular"][("peak", "O")][0])} in regular, {_c(EL["italic"][("peak", "O")][0])} in italic; its lowest point is near the middle, {_c(EL["regular"][("peak", "O")][1])} and {_c(EL["italic"][("peak", "O")][1])}, as is Ọ's dot). C's and G's tops rise toward their terminals on the right ({_c(EL["regular"][("peak", "C")][0])}, {_c(EL["regular"][("peak", "G")][0])}). Halfway to the peak places the mark between the bowl's centre and the point where it comes closest to the ink. The rule needs no o, reads one point of the outline, and gives every style its own value.

\hd{{Where the two proposals differ.}} They differ where the precomposed letters are copies: semibold O and C (the copied offsets put O's accents 14 left and C's 5 left), and semibold italic G (+24, against the peak rule's {_c(PK["semibold_italic"][("G", 0)])}). In italic O the designer's own accents (−15) lean further than the peak rule ({_c(PK["italic"][("O", 0)])}).

\hd{{The designer's anchors.}} They are not a consistent set (table): semibold has almost none, semibold italic's are regular's coordinates, copied, and regular's composed anchors disagree with regular's own precomposed letters (O by 12, C by 16; G agrees). In italic, O and Q differ by 17 above, though Q's bowl is O's, and C and G below sit far right (+27, +44). The precomposed letters and the peak rule agree; the anchors agree with neither.

\hd{{Counter peaks.}} O's counter is more slanted than its outline: its top is −20 (regular) and −23 (italic) from O's middle, its bottom +18 and +22, against the outline's −6 and −14, −2 and +4. On the designer's own placements (regular Ô Ĉ Ĝ, italic Ô; Ọ below), halfway to the counter peak (the inner arc's extreme, C and G likewise) is off by 6, 4, 4 and 3 above (total 17, the peak rule 12) and +9, +11 below Ọ's dot (+3.5, +0.4; the peak rule −1, +2); the counter peak itself by 16, 4, 4, 8. Only italic O is closer (−12 vs −15, the peak rule −7). The counter's slant adds nothing the outline's peak does not already give.

\hd{{The comparison fonts}} were not designed with this humanist effect, so they are a weak test. The peak rule fits their O, and their C and G only in some fonts (table). They put G's marks right of O's middle as well (+8 to +36). Langscitinus and TeX Gyre Heros are left out.
""")

    L.append(r"\subsection*{The peak rule: peaks (red), O's middle (dashed) and the rule (blue), across the slant}")
    L.append("\n".join(_peak_figure(lib[st], st, ch, EL[st], PK[st]) for st in ("regular", "italic") for ch in "OCG") + r"\par")

    # composites
    L.append(r"\clearpage\subsection*{The two proposals against the precomposed letters (circumflex above, macron below)}")
    for st in STYLES:
        f, E = lib[st], EL[st]
        sc = E["sc"]
        ab = lambda ch, r: E["G"][ch]["xo"] + r / sc
        tg = lambda T, ch: {c: ab(ch, T[(ch, c)]) for c in (0, 2)}
        lab = lambda T, ch, name: rf"{ch} {name}\\ {_c(T[(ch, 0)])} / {_c(T[(ch, 2)])}"
        cells = []
        for ch, pre in (("O", "Ộ"), ("C", "Ĉ"), ("G", "Ĝ")):
            cells += [_composite(f, st, ch, tg(PK[st], ch), lab(PK[st], ch, r"\textbf{peak}")),
                      _composite(f, st, ch, tg(TL[st], ch), lab(TL[st], ch, "precomp.")),
                      _composite(f, st, ch, {}, f"precomposed {pre}", pre=pre)]
        cells.append(_composite(f, st, "Q", tg(PK[st], "Q"), lab(PK[st], "Q", r"\textbf{peak}")))
        L.append(rf"\textbf{{{LABEL[st]}}}\par" + "\n".join(cells) + r"\par\medskip")

    # SFD offsets
    L.append(r"\clearpage\subsection*{The precomposed capitals in the SFDs: x offset of the accent reference}")
    L.append(r"Each precomposed capital is the base letter (at 0) plus an accent reference moved by this offset. Bold: the same offset as regular's (copied; with that style's own accent glyph, the accent lands elsewhere). Semibold italic builds them in another way (the base moved, the accent drawn in place).\par")
    L.append(r"{\small\begin{tabular}{l" + "r" * len(SFD_GLYPHS) + r"}\toprule style & " + " & ".join(c for c, _, _ in SFD_GLYPHS) + r"\\\midrule")
    for st in STYLES:
        cells = []
        for _, g, _ in SFD_GLYPHS:
            v = offs[st].get(g)
            cells.append("–" if v is None else (rf"\textbf{{{v}}}" if st != "regular" and v == offs["regular"].get(g) else str(v)))
        L.append(LABEL[st] + " & " + " & ".join(cells) + r"\\")
    L.append(r"\bottomrule\end{tabular}}\par")
    L.append(r"Where the accents land, from O's middle: the peak rule against the precomposed letters (median; per letter in the Libertinus table below).\par")
    L.append(r"{\small\begin{tabular}{lrrrrrr}\toprule style & O peak rule & Ô… & C peak rule & Ĉ… & G peak rule & Ĝ… \\\midrule")
    for st in STYLES:
        L.append(LABEL[st] + " & " + " & ".join(f"{_c(PK[st][(ch, 0)])} & {_c(pm(st, ch))}" for ch in "OCG") + r"\\")
    L.append(r"\bottomrule\end{tabular}}\par")

    # designer anchors
    L.append(r"\subsection*{The designer's anchors on O C G Q (original fonts), every class}")
    L.append(r"Anchor (x, y) and, after the slash, its x across the slant from O's middle. Classes: 0 above, 1 above right (semibold: the dot-like marks), 2 below, 3 above right angle (semibold: ogonek), 4 hooks (semibold: cedilla), 5 cedilla, 6 overlays.\par")
    L.append(r"{\footnotesize\begin{longtable}{ll*{7}{l}}\toprule style & letter & 0 & 1 & 2 & 3 & 4 & 5 & 6\\\midrule")
    for st in STYLES:
        for ch in LETTERS:
            a = DA[st].get(ch, {})
            cell = lambda c: "–" if c not in a else rf"({a[c][0]}, {a[c][1]}) / {_c(a[c][2])}"
            L.append(rf"{LABEL[st] if ch == 'O' else ''} & {ch} & " + " & ".join(cell(c) for c in range(7)) + r"\\")
        L.append(r"\midrule" if st != STYLES[-1] else "")
    L.append(r"\bottomrule\end{longtable}}")

    # Libertinus evidence
    L.append(r"\clearpage\subsection*{Libertinus: precomposed letters, peaks and O's counter}")
    L.append(r"From O's middle, per 1000 em. Peaks: the letter's highest / lowest point. Counter: O's counter top / bottom extreme. Ģ is shown, not used (its accent is a comma).\par")
    L.append(r"{\footnotesize\begin{longtable}{l>{\raggedright}p{7cm}llll}\toprule")
    L.append(r"style & Ô… & Ọ & Ộ ↑/↓ & O peaks & counter\\\midrule")
    for st in STYLES:
        E = EL[st]
        L.append(rf"{LABEL[st]} & {_prelist(E, 'O', 0)} & {_prelist(E, 'O', 2)} & {_c(E['Ộ'][0])} / {_c(E['Ộ'][1])} & "
                 rf"{_c(E[('peak', 'O')][0])} / {_c(E[('peak', 'O')][1])} & {_c(E['counter'][0])} / {_c(E['counter'][1])}\\")
    L.append(r"\bottomrule\end{longtable}}")
    L.append(r"{\footnotesize\begin{longtable}{l>{\raggedright}p{3cm}l>{\raggedright}p{5cm}lll}\toprule")
    L.append(r"style & Ĉ… & C peaks & Ĝ… & Ģ & G peaks & C½ / G½ (rounded letter rule)\\\midrule")
    for st in STYLES:
        E = EL[st]
        L.append(rf"{LABEL[st]} & {_prelist(E, 'C', 0)} & {_c(E[('peak', 'C')][0])} / {_c(E[('peak', 'C')][1])} & "
                 rf"{_prelist(E, 'G', 0)} & {_c(E['Ģ'])} & {_c(E[('peak', 'G')][0])} / {_c(E[('peak', 'G')][1])} & "
                 rf"{_c(E[('model', 'C')]['halfway'])} / {_c(E[('model', 'G')]['halfway'])}\\")
    L.append(r"\bottomrule\end{longtable}}")

    # comparison
    L.append(r"\clearpage\subsection*{The comparison fonts}")
    L.append(r"Where each font's marks land (circumflex above, macron below) and its precomposed accents, from O's middle, per 1000 em; and the peak rule. Their own mark-to-base anchors, with the plain combining marks; Junicode italic left out; Brill measured in memory, never drawn.\par")
    L.append(r"{\footnotesize\begin{longtable}{ll*{14}{r}}\toprule")
    L.append(r"font & & O↑ & Ô… & O peak↑ & O↓ & Ọ & O peak↓ & C↑ & Ĉ… & C peak↑ & C↓ & G↑ & Ĝ… & G peak↑ & G↓\\\midrule")
    for n, lab, E in comp:
        P = _peak_rule(E)
        pr = lambda ch, cls: _c(_med(v for _, v in E.get(("pre", ch, cls), [])))
        L.append(rf"{n} & {lab} & {_c(E[('land', 'O', 0)])} & {pr('O', 0)} & {_c(P[('O', 0)])} & {_c(E[('land', 'O', 2)])} & "
                 rf"{pr('O', 2)} & {_c(P[('O', 2)])} & {_c(E[('land', 'C', 0)])} & {pr('C', 0)} & {_c(P[('C', 0)])} & "
                 rf"{_c(E[('land', 'C', 2)])} & {_c(E[('land', 'G', 0)])} & {pr('G', 0)} & {_c(P[('G', 0)])} & {_c(E[('land', 'G', 2)])}\\")
    L.append(r"\bottomrule\end{longtable}}")
    L.append(r"Median distance from where the comparison fonts' marks land, per 1000 em (cases within 10 / all), above and below.\par")
    models = [("peak", r"\textbf{peak rule}"), ("proposal", "own precomposed letters"), ("xo", "O's middle"),
              ("rounded", "rounded letter rule"), ("xm", "bbox middle")]
    groups = [("O Q", "OQ"), ("C", "C"), ("G", "G")]
    L.append(r"{\small\begin{tabular}{l" + "rr" * len(groups) + r"}\toprule")
    L.append(" & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{g}}}" for g, _ in groups) + r"\\")
    L.append(" & " + " & ".join("roman & italic" for _ in groups) + r"\\\midrule")
    for k, name in models:
        L.append(name + " & " + " & ".join(f"{_fit(comp, 'roman', s_, k)} & {_fit(comp, 'italic', s_, k)}" for _, s_ in groups) + r"\\")
    L.append(r"\bottomrule\end{tabular}}\par")

    # anchors
    L.append(r"\clearpage\subsection*{The anchors: the peak rule as measured here, and the patch}")
    L.append(r"Base anchor x in font units (y unchanged): the peak rule as this sheet measures it (the peak on the outline), the precomposed alternative (not chosen), and the patch, which takes the peak at the on-curve points (stage 7c; differences up to 4).\par")
    L.append(r"{\small\begin{longtable}{lllrrrrr}\toprule style & letter & side & y & \textbf{peak rule} & precomposed & patch & peak − patch\\\midrule")
    for st in STYLES:
        f, E = lib[st], EL[st]
        sc = E["sc"]
        for ch in LETTERS:
            for cls in (0, 2):
                pr = _probe(f, f.getBestCmap()[ord(ch)], cls)
                land = _landing(f, SLOPE[st], ch, cls)
                if pr is None or land is None:
                    continue
                ba = pr[1][0]
                conv = lambda T: round(ba.XCoordinate + E["G"][ch]["xo"] + T[(ch, cls)] / sc - land)
                xp, xt = conv(PK[st]), conv(TL[st])
                L.append(rf"{LABEL[st] if (ch, cls) == ('O', 0) else ''} & {{{SHAPE[st]} {ch}}} & {'above' if cls == 0 else 'below'} & "
                         rf"{ba.YCoordinate} & \textbf{{{xp}}} & {xt} & {ba.XCoordinate} & {_off(xp, ba.XCoordinate)}\\")
        L.append(r"\midrule" if st != STYLES[-1] else "")
    L.append(r"\bottomrule\end{longtable}}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n")
    print(f"wrote {OUT}")
