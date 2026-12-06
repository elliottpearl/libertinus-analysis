# halfway_rule_sheet.py
"""
Test sheet for the halfway rule (proposed 2026-12-06): for a letter whose bowl is o's, the above/below anchor X
is halfway between o's middle (a copy of o set against the letter's bowl side, edge to edge, as in the round
rule) and the letter's own bbox middle; that is, the round rule with m = (W_o - W) / 4 toward the bowl, W and
W_o the widths of the letter and of o taken across the slant. The scope is measured, not listed: the letter's
ink on its bowl side must reproduce o's half (mismatch <= SCOPE).

The sheet fits the rule and its rivals against the comparison fonts (measured in memory; Brill is never drawn),
draws it on Noto Serif and on the patched Libertinus (read only; no fonts are written) and lists the anchor X it
gives in the four styles. Run by run_halfway_rule_sheet.py after run_patch_font.py;
PDF: cd tex && xelatex halfway_rule_test_sheet.tex
"""

import math
import statistics
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op, simplify

from .font_context import FONTS
from .round_rule_sheet import (LABEL, LEAN, PROBE, STYLES, _accent, _anchor_x, _area, _attachment, _bowl_side,
                               _ca_target, _composite, _counter_axis, _cut, _geo, _landing, _now, _off, _owners,
                               _path, _round_target, _tikz_outline)

OUT = Path("tex/halfway_rule_test_sheet.tex")
# comparison fonts: (name, path pattern, roman, italic). Brill is measured in memory only, never drawn.
COMPARE = [("Gentium Plus", "fonts/GentiumPlus-%s.ttf", "Regular", "Italic"),
           ("TeX Gyre Pagella", "fonts/texgyrepagella-%s.otf", "regular", "italic"),
           ("STIX Two Text", "fonts/STIXTwoText-%s.ttf", "Regular", "Italic"),
           ("Noto Serif", "fonts/NotoSerif-%s.ttf", "Regular", "Italic"),
           ("Junicode", "fonts/JunicodeTwoBeta-%s.otf", "Regular", "Italic"),
           ("Brill", "fonts/Brill-%s.ttf", "Roman", "Italic")]
# the sides where the marks sit by the bowl: o c e both; b d below (above is the ascender); p q above
# (below is the descender)
CASES = [("o", 0), ("o", 2), ("c", 0), ("c", 2), ("e", 0), ("e", 2), ("b", 2), ("d", 2), ("p", 0), ("q", 0)]
OPEN, CLOSED = "ce", "bdpq"
SCOPE = 0.20          # largest bowl mismatch (o's half vs the letter's ink there, share of o's half) in scope
MODELS = ["halfway", "round rule", "o's middle", "bbox middle", "ink centroid", "hull centroid", "counter axis"]
FSCALE = "x=0.0044cm,y=0.0044cm"
PRE = {("o", 0): "ô", ("c", 0): "ĉ", ("e", 0): "ê", ("e", 2): "ẹ", ("b", 2): "ḅ", ("d", 2): "ḍ", ("p", 0): "ṗ"}
# Libertinus letters drawn from o or possibly so, with the sides by the bowl
LIB_LETTERS = [("o", (0, 2)), ("c", (0, 2)), ("e", (0, 2)), ("ɔ", (0, 2)), ("ə", (0, 2)), ("ǝ", (0, 2)),
               ("ɘ", (0, 2)), ("ɑ", (0, 2)), ("ꭤ", (0, 2)), ("ɒ", (0, 2)), ("b", (2,)), ("d", (2,)), ("p", (0,)),
               ("q", (0,))]


class _Sampler(BasePen):
    def __init__(self):
        super().__init__(None)
        self.pts = []

    def _moveTo(self, p):
        self.pts.append(p)
        self.cur = p

    def _lineTo(self, p):
        self.pts.append(p)
        self.cur = p

    def _curveToOne(self, a, b, c):
        p = self.cur
        for i in range(1, 33):
            t = i / 32
            u = 1 - t
            self.pts.append((u ** 3 * p[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * c[0],
                             u ** 3 * p[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * c[1]))
        self.cur = c

    def _qCurveToOne(self, a, c):
        p = self.cur
        for i in range(1, 33):
            t = i / 32
            u = 1 - t
            self.pts.append((u * u * p[0] + 2 * u * t * a[0] + t * t * c[0], u * u * p[1] + 2 * u * t * a[1] + t * t * c[1]))
        self.cur = c

    def _closePath(self):
        pass


def _hull_cx(pts):
    pts = sorted(set(pts))

    def half(P):
        h = []
        for q in P:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    P = half(pts)[:-1] + half(pts[::-1])[:-1]
    A = C = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        cr = x0 * y1 - x1 * y0
        A += cr
        C += (x0 + x1) * cr
    return C / (3 * A)


def _frame(f, angle=None):
    """tan of the slant, pivot y (half the x-height), de-slanting matrix, x-height; angle overrides the declared one."""
    ang = -f["post"].italicAngle if angle is None else angle
    t = math.tan(math.radians(ang)) if ang else 0.0
    xh = f["OS/2"].sxHeight
    return t, xh / 2, (1, 0, -t, 1, t * xh / 2, 0), xh


def _rect(x0, x1, y0, y1):
    r = SkPath()
    pen = r.getPen()
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return r


def _models(f, ch, angle=None):
    """For ch in font f, all de-slanted: (side, {model: x}, mismatch, widths (W, W_o))."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    t, ym, D, xh = _frame(f, angle)
    o = _path(gs, cm[0x6F], D)
    ob = o.bounds
    oh = (ob[2] - ob[0]) / 2
    p = _path(gs, cm[ord(ch)], D)
    b = p.bounds
    side = "left" if ch == "o" else _bowl_side(gs, cm[ord(ch)], o, D)
    xo = (b[0] + b[2]) / 2 if ch == "o" else b[0] + oh if side == "left" else b[2] - oh
    xm = (b[0] + b[2]) / 2
    m = 10 if ch in OPEN else 0
    band = simplify(_cut(p, ob[1], ob[3]))           # the x-height band as o occupies it
    sp = StatisticsPen()
    band.draw(sp)
    smp = _Sampler()
    band.draw(smp)
    # mismatch: o's half on the bowl side vs the letter's ink there, area of the difference / area of o's half
    dx = b[0] - ob[0] if side != "right" else b[2] - ob[2]
    mv = SkPath()
    o.draw(TransformPen(mv.getPen(), (1, 0, 0, 1, dx, 0)))
    half = _rect(b[0] - 50, xo, ob[1] - 5, ob[3] + 5) if side != "right" else _rect(xo, b[2] + 50, ob[1] - 5, ob[3] + 5)
    oh_area = _area(op(mv, half, PathOp.INTERSECTION))
    mis = _area(op(op(band, half, PathOp.INTERSECTION), op(mv, half, PathOp.INTERSECTION), PathOp.XOR)) / oh_area
    return side, {"halfway": (xo + xm) / 2, "round rule": xo - m if side == "left" else xo + m,
                  "o's middle": xo, "bbox middle": xm, "ink centroid": sp.meanX, "hull centroid": _hull_cx(smp.pts),
                  "counter axis": _counter_axis(p, xh)}, mis, (b[2] - b[0], ob[2] - ob[0])


def _fit_rows(f, angle=None):
    """[(ch, cls, mismatch, {model: landing - model, + toward the bowl side, per 1000 em})]"""
    cm = f.getBestCmap()
    sc = 1000 / f["head"].unitsPerEm
    t, ym, _, _ = _frame(f, angle)
    rows = []
    for ch, cls in CASES:
        side, M, mis, _ = _models(f, ch, angle)
        L = _landing(f, cm[ord(ch)], cm[PROBE[cls]], t, ym)
        if L is None:
            continue
        s = 1 if side == "right" else -1
        rows.append((ch, cls, mis, {k: None if v is None else s * (L - v) * sc for k, v in M.items()}))
    return rows


def _fits():
    out, fonts = {}, {}
    for name, pat, rom, ita in COMPARE:
        for sty, label in ((rom, "roman"), (ita, "italic")):
            fonts[(name, label)] = TTFont(pat % sty)
            out[(name, label)] = _fit_rows(fonts[(name, label)])
    return out, fonts


def _sel(fits, style, letters, scope=None, skip=()):
    return [(ch, cls, mis, d) for (n, s), rows in fits.items() if s == style and n not in skip
            for ch, cls, mis, d in rows if ch in letters and (scope is None or (mis <= SCOPE) == scope)]


def _stat(rows, k="halfway"):
    v = [d[k] for _, _, _, d in rows if d[k] is not None]
    return (statistics.median(abs(x) for x in v), sum(abs(x) <= 10 for x in v), len(v)) if v else None


def _cell(s):
    return "–" if s is None else f"{s[0]:.0f} ({s[1]}/{s[2]})"


def _figure(font, st, ch, lines, marks=(), caption="", width="0.135"):
    """ch in black over a light-blue o set against its bowl side, vertical lines (de-slanted x, label, style;
    carried at the slant; labels stacked, leftmost lowest) and the marks in red where font's own GPOS puts them."""
    G = _geo(font, st, ch)
    gs, cm, t, ym = G["gs"], G["cmap"], G["t"], G["ym"]
    P = lambda x, y: x + t * (y - ym)
    ghost = [G["D"], (1, 0, 0, 1, G["dx"], 0), G["S"]]
    raw = _path(gs, G["g"]).bounds
    L = [rf"\begin{{tikzpicture}}[{FSCALE}]",
         rf"\fill[rec!13] {_tikz_outline(gs, cm[0x6F], ghost)};",
         rf"\fill[black] {_tikz_outline(gs, G['g'], [])};",
         rf"\draw[rec,densely dashed,line width=0.4pt] {_tikz_outline(gs, cm[0x6F], ghost)};"]
    for cls in marks:
        att = _attachment(font, G["g"], cm[PROBE[cls]])
        if att:
            ba, (mx, my) = att
            L.append(rf"\fill[red!75!black] {_tikz_outline(gs, cm[PROBE[cls]], [(1, 0, 0, 1, ba.XCoordinate - mx, ba.YCoordinate - my)])};")
    y0, y1 = min(raw[1], 0) - 260, max(raw[3], G["xh"]) + 260
    labels = []
    for i, (x, label, style) in enumerate(sorted(lines)):
        yl = y1 + 25 + i * 85
        L.append(rf"\draw[{style}] ({P(x, y0):.1f},{y0}) -- ({P(x, y1):.1f},{y1}) -- ({P(x, y1):.1f},{yl});")
        labels.append(rf"\node[anchor=west,font=\scriptsize,inner sep=1pt,fill=white] at ({P(x, y1) - 8:.1f},{yl + 30}) {{{label}}};")
    L += labels
    L.append(r"\path (-80,-560) (760,1450);")
    L.append(r"\end{tikzpicture}")
    return (rf"\begin{{minipage}}[t]{{{width}\textwidth}}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.97\linewidth}}{{\centering\scriptsize {caption}}}\end{{minipage}}")


def _T(text, **kw):
    """Fill <<name>> placeholders (so that LaTeX braces need no doubling)."""
    for k, v in kw.items():
        text = text.replace(f"<<{k}>>", str(v))
    return text


def _lines(font, st, ch, hw, G, counter=True):
    lines = [(hw, r"\textbf{halfway}", "rec,line width=0.9pt")]
    if ch == "o":
        return lines
    lines.append((G["xm"], f"bbox {_off(G['xm'], hw)}", "dim,densely dashed"))
    if ch in OPEN:
        lines.append((G["xr"], f"round {_off(G['xr'], hw)}", "rec,densely dashed"))
    else:
        lines.append((G["xo"], f"o {_off(G['xo'], hw)}", "rec,densely dashed"))
        ca = _ca_target(font, st, ch)
        if counter and ca is not None:
            lines.append((ca, f"axis {_off(ca, hw)}", "red!70!black"))
    return lines


def _lib_rows(font, st, ch):
    """Composites: the halfway rule and its rivals on ch, at the patch's heights."""
    G = _geo(font, st, ch)
    hw = (G["xo"] + G["xm"]) / 2
    lean = LEAN if st in ("italic", "semibold_italic") else 0
    rr = {0: _round_target(font, st, ch, 0)[0], 2: _round_target(font, st, ch, 2)[0]}
    row = [_composite(font, st, ch, {0: hw, 2: hw}, r"\textbf{halfway}")]
    pair = lambda a, b: _off(a, hw) if round(a - hw) == round(b - hw) else f"{_off(a, hw)} / {_off(b, hw)}"
    row.append(_composite(font, st, ch, rr, f"round rule\\\\ {pair(rr[0], rr[2])}"))
    if ch in CLOSED:
        ca = _ca_target(font, st, ch)
        if ca is not None:
            row.append(_composite(font, st, ch, {0: ca, 2: ca}, f"counter axis\\\\ {_off(ca, hw)}"))
    if lean:
        row.append(_composite(font, st, ch, {0: G["xm"], 2: G["xm"]}, f"tight lane\\\\ {_off(G['xm'], hw)}"))
    else:
        row.append(_composite(font, st, ch, {0: G["xm"], 2: G["xm"]}, f"metric candidate\\\\ {_off(G['xm'], hw)}"))
    na, nb = _now(font, st, ch, 0), _now(font, st, ch, 2)
    row.append(_composite(font, st, ch, {0: na, 2: nb}, f"patch now\\\\ {pair(na, nb)}"))
    raw = _path(G["gs"], G["g"]).bounds
    for cls in (0, 2):
        pre = PRE.get((ch, cls))
        if pre and ord(pre) in G["cmap"]:
            a = _accent(G["gs"], G["cmap"][ord(pre)], raw, cls == 0, G["t"], G["ym"])
            row.append(_composite(font, st, ch, {}, rf'precomposed \char"{ord(pre):04X}\\ {_off(a, hw)}', pre=pre))
    return row + [r"\par\medskip"]


def write_halfway_rule_sheet():
    fits, cfonts = _fits()
    reg = TTFont(str(FONTS["regular_patch"]["path"]))
    ita = TTFont(str(FONTS["italic_patch"]["path"]))
    lib = {st: TTFont(str(FONTS[st + "_patch"]["path"])) for st in STYLES}
    rg = {ch: _geo(reg, "regular", ch) for ch in "ocebdpq"}
    ig = {ch: _geo(ita, "italic", ch) for ch in "ocebdpq"}
    mq = lambda G: _off((G["xo"] - G["xm"]) / 2 if G["side"] == "left" else (G["xm"] - G["xo"]) / 2, 0)

    # --- evidence
    def table_row(name, k):
        cells = [_cell(_stat(_sel(fits, s, L, sc), k)) for s in ("roman", "italic") for L in (CLOSED, OPEN)
                 for sc in (True,)]
        return (r"\textbf{halfway}" if k == "halfway" else name) + " & " + " & ".join(cells) + r" \\"
    fit_rows = "\n".join(table_row(k, k) for k in MODELS)
    all_rows = " & ".join(_cell(_stat(_sel(fits, s, L))) for s in ("roman", "italic") for L in (CLOSED, OPEN))
    out_rows = " & ".join(_cell(_stat(_sel(fits, s, L, False))) for s in ("roman", "italic") for L in (CLOSED, OPEN))
    # mismatch thirds
    every = sorted((mis, d["halfway"], s) for (n, s), rows in fits.items() for ch, cls, mis, d in rows if ch != "o")
    n = len(every)
    thirds = []
    for a, b in ((0, n // 3), (n // 3, 2 * n // 3), (2 * n // 3, n)):
        seg = every[a:b]
        thirds.append(rf"{seg[0][0]:.2f}--{seg[-1][0]:.2f} & {statistics.median(abs(x[1]) for x in seg):.0f} & "
                      rf"{sum(abs(x[1]) <= 10 for x in seg)}/{len(seg)} & {sum(x[2] == 'italic' for x in seg)} \\")
    # per font, roman, in scope: 0 = o's middle, 1 = bbox middle
    frac_rows = []
    for (name, style), rows in fits.items():
        if style != "roman":
            continue
        fr = {}
        for ch, cls, mis, d in rows:
            span = d["o's middle"] - d["bbox middle"]
            if ch != "o" and abs(span) > 8 and mis <= SCOPE:
                fr.setdefault("closed" if ch in CLOSED else "open", []).append(d["o's middle"] / span)
        frac_rows.append(f"{name} & " + " & ".join(
            f"{statistics.median(fr[g]):.2f}" if g in fr else "–" for g in ("closed", "open")) + r" \\")
    # italic: slant sweep (c e o), and the lean
    sweep_rows = []
    for (name, style), f in cfonts.items():
        if style != "italic":
            continue
        a0 = -f["post"].italicAngle
        cells = []
        for da in (-4, -2, 0, 2, 4):
            r = [abs(d["halfway"]) for ch, cls, mis, d in _fit_rows(f, a0 + da) if ch in OPEN + "o"]
            cells.append(f"{statistics.median(r):.0f}")
        best = min(range(5), key=lambda i: float(cells[i]))
        cells[best] = rf"\textbf{{{cells[best]}}}"
        sweep_rows.append(rf"{name} & {a0:.1f}° & " + " & ".join(cells) + r" \\")
    lean = {cls: [d["halfway"] for (n_, s), rows in fits.items() if s == "italic" and n_ != "Junicode"
                  for ch, c, mis, d in rows if c == cls and ch in OPEN + "o"] for cls in (0, 2)}
    o_lean = []
    for (n_, s), rows in fits.items():
        if s == "italic":
            d = {c: dd["halfway"] for ch, c, mis, dd in rows if ch == "o"}
            o_lean.append(f"{n_} {d[0] - d[2]:+.0f}".replace("-", "−"))
    it_open = _stat(_sel(fits, "italic", OPEN, True, skip=("Junicode",)))
    # Libertinus scope
    lib_scope = {}
    for st in STYLES:
        cm = lib[st].getBestCmap()
        lib_scope[st] = {ch: _models(lib[st], ch)[2] for ch, _ in LIB_LETTERS if ord(ch) in cm and ch != "o"}

    L = [r"""% Generated by run_halfway_rule_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}\usepackage{tikz}\usepackage{enumitem}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}
\newcommand{\hd}[1]{\textbf{\color{rec}#1}}
\begin{document}
\section*{The halfway rule (proposal, 2026-12-06)}"""]
    L.append(_T(r"""\hd{The rule.} For a letter whose bowl is o's, put a copy of o against the letter's bowl side, edge to edge, as for the round rule. The above and below anchor X is \textbf{halfway between o's middle and the letter's own bbox middle}. In italic every width and middle is taken across the slant: between the two lines at the style's slant that touch the glyph (the tight lane).

\hd{It is the round rule with m calculated.} o and the letter share the edge on the bowl side; o's middle is half o's width W\textsubscript{o} from it, the letter's bbox middle half its own width W. Halfway between them is o's middle moved
\[ m = \frac{W_o - W}{4} \quad\mbox{toward the bowl.} \]
\begin{itemize}[nosep]
\item o: W = W\textsubscript{o}, m = 0.
\item c e, open: narrower than o, m > 0 (toward the bowl): regular c <<mc>>, e <<me>>; italic c <<mci>>, e <<mei>>. The round rule's m = 10 was set by eye.
\item b d p q, closed with a stem: the stem and its serifs make the letter wider than o on the stem's side, m < 0 (toward the stem): regular b <<mb>>, d <<md>>, p <<mp>>, q <<mq>>. The round rule's m was 0.
\end{itemize}
The one number not taken from the glyphs is the weight, ½: o's middle and the bbox middle count equally. It is the same for every letter, style and font, and it is what the comparison fonts do (below).

\hd{Scope: the bowl must be o's.} The rule centres marks on o, so it holds only where the letter's bowl is o's. That is measured, not listed: on the bowl side of o's middle, the area where o and the letter's ink (in o's band, baseline to x-height with overshoots) differ, as a share of o's half. In scope up to <<scope>>. Over the comparison fonts the rule's error grows with this mismatch (table, next page), which is the test of the scope: where the bowl is o's, the rule fits.

\hd{Status.} A proposal: not in the patch. It would replace the round rule (o c e and the turned letters) and the counter axis (b d, decided 2026-12-01), and decide p and q above (open), in the styles and letters where the bowl is in scope.""",
                mc=mq(rg["c"]), me=mq(rg["e"]), mci=mq(ig["c"]), mei=mq(ig["e"]), mb=mq(rg["b"]), md=mq(rg["d"]),
                mp=mq(rg["p"]), mq=mq(rg["q"]), scope=f"{SCOPE:.2f}"))

    rr_c = _stat(_sel(fits, "roman", CLOSED, True), "round rule")
    L.append(_T(r"""
\section*{The argument}
\begin{enumerate}[nosep,leftmargin=*]
\item \hd{Two centres.} A mark over a letter drawn from o has two centres to respect. One is the centre of the form the reader recognises, o: for an open letter the eye completes the bowl, and for a closed one the bowl, not the stem, is the body. The other is the centre of the letter as drawn, including what the bowl lacks (c e) or what is added to it (the stem and serifs of b d p q). Each alone is an existing candidate with a known failure: o's middle alone is the round rule without m (marks look pushed to the open side of c e, and off the stem's weight in b d p q); the bbox middle alone is the metric candidate (marks look pushed to the closed side of c e). Equal weight is the simplest compromise between them, and it computes m instead of setting it by eye.
\item \hd{The centre the eye sees.} Vision research finds that the eye locates a shape at the centroid of its luminance, which for black type is the centroid of its ink. For the closed letters, the ink centroid of o's band and the halfway point agree and fit the comparison fonts equally well. For the open letters the ink centroid fails badly: the eye does not see the ink alone, it completes the bowl. The centroid of the completed figure (the convex hull of the ink, the opening closed by a straight line) does better, and in roman the halfway point best (in italic the two are about equal). So the halfway point is a metric stand-in for the centre of the perceived figure in both cases, read from two boxes, with no contour.
\item \hd{Against the round rule.} The same construction, and for c e the same place within a few units (m <<mc>> or <<me>> for 10). It differs on the closed letters, where the round rule's m = 0 puts the marks at o's middle: every comparison roman puts them toward the stem, and the round rule is <<rrc>> off there. The round rule's italic lean (13 left above) has little support (next pages).
\item \hd{Against the counter axis.} The counter axis is the middle of the counter, the white, midway between the centres of the two strokes. A heavy stem and a thin bowl stroke count the same, so the stem's weight is ignored; and as the stem's centre lies further in than o's stroke, the axis falls on the far side of o's middle, away from the stem. It is the worst fit of all on the closed letters, and it does not exist for an open counter.
\item \hd{Against the metric candidate.} The box alone. On closed roman letters it fits fairly, since the stem and serifs pull the box the way the fonts move the marks; but it takes all of the box and none of the bowl, and on c e it is the worst of the box-based rules. In italic the stage-6 candidate is the advance-width lane, whose sidebearings add their own error (italic c: <<laneerr>> from the halfway point, the tight lane <<tighterr>>).
\item \hd{Against the extreme points.} The horizontal-tangent points of the bowl follow the stress: on o the counter's top is left and its bottom right of the centre (round rule sheet), and in italic e the outline's top and bottom part by about 28. Marks on them tilt where the stroke is thick, which neither the fonts nor the designer's precomposed letters do consistently.
\item \hd{o.} Libertinus o is symmetric under a half turn (its stress is oblique, so it is not mirror-symmetric). Every rule built on a centre (bbox middle, o's middle, halfway, round rule, ink and hull centroids, counter axis) lands on the same point; only the extreme points (and, in italic, the advance-width lane with its uneven sidebearings, and the round rule's lean) differ. So o is not evidence for or against any of them; c e and b d p q are.
\end{enumerate}""", mc=mq(rg["c"]), me=mq(rg["e"]), rrc=f"{rr_c[0]:.0f}" if rr_c else "–",
                laneerr=_off(ita["hmtx"][ig["c"]["g"]][0] / 2 + ig["c"]["t"] * ig["c"]["ym"], (ig["c"]["xo"] + ig["c"]["xm"]) / 2),
                tighterr=_off(ig["c"]["xm"], (ig["c"]["xo"] + ig["c"]["xm"]) / 2)))

    L.append(_T(r"""\clearpage\section*{Evidence: the comparison fonts}
Gentium Plus, TeX Gyre Pagella, STIX Two Text, Noto Serif, Junicode, Brill (TeX Gyre Heros has no mark feature: its combining marks are not positioned, so it cannot be compared; no Czech font with IPA and positioned marks under an open licence was found). Where a circumflex above and a macron below land, taken across the slant, against each model: the median distance per 1000 em, and the cases within 10 of all. Closed: below b d, above p q; open: above and below c e. In scope only (mismatch up to <<scope>>). Round rule: m = 10 for c e, 0 otherwise; o's middle is the round rule without m.

{\small\begin{tabular}{@{}l r r r r@{}}\toprule
model & roman closed & roman open & italic closed & italic open \\ \midrule
<<fit>>
\midrule
halfway, all cases & <<all>> \\
halfway, out of scope & <<out>> \\
\bottomrule\end{tabular}}
\hspace{0.8cm}
{\small\begin{tabular}{@{}l r r r@{}}\toprule
bowl mismatch & halfway & within 10 & of them italic \\ \midrule
<<thirds>>
\bottomrule\end{tabular}}
\hspace{0.8cm}
{\small\begin{tabular}{@{}l r r@{}}\toprule
roman, in scope & closed & open \\ \midrule
<<frac>>
\bottomrule\end{tabular}}

Left: in roman the halfway rule is the best fit on the closed letters and as good as the round rule on the open ones (without its m), and only the ink centroid matches it on the closed letters, where they are the same point. Middle: all cases (roman and italic, open and closed) in thirds by bowl mismatch: the rule fits where the bowl is o's and degrades as it is less so; most italic letters are in the worse thirds. Right: where each font puts the marks on the scale from o's middle (0) to the bbox middle (1): Noto at 0.5 throughout, Pagella and Gentium at the bbox middle on the closed letters.""",
                scope=f"{SCOPE:.2f}", fit=fit_rows, all=all_rows, out=out_rows, thirds="\n".join(thirds),
                frac="\n".join(frac_rows)))

    L.append(_T(r"""\clearpage\section*{Italic}
\hd{The rule needs nothing new in italic.} A slanted bowl is still a bowl, and the eye completes it the same way; the construction is the roman one with every line at the style's slant. W and W\textsubscript{o} are measured between the slanted lines that touch each glyph, and m is a sideways distance: a line at the slant moved m sideways is m sideways at every height, so the slant does not change it.

\hd{It fits the italic open letters as the roman ones}, measured at each font's declared slant: c e in scope, median <<itopen>> without Junicode. Junicode's marks miss even its own italic o: they follow a steeper slant than the one the font declares, a convention of that font. Changing the slant by up to 4° either way (c e o, median distance from the halfway point; best in bold) shows that the best slant is within 2° of the declared one for all but Junicode:

{\small\begin{tabular}{@{}l r r r r r r@{}}\toprule
font & declared & −4° & −2° & declared & +2° & +4° \\ \midrule
<<sweep>>
\bottomrule\end{tabular}}

\hd{The lean.} The round rule moves italic above marks 13 further left, because o's counter is drawn about 2.5° more upright than the slant. The comparison italics do not agree on it: on c e o (without Junicode) the marks land a median of <<lean0>> above and <<lean2>> below the halfway point (+: toward the bowl side, left for c e o). On o, above minus below (positive: above further left): <<olean>>. Only STIX and Pagella lean their above marks; Gentium, Noto and Brill do not. The halfway rule takes no lean; whether to keep one is a separate decision, and it is shown here without.

\hd{Italic b d p q are less often o's bowl.} Italic d is a's bowl with an ascender, the foot of d and the entry of p are strokes of the pen rather than serifs, and the bowls are narrower or more pointed: they fall in the worse thirds of the mismatch more often than the romans. In scope they fit worse than the roman ones too (halfway <<itclosed>>), and the fonts disagree among themselves (STIX at the halfway point, Noto near o's middle). There the ink centroid fits better (<<itink>>): if the italic b d p q are to have an outline rule, the ink centroid is the candidate to test, not the halfway point. So in italic the rule is offered for o, c, e and the turned letters; italic b d p q keep their own decision (the counter axis for b d, open for p q), with the ink centroid as the rival to test.""",
                itopen=_cell(it_open), sweep="\n".join(sweep_rows),
                itclosed=_cell(_stat(_sel(fits, "italic", CLOSED, True))),
                itink=_cell(_stat(_sel(fits, "italic", CLOSED, True), "ink centroid")),
                lean0=_off(statistics.median(lean[0]), 0), lean2=_off(statistics.median(lean[2]), 0),
                olean=", ".join(o_lean)))

    # Noto
    noto = {"regular": cfonts[("Noto Serif", "roman")], "italic": cfonts[("Noto Serif", "italic")]}
    L.append(r"\clearpage\section*{How it works: Noto Serif}")
    L.append(r"Each letter in black over a copy of its o (light blue) set against the bowl side, across the slant in italic. Lines: the halfway point (blue, bold), o's middle (o), the bbox or tight lane middle (bbox), the round rule (c e) and the counter axis (red); each labelled with its difference from the halfway point (negative: left). In red, Noto's own circumflex and macron below where its GPOS puts them, on the sides by the bowl; under each letter, their difference from the halfway point and the letter's bowl mismatch. Noto Serif Italic has Libertinus italic's slant (12°).\par\medskip")
    for st in ("regular", "italic"):
        f = noto[st]
        for ch in "ocebdpq":
            G = _geo(f, st, ch)
            hw = (G["xo"] + G["xm"]) / 2
            cls = (0, 2) if ch in "oce" else (2,) if ch in "bd" else (0,)
            own = [_landing(f, G["g"], G["cmap"][PROBE[c]], G["t"], G["ym"]) for c in cls]
            mis = "" if ch == "o" else f", mismatch {_models(f, ch)[2]:.2f}"
            L.append(_figure(f, st, ch, _lines(f, st, ch, hw, G),
                             cls, f"Noto {'italic ' if st == 'italic' else ''}" + " / ".join(_off(x, hw) for x in own if x is not None) + mis))
        L.append(r"\par\medskip")

    # Libertinus regular and italic
    for st, font, title in (("regular", reg, "Libertinus regular"), ("italic", ita, "Libertinus italic")):
        L.append(rf"\clearpage\section*{{{title}}}")
        L.append(r"The same construction on the patched font; the marks in red are the patch's now. Then each letter with a circumflex and a macron below centred on each candidate, at the patch's heights, labelled with the difference from the halfway point: the round rule (with its lean above, in italic), the counter axis, the metric candidate (in italic, the tight lane: the halfway rule's own box), the patch now and the designer's precomposed letters. Under each construction: the patch's difference from the halfway point and the bowl mismatch (in scope up to " + f"{SCOPE:.2f}" + ").\\par\\medskip")
        for ch in "ocebdpq":
            G = _geo(font, st, ch)
            hw = (G["xo"] + G["xm"]) / 2
            cls = (0, 2) if ch in "oce" else (2,) if ch in "bd" else (0,)
            now = [_now(font, st, ch, c) for c in cls]
            mis = "" if ch == "o" else f", mismatch {_models(font, ch)[2]:.2f}" + ("" if _models(font, ch)[2] <= SCOPE else " (out)")
            L.append(_figure(font, st, ch, _lines(font, st, ch, hw, G), cls,
                             "patch now " + " / ".join(_off(x, hw) for x in now) + mis))
        L.append(r"\par\medskip")
        for ch in "cebdpq":
            L += _lib_rows(font, st, ch)

    # scope and anchors, four styles
    L.append(r"\clearpage\section*{Libertinus: scope and anchor X in the four styles}")
    L.append(r"For each letter drawn from o, or possibly so, its bowl mismatch (in scope up to " + f"{SCOPE:.2f}" + r", else gray), the halfway rule's base anchor X in the patched font, and the difference from it of the patch now, the round rule (with its lean in the italics above) and the counter axis. Sides by the bowl only: o c e, the turned and a-like letters above and below, b d below, p q above. Italics: no lean in the halfway rule.\par")
    L.append(r"{\small\begin{longtable}{@{}l l l r r r r r l@{}}\toprule")
    L.append(r"style & letter & side & mismatch & halfway & patch now & round rule & counter axis & patch set by \\ \midrule \endhead")
    for st in STYLES:
        font = lib[st]
        cm = font.getBestCmap()
        own = _owners(st)
        first = True
        for ch, sides in LIB_LETTERS:
            if ord(ch) not in cm:
                continue
            G = _geo(font, st, ch)
            hw = (G["xo"] + G["xm"]) / 2
            mis = lib_scope[st].get(ch)
            ins = mis is None or mis <= SCOPE
            for cls in sides:
                ax, land = _anchor_x(font, ch, cls), _now(font, st, ch, cls)
                if ax is None or land is None:
                    continue
                conv = lambda x: None if x is None else round(ax + x - land)
                h = conv(hw)
                rr = conv(_round_target(font, st, ch, cls)[0])
                ca = conv(_ca_target(font, st, ch)) if ch in CLOSED else None
                d = lambda v: "–" if v is None else f"{v - h:+d}".replace("-", "−")
                hcell = rf"\textbf{{{h}}}" if ins else rf"{{\color{{dim}}{h}}}"
                mcell = "–" if mis is None else (f"{mis:.2f}" if ins else rf"{{\color{{dim}}{mis:.2f}}}")
                L.append(rf"{LABEL[st] if first else ''} & {ch} & {'above' if cls == 0 else 'below'} & {mcell} & {hcell} & "
                         rf"{ax} ({d(ax)}) & {d(rr)} & {d(ca)} & {own.get(G['g'], {}).get(str(cls), '')} \\")
                first = False
        L.append(r"\midrule")
    L.append(r"\bottomrule\end{longtable}}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
