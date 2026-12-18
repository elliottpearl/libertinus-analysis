# rounded_letter_rule_sheet.py
"""
Test sheet for the rounded letter rule (proposed 2026-12-06 as the halfway rule sheet, approved 2026-12-17 and in
the patch since then as stage 7c, font_patching_roundedletters.py). The rule, from the comparison fonts:

- closed rounded letters (o, b d p q, ɑ ꭤ ɒ): the ink centroid of the letter in o's band (baseline to x-height,
  overshoots included), taken across the slant;
- open rounded letters (c e ɔ ə ǝ ɘ): the halfway rule, halfway between o's middle (a copy of o set against the
  letter's bowl side) and the letter's bbox middle, i.e. the round rule with m = (W_o - W) / 4;
- no lean in italic.

It compares them with the round rule, the counter axis, the metric candidate, the hull centroid and a bowl
reconstructed by fitting an ellipse to the letter's own outer arc, shows the lean against the counter's
chord-midpoint line, draws on Noto Serif and the patched Libertinus (read only; no fonts written; Brill is
measured in memory, never drawn) and lists the anchor X in the four styles, checked against the patch.
Run by run_rounded_letter_rule_sheet.py after run_patch_font.py; PDF: cd tex && xelatex rounded_letter_rule_test_sheet.tex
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
from .font_patching_roundedletters import rule_targets
from .round_rule_sheet import (LABEL, LEAN, PROBE, STYLES, _accent, _anchor_x, _area, _attachment, _bowl_side,
                               _composite, _counter_axis, _cut, _geo, _landing, _now, _off, _owners, _path,
                               _round_target, _tikz_outline)

OUT = Path("tex/rounded_letter_rule_test_sheet.tex")
COMPARE = [("Gentium Plus", "fonts/GentiumPlus-%s.ttf", "Regular", "Italic"),
           ("TeX Gyre Pagella", "fonts/texgyrepagella-%s.otf", "regular", "italic"),
           ("STIX Two Text", "fonts/STIXTwoText-%s.ttf", "Regular", "Italic"),
           ("Noto Serif", "fonts/NotoSerif-%s.ttf", "Regular", "Italic"),
           ("Junicode", "fonts/JunicodeTwoBeta-%s.otf", "Regular", "Italic"),
           ("Brill", "fonts/Brill-%s.ttf", "Roman", "Italic")]
SKIP_ITALIC = ("Junicode",)       # its italic marks miss even its own o: a steeper slant than it declares
OPEN, CLOSED = set("ceɔəǝɘ"), set("obdpqɑꭤɒ")
# the sides where the marks sit by the bowl (above b d is the ascender, below p q the descender)
SIDES = {"o": (0, 2), "c": (0, 2), "e": (0, 2), "ɔ": (0, 2), "ə": (0, 2), "ǝ": (0, 2), "ɘ": (0, 2),
         "b": (2,), "d": (2,), "p": (0,), "q": (0,), "ɑ": (0, 2), "ꭤ": (0, 2), "ɒ": (0, 2)}
GROUPS = [("c e", "ce"), ("ɔ ə ǝ ɘ", "ɔəǝɘ"), ("b d p q", "bdpq"), ("ɑ ɒ", "ɑɒ")]
MODELS = ["ink centroid", "halfway", "hull centroid", "bbox middle", "round rule", "o's middle", "counter axis",
          "bowl ellipse", "halfway from bowl ellipse"]
RECOMMEND = lambda ch: "ink centroid" if ch in CLOSED else "halfway"
FSCALE = "x=0.0044cm,y=0.0044cm"
PRE = {("o", 0): "ô", ("c", 0): "ĉ", ("e", 0): "ê", ("e", 2): "ẹ", ("b", 2): "ḅ", ("d", 2): "ḍ", ("p", 0): "ṗ"}


# ---------------------------------------------------------------- geometry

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


def _pts(p):
    s = _Sampler()
    p.draw(s)
    return s.pts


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


def _solve(M, v):
    n = len(v)
    A = [row[:] + [v[i]] for i, row in enumerate(M)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(n):
            if r != c:
                f = A[r][c] / A[c][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return [A[i][n] / A[i][i] for i in range(n)]


def _ellipse(P):
    """Least-squares conic A x^2 + B xy + C y^2 + D x + E y = 1 through P; (cx, cy, a, b, angle) or None."""
    mx, my = statistics.mean(x for x, _ in P), statistics.mean(y for _, y in P)
    rows = [((x - mx) ** 2, (x - mx) * (y - my), (y - my) ** 2, x - mx, y - my) for x, y in P]
    M = [[sum(r[i] * r[j] for r in rows) for j in range(5)] for i in range(5)]
    A, B, C, D, E = _solve(M, [sum(r[i] for r in rows) for i in range(5)])
    det = 4 * A * C - B * B
    if det <= 0:
        return None
    x0, y0 = (B * E - 2 * C * D) / det, (B * D - 2 * A * E) / det
    F = A * x0 * x0 + B * x0 * y0 + C * y0 * y0 + D * x0 + E * y0 - 1
    th = 0.5 * math.atan2(B, A - C)
    c, s = math.cos(th), math.sin(th)
    l1 = A * c * c + B * c * s + C * s * s
    l2 = A * s * s - B * c * s + C * c * c
    if -F / l1 <= 0 or -F / l2 <= 0:
        return None
    return x0 + mx, y0 + my, math.sqrt(-F / l1), math.sqrt(-F / l2), th


def _frame(f, angle=None):
    ang = -f["post"].italicAngle if angle is None else angle
    t = math.tan(math.radians(ang)) if ang else 0.0
    xh = f["OS/2"].sxHeight
    return t, xh / 2, (1, 0, -t, 1, t * xh / 2, 0), xh


def _rect(x0, x1, y0, y1):
    r = SkPath()
    pen = r.getPen()
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return r


def _bowl_fit(p, ob, side, ch):
    """Ellipse fitted to the letter's own outer arc in o's band, the stem left out (points beyond the counter's
    stem-side edge plus a tenth of its width); also the points used. None if no counter."""
    band = simplify(_cut(p, ob[1] - 30, ob[3] + 30))
    cs = list(band.contours)
    size = lambda c: (c.bounds[2] - c.bounds[0]) * (c.bounds[3] - c.bounds[1])
    outer = max(cs, key=size)
    inner = [c for c in cs if c is not outer and c.bounds[0] > outer.bounds[0] and c.bounds[2] < outer.bounds[2]]
    if not inner:
        return None
    cb = max(inner, key=size).bounds
    cw = cb[2] - cb[0]
    if ch == "o":
        keep = lambda x: True
    elif side == "right":
        keep = lambda x: x > cb[0] + 0.1 * cw
    else:
        keep = lambda x: x < cb[2] - 0.1 * cw
    P = [(x, y) for x, y in _pts(outer) if keep(x) and ob[1] - 29 < y < ob[3] + 29]
    e = _ellipse(P) if len(P) > 20 else None
    return (e, P) if e else None


_MODELS = {}


def _models(f, ch, angle=None):
    """For ch in font f, de-slanted: (side, {model: x}, mismatch, extras). Cached per font object."""
    key = (id(f), ch, angle)
    if key in _MODELS:
        return _MODELS[key]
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
    m = 10 if ch in "ceɔəǝɘ" else 0
    band = simplify(_cut(p, ob[1], ob[3]))
    sp = StatisticsPen()
    band.draw(sp)
    dx = b[0] - ob[0] if side != "right" else b[2] - ob[2]
    mv = SkPath()
    o.draw(TransformPen(mv.getPen(), (1, 0, 0, 1, dx, 0)))
    half = _rect(b[0] - 50, xo, ob[1] - 5, ob[3] + 5) if side != "right" else _rect(xo, b[2] + 50, ob[1] - 5, ob[3] + 5)
    mis = _area(op(op(band, half, PathOp.INTERSECTION), op(mv, half, PathOp.INTERSECTION), PathOp.XOR)) / \
        _area(op(mv, half, PathOp.INTERSECTION))
    M = {"ink centroid": sp.meanX, "halfway": (xo + xm) / 2, "hull centroid": _hull_cx(_pts(band)),
         "bbox middle": xm, "round rule": xo - m if side == "left" else xo + m, "o's middle": xo,
         "counter axis": _counter_axis(p, xh), "bowl ellipse": None, "halfway from bowl ellipse": None}
    bf = _bowl_fit(p, ob, side, ch) if ch in CLOSED else None
    if bf:
        M["bowl ellipse"] = bf[0][0]
        M["halfway from bowl ellipse"] = (bf[0][0] + xm) / 2
    _MODELS[key] = (side, M, mis, dict(bowl=bf, xo=xo, xm=xm, b=b))
    return _MODELS[key]


# ---------------------------------------------------------------- evidence

def _fits():
    """{(font, style): [(ch, cls, mismatch, {model: landing - model, + toward the bowl side, per 1000 em})]}"""
    out, fonts = {}, {}
    for name, pat, rom, ita in COMPARE:
        for sty, label in ((rom, "roman"), (ita, "italic")):
            f = TTFont(pat % sty)
            fonts[(name, label)] = f
            cm = f.getBestCmap()
            sc = 1000 / f["head"].unitsPerEm
            t, ym, _, _ = _frame(f)
            rows = []
            for ch, sides in SIDES.items():
                if ord(ch) not in cm:
                    continue
                side, M, mis, _ = _models(f, ch)
                s = 1 if side == "right" else -1
                for cls in sides:
                    L = _landing(f, cm[ord(ch)], cm[PROBE[cls]], t, ym)
                    if L is not None:
                        rows.append((ch, cls, mis, {k: None if v is None else s * (L - v) * sc for k, v in M.items()}))
            out[(name, label)] = rows
    return out, fonts


def _sel(fits, style, letters):
    return [(ch, cls, mis, d) for (n, s), rows in fits.items() if s == style and not (s == "italic" and n in SKIP_ITALIC)
            for ch, cls, mis, d in rows if ch in letters]


def _stat(rows, k):
    v = [d[k] for _, _, _, d in rows if d[k] is not None]
    return (statistics.median(abs(x) for x in v), sum(abs(x) <= 10 for x in v), len(v)) if v else None


def _cell(s, bold=False):
    if s is None:
        return "–"
    t = f"{s[0]:.0f} ({s[1]}/{s[2]})"
    return rf"\textbf{{{t}}}" if bold else t


def _chord_line(f, angle=None):
    """o's counter, middle of the horizontal chord at five heights (de-slanted): line x = mx + k (y - my)."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    t, ym, D, xh = _frame(f, angle)
    p = _path(gs, cm[0x6F], D)
    pts = [((lo + hi) / 2 * xh, _counter_axis(p, xh, lo, hi))
           for lo, hi in ((0.15, 0.30), (0.30, 0.45), (0.45, 0.60), (0.60, 0.75), (0.75, 0.88))]
    my, mx = statistics.mean(y for y, _ in pts), statistics.mean(x for _, x in pts)
    k = sum((y - my) * (x - mx) for y, x in pts) / sum((y - my) ** 2 for y, _ in pts)
    return mx, my, k, pts


def _mark_y(f, g, cls):
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    ba, (mx, my) = _attachment(f, g, cm[PROBE[cls]])
    mb = _path(gs, cm[PROBE[cls]]).bounds
    return (mb[1] + mb[3]) / 2 - my + ba.YCoordinate


def _parting(f):
    """o: (predicted, observed) parting of above vs below marks, per 1000 em, + = above further left. Predicted:
    the counter's chord-midpoint line carried from the macron's height to the circumflex's."""
    cm = f.getBestCmap()
    sc = 1000 / f["head"].unitsPerEm
    t, ym, _, _ = _frame(f)
    g = cm[0x6F]
    if any(_attachment(f, g, cm[PROBE[c]]) is None for c in (0, 2)):
        return None
    ya, yb = _mark_y(f, g, 0), _mark_y(f, g, 2)
    _, _, k, _ = _chord_line(f)
    La, Lb = _landing(f, g, cm[PROBE[0]], t, ym), _landing(f, g, cm[PROBE[2]], t, ym)
    return -k * (ya - yb) * sc, (Lb - La) * sc


# ---------------------------------------------------------------- drawing

def _T(text, **kw):
    for k, v in kw.items():
        text = text.replace(f"<<{k}>>", str(v))
    return text


def _ellipse_path(e, P):
    cx, cy, a, b, th = e
    c, s = math.cos(th), math.sin(th)
    pts = [(cx + a * math.cos(u) * c - b * math.sin(u) * s, cy + a * math.cos(u) * s + b * math.sin(u) * c)
           for u in (2 * math.pi * i / 72 for i in range(72))]
    return " -- ".join(f"({P(x, y):.1f},{y:.1f})" for x, y in pts) + " -- cycle"


def _figure(font, st, ch, lines, marks=(), caption="", width="0.135", bowl=False):
    """ch in black over a light-blue o set against its bowl side, vertical lines (de-slanted x, label, style),
    carried at the slant, labels stacked; the marks in red where font's own GPOS puts them; with bowl, the
    ellipse fitted to the letter's own outer arc (orange) and the points it was fitted to."""
    G = _geo(font, st, ch)
    gs, cm, t, ym = G["gs"], G["cmap"], G["t"], G["ym"]
    P = lambda x, y: x + t * (y - ym)
    ghost = [G["D"], (1, 0, 0, 1, G["dx"], 0), G["S"]]
    raw = _path(gs, G["g"]).bounds
    L = [rf"\begin{{tikzpicture}}[{FSCALE}]",
         rf"\fill[rec!13] {_tikz_outline(gs, cm[0x6F], ghost)};",
         rf"\fill[black] {_tikz_outline(gs, G['g'], [])};",
         rf"\draw[rec,densely dashed,line width=0.4pt] {_tikz_outline(gs, cm[0x6F], ghost)};"]
    if bowl:
        bf = _models(font, ch)[3]["bowl"]
        if bf:
            e, pts = bf
            L.append(rf"\draw[orange!90!black,line width=0.8pt] {_ellipse_path(e, P)};")
            for x, y in pts[::6]:
                L.append(rf"\fill[orange!90!black] ({P(x, y):.1f},{y:.1f}) circle (6);")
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


def _lines(font, st, ch):
    _, M, _, _ = _models(font, ch)
    rec = RECOMMEND(ch)
    r = M[rec]
    lab = lambda k, short: rf"\textbf{{{short}}}" if k == rec else f"{short} {_off(M[k], r)}"
    lines = [(M[rec], lab(rec, "ink" if rec == "ink centroid" else "halfway"), "rec,line width=0.9pt")]
    if ch == "o":
        return lines, r
    others = (["halfway", "bbox middle", "counter axis"] if ch in CLOSED else ["round rule", "bbox middle"])
    sty = {"halfway": "rec,densely dashed", "bbox middle": "dim,densely dashed", "counter axis": "red!70!black",
           "round rule": "rec,densely dotted"}
    short = {"halfway": "halfway", "bbox middle": "bbox", "counter axis": "axis", "round rule": "round"}
    for k in others:
        if M[k] is not None:
            lines.append((M[k], lab(k, short[k]), sty[k]))
    return lines, r


def _lean_panel(font, st, caption, width="0.235"):
    """o (gray) across the slant: the slant line through its middle (blue), the middle of the counter's chords
    at five heights (red dots) and the line fitted to them (red), the font's own marks (black) and, at each mark's
    height, how far the counter's line and the mark are from the slant line."""
    G = _geo(font, st, "o")
    gs, cm, t, ym = G["gs"], G["cmap"], G["t"], G["ym"]
    P = lambda x, y: x + t * (y - ym)
    mx, my, k, pts = _chord_line(font)
    line = lambda y: mx + k * (y - my)
    xo = G["xo"]
    L = [r"\begin{tikzpicture}[x=0.0062cm,y=0.0062cm]",
         rf"\fill[black!22] {_tikz_outline(gs, G['g'], [])};"]
    for cls in (0, 2):
        ba, (mx_, my_) = _attachment(font, G["g"], cm[PROBE[cls]])
        L.append(rf"\fill[black] {_tikz_outline(gs, cm[PROBE[cls]], [(1, 0, 0, 1, ba.XCoordinate - mx_, ba.YCoordinate - my_)])};")
    y0, y1 = -200, G["xh"] + 230
    L.append(rf"\draw[rec,line width=0.6pt] ({P(xo, y0):.1f},{y0}) -- ({P(xo, y1):.1f},{y1});")
    L.append(rf"\draw[red!70!black,line width=0.6pt] ({P(line(y0), y0):.1f},{y0}) -- ({P(line(y1), y1):.1f},{y1});")
    for y, x in pts:
        L.append(rf"\fill[red!70!black] ({P(x, y):.1f},{y:.1f}) circle (10);")
    sc = 1000 / font["head"].unitsPerEm
    for cls, name in ((0, "above"), (2, "below")):
        y = _mark_y(font, G["g"], cls)
        land = _landing(font, G["g"], cm[PROBE[cls]], t, ym)
        a, c, m = P(xo, y), P(line(y), y), P(land, y)
        L.append(rf"\draw[densely dotted] ({min(a, c, m) - 60:.1f},{y:.1f}) -- ({max(a, c, m) + 60:.1f},{y:.1f});")
        L.append(rf"\draw[red!70!black,thick] ({c:.1f},{y - 22:.1f}) -- ({c:.1f},{y + 22:.1f});")
        L.append(rf"\node[anchor=west,font=\scriptsize,inner sep=2pt,align=left] at ({max(a, c, m) + 60:.1f},{y:.1f}) "
                 rf"{{{name}: counter {_off((line(y) - xo) * sc, 0)}\\ mark {_off((land - xo) * sc, 0)}}};")
    L.append(r"\path (-60,-230) (950,760);")
    L.append(r"\end{tikzpicture}")
    return (rf"\begin{{minipage}}[t]{{{width}\textwidth}}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.97\linewidth}}{{\centering\scriptsize {caption}}}\end{{minipage}}")


def _chart(points):
    """Predicted (counter) vs observed (marks) parting, per 1000 em: (x, y, label, colour)."""
    lo = min(-10, min(min(x, y) for x, y, _, _ in points)) - 5
    hi = max(60, max(max(x, y) for x, y, _, _ in points)) + 5
    s = 7.0 / (hi - lo)
    X = lambda v: (v - lo) * s
    L = [r"\begin{tikzpicture}",
         rf"\fill[rec!10] ({X(lo):.2f},{X(-5):.2f}) rectangle ({X(hi):.2f},{X(5):.2f});",
         rf"\draw[black!30] ({X(lo):.2f},{X(0):.2f}) -- ({X(hi):.2f},{X(0):.2f}) ({X(0):.2f},{X(lo):.2f}) -- ({X(0):.2f},{X(hi):.2f});",
         rf"\draw[black!45,dashed] ({X(lo):.2f},{X(lo):.2f}) -- ({X(hi):.2f},{X(hi):.2f}) node[above left,font=\scriptsize] {{marks follow the counter}};",
         rf"\node[font=\scriptsize,anchor=east] at ({X(hi):.2f},{X(-8):.2f}) {{no lean (within 5)}};",
         rf"\draw[->] ({X(lo):.2f},{X(lo):.2f}) -- ({X(hi):.2f},{X(lo):.2f}) node[below left,font=\scriptsize] {{counter's line: predicted parting}};",
         rf"\draw[->] ({X(lo):.2f},{X(lo):.2f}) -- ({X(lo):.2f},{X(hi):.2f}) node[above right,font=\scriptsize] {{marks: observed parting}};"]
    for v in range(int(lo // 20) * 20, int(hi) + 1, 20):
        if lo <= v <= hi:
            L.append(rf"\node[font=\tiny,below] at ({X(v):.2f},{X(lo):.2f}) {{{v}}}; \node[font=\tiny,left] at ({X(lo):.2f},{X(v):.2f}) {{{v}}};")
    for i, (x, y, label, col) in enumerate(points, 1):
        L.append(rf"\fill[{col}] ({X(x):.2f},{X(y):.2f}) circle (2pt);")
        L.append(rf"\node[font=\tiny,text=black,{'above' if i % 2 else 'below'}=1pt] at ({X(x):.2f},{X(y):.2f}) {{{i}}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def _composites(font, st, ch, orig=None):
    G = _geo(font, st, ch)
    _, M, _, _ = _models(font, ch)
    rec = RECOMMEND(ch)
    r = M[rec]
    italic = st in ("italic", "semibold_italic")
    rr = {0: _round_target(font, st, ch, 0)[0], 2: _round_target(font, st, ch, 2)[0]}
    pair = lambda a, b: _off(a, r) if round(a - r) == round(b - r) else f"{_off(a, r)} / {_off(b, r)}"
    row = [_composite(font, st, ch, {0: r, 2: r}, rf"\textbf{{{rec}}}")]
    if ch in CLOSED:
        row.append(_composite(font, st, ch, {0: M["halfway"], 2: M["halfway"]}, f"halfway\\\\ {_off(M['halfway'], r)}"))
    row.append(_composite(font, st, ch, rr, f"round rule\\\\ {pair(rr[0], rr[2])}"))
    if ch in CLOSED and M["counter axis"] is not None:
        row.append(_composite(font, st, ch, {0: M["counter axis"], 2: M["counter axis"]}, f"counter axis\\\\ {_off(M['counter axis'], r)}"))
    if ch in OPEN:
        row.append(_composite(font, st, ch, {0: M["hull centroid"], 2: M["hull centroid"]}, f"hull centroid\\\\ {_off(M['hull centroid'], r)}"))
    row.append(_composite(font, st, ch, {0: M["bbox middle"], 2: M["bbox middle"]},
                          f"{'tight lane' if italic else 'metric candidate'}\\\\ {_off(M['bbox middle'], r)}"))
    if orig is not None:
        na, nb = _now(orig, st, ch, 0), _now(orig, st, ch, 2)
        if na is not None and nb is not None:
            row.append(_composite(font, st, ch, {0: na, 2: nb}, f"designer\\\\ {pair(na, nb)}"))
    raw = _path(G["gs"], G["g"]).bounds
    for cls in (0, 2):
        pre = PRE.get((ch, cls))
        if pre and ord(pre) in G["cmap"]:
            a = _accent(G["gs"], G["cmap"][ord(pre)], raw, cls == 0, G["t"], G["ym"])
            row.append(_composite(font, st, ch, {}, rf'precomposed \char"{ord(pre):04X}\\ {_off(a, r)}', pre=pre))
    return row + [r"\par\medskip"]


# ---------------------------------------------------------------- the sheet

def write_rounded_letter_rule_sheet():
    fits, cfonts = _fits()
    lib = {st: TTFont(str(FONTS[st + "_patch"]["path"])) for st in STYLES}
    orig = {st: TTFont(str(FONTS[st]["path"])) for st in STYLES}
    reg, ita = lib["regular"], lib["italic"]

    # evidence table: models x groups x styles; the recommended cell in bold
    head = " & ".join(f"{g} {s}" for g, _ in GROUPS for s in ("roman", "italic"))
    trows = []
    for k in MODELS:
        cells = []
        for g, letters in GROUPS:
            rec = "ink centroid" if letters[0] in CLOSED else "halfway"
            for s in ("roman", "italic"):
                cells.append(_cell(_stat(_sel(fits, s, letters), k), bold=(k == rec)))
        trows.append(k + " & " + " & ".join(cells) + r" \\")
    # exactly at the bbox middle on the turned letters
    exact = {}
    for (n, s), rows in fits.items():
        for ch, cls, mis, d in rows:
            if ch in "ɔəǝɘ":
                exact.setdefault(n, []).append(abs(d["bbox middle"]) <= 1)
    exact_txt = ", ".join(f"{n} {sum(v)} of {len(v)}" for n, v in exact.items() if v)
    # the lean
    pts = []
    for (n, s), f in cfonts.items():
        if _parting(f) is None:
            continue
        pr, ob = _parting(f)
        pts.append((pr, ob, f"{n.split()[0]} {s}", "rec" if s == "roman" else "red!70!black"))
    for st in STYLES:
        if _parting(orig[st]) is None:
            continue
        pr, ob = _parting(orig[st])
        pts.append((pr, ob, f"Libertinus {LABEL[st].lower()}", "orange!90!black"))
    pts.append((_parting(ita)[0], float(LEAN), "round rule's lean (italic)", "black"))
    part_rows = "\n".join(rf"{i} & {lab} & {_off(x, 0)} & {_off(y, 0)} \\" for i, (x, y, lab, _) in enumerate(pts, 1))
    # bowl ellipse vs o
    ell = []
    for (n, s), f in cfonts.items():
        for ch in "bdpq":
            side, M, mis, X = _models(f, ch)
            if M["bowl ellipse"] is not None:
                sgn = 1 if side == "right" else -1
                ell.append(sgn * (M["bowl ellipse"] - M["o's middle"]) * 1000 / f["head"].unitsPerEm)
    ell.sort()
    ell_lo, ell_hi = ell[len(ell) // 10], ell[-len(ell) // 10 - 1]
    gc, ge = _geo(reg, "regular", "c"), _geo(reg, "regular", "e")

    L = [r"""% Generated by run_rounded_letter_rule_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}\usepackage{tikz}\usepackage{enumitem}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}
\newcommand{\hd}[1]{\textbf{\color{rec}#1}}
\begin{document}
\section*{The rounded letter rule: anchor X for the rounded letters (approved and in the patch, 2026-12-17)}"""]
    L.append(_T(r"""\fbox{\parbox{0.97\textwidth}{\textbf{The rule} (one rule, two methods; stage 7c of the patch since 2026-12-17; it replaces the round rule of 2026-12-04 and the counter axis of b and d of 2026-12-01). Positions are taken across the slant and carried back at it; Y is not touched.
\begin{enumerate}[nosep,leftmargin=*]
\item \textbf{Closed rounded letters} (o, b d p q, ɑ ꭤ ɒ; marks on the side of the bowl): the \textbf{ink centroid}, the centroid of the letter's ink in o's band (baseline to x-height with overshoots), taken across the slant. It reads the outline; it needs no o, and no test of whether the bowl is o's.
\item \textbf{Open rounded letters} (c e ɔ ə ǝ ɘ): the \textbf{halfway rule}, halfway between o's middle (a copy of o set against the letter's bowl side, edge to edge) and the letter's bbox middle (in italic, the middle of the tight lane). It is the round rule with m = (W\textsubscript{o} − W)/4 toward the bowl, read from two boxes: regular c <<mc>>, e <<me>>.
\item \textbf{No lean} in italic: the same rules across the slant, above and below alike.
\item \textbf{Sides}: the bowl's side (o, ɑ ꭤ ɒ and the open letters above and below; b d below; p q above). b and d take the same X above, on the ascender side, as the counter axis did; the comparison fonts follow no convention there. In italic, ƀ ƃ ƌ ɖ (which stage 8 cannot fit to b or d) take their own ink centroid, and ȡ d's, moved with the stem.
\end{enumerate}}}

\hd{Why the ink centroid for a closed letter.} The eye locates a shape at the centroid of its luminance, for black type the centroid of its ink (the centroid model of visual localisation). A closed letter is a complete figure, and its marks belong over and under that figure; the comparison fonts put them there: the ink centroid is the best fit, or tied for it, on b d p q and ɑ ɒ, in roman and in italic (table). It counts the stem with its real weight, which every rival gets wrong in its own way: o's middle and the round rule ignore the stem; the counter axis counts the heavy stem no more than the thin bowl stroke and falls on the far side of o's middle; the bbox middle counts the stem's serifs and hooks as if they were mass. In roman, where b d p q are o's bowl plus a stem, the ink centroid and the halfway point are the same point (both fit to a median of 4): the halfway rule is a box-only stand-in for it there. Where the bowl is not o's (Libertinus italic b, d, q), the halfway rule has nothing to stand on, and the ink centroid needs nothing.

\hd{Why the halfway rule for an open letter.} For an open letter the ink centroid fails badly (median 21--45): the eye does not see the ink alone, it completes the bowl, and the figure it locates is the completed o. The halfway point weighs o's middle (the completed figure) and the bbox middle (the letter as drawn) equally, which computes the compensation that the round rule set by eye (m = 10). The centroid of the completed figure (the convex hull of the ink: the opening closed by a straight line) is a contour-reading alternative and fits about as well (table); the halfway rule is preferred because it reads two boxes only.

\hd{Turned letters.} The comparison fonts put ɔ ə ǝ ɘ nearer their bbox middle (the metric candidate) than the halfway point. Many are at it to within a unit (<<exact>>), which looks like anchors placed by a default rather than by eye, so it is weak evidence. A turned letter is the same bowl as c or e, read the same way, so the recommendation follows c and e.

\hd{Why not reconstruct the bowl.} Where o does not match a closed letter, the letter's own bowl can be reconstructed by fitting an ellipse to its outer arc, the stem left out (section ``Reconstructing the bowl''). The fitted bowl is narrower than o and its centre lies away from the stem (comparison fonts, b d p q: <<ello>> to <<ellhi>> per 1000 from o's middle), because the stem stands inside the circle the arc implies. The fonts centre their marks neither on it nor halfway from it (table). The reconstructed bowl is the right figure for the counter, but the marks are centred on the ink.

\hd{Why no lean.} Section ``The lean'': the counters tilt, the marks do not follow.

\section*{Evidence}
Where a circumflex above and a macron below land in Gentium Plus, TeX Gyre Pagella, STIX Two Text, Noto Serif, Junicode and Brill, taken across each font's declared slant, against each model: median distance per 1000 em (cases within 10 / all). The recommended model of each group in bold. Junicode italic is left out: its marks miss even its own italic o, at a steeper slant than it declares. Sides by the bowl only (below b d, above p q).

{\small\begin{tabular}{@{}l *{8}{r}@{}}\toprule
model & <<head>> \\ \midrule
<<rows>>
\bottomrule\end{tabular}}""",
                mc=_off((gc["xo"] - gc["xm"]) / 2, 0), me=_off((ge["xo"] - ge["xm"]) / 2, 0),
                exact=exact_txt, ello=f"{ell_lo:+.0f}".replace("-", "−"), ellhi=f"{ell_hi:+.0f}".replace("-", "−"),
                head=head, rows="\n".join(trows)))

    # the lean
    stix, noto = cfonts[("STIX Two Text", "italic")], cfonts[("Noto Serif", "italic")]
    L.append(r"\clearpage\section*{The lean}")
    L.append(r"The round rule moves italic above marks 13 further left, reasoning that the italic bowl is drawn more upright than the slant. The question is whether marks follow the lean of the counter. Each panel: o in gray, across its slant; the slant line through its middle (blue); the middle of the counter's horizontal chords at five heights (red dots) and the line fitted through them (red): where the middle of the counter is at each height, so where the marks would go if they followed the counter. At the height of each of the font's own marks (black): how far the counter's line is from the slant line (counter), and where the mark is (mark), per 1000 em; negative is left.\par\medskip" +
             _lean_panel(reg, "regular", "Libertinus regular: the humanist stress tilts the counter; no font leans roman marks.") + r"\hfill" +
             _lean_panel(ita, "italic", "Libertinus italic (marks: the designer's).") + r"\hfill" +
             _lean_panel(stix, "italic", "STIX Two Text italic: leans its marks, less than its counter.") + r"\hfill" +
             _lean_panel(noto, "italic", "Noto Serif italic: no lean.") + r"\par\medskip")
    L.append(r"\begin{minipage}[t]{0.5\textwidth}\vspace{0pt}" + _chart(pts) + r"\end{minipage}\hfill\begin{minipage}[t]{0.45\textwidth}\vspace{0pt}\small")
    L.append(_T(r"""\hd{Parting} is how much further left the above mark is than the below mark on o (per 1000 em). Predicted: the counter's line, carried from the macron's height to the circumflex's. Observed: where the font puts its marks.

{\scriptsize\begin{tabular}{@{}r l r r@{}}\toprule
 & & counter & marks \\ \midrule
<<rows>>
\bottomrule\end{tabular}}

The counters tilt enough to predict a parting of tens of units, in roman (the humanist stress) as much as in italic; the marks part by 0 in every comparison roman and by 0--25 in the italics (Junicode's, the other way, is its steep slant). No font follows its counter; two italics lean a little (STIX, Pagella), the rest not at all, and Libertinus's designer marks are inconsistent (+10 in regular, −10 in italic). A lean is useful only if the marks are meant to follow the counter; the fonts show they follow the slant. So: no lean.""", rows=part_rows))
    L.append(r"\end{minipage}")

    # the reconstructed bowl
    L.append(r"\clearpage\section*{Reconstructing the bowl}")
    L.append(r"For a closed letter whose bowl is not o's, its own bowl can be reconstructed: an ellipse (orange) fitted to the letter's outer arc, the stem left out (orange dots: the points fitted). Lines: the ink centroid (bold), the centre of the fitted bowl (bowl), halfway from it (half-bowl), o's middle (o) and the counter axis (axis), each labelled with its difference from the ink centroid. The fitted bowl is narrower than o (light blue): the stem stands inside the circle its arc implies, so the bowl's centre lies away from the stem, and marks centred on it look pushed off the stem; the ink centroid counts the stem as ink and sits toward it. In red: the font's own marks (Noto), or the patch's now (Libertinus).\par\medskip")
    for font, st, ch, who in ((noto, "italic", "b", "Noto italic"), (noto, "italic", "p", "Noto italic"),
                              (ita, "italic", "b", "Libertinus italic"), (ita, "italic", "d", "Libertinus italic"),
                              (ita, "italic", "q", "Libertinus italic"), (reg, "regular", "b", "Libertinus regular")):
        side, M, mis, X = _models(font, ch)
        r = M["ink centroid"]
        lines = [(r, r"\textbf{ink}", "rec,line width=0.9pt")]
        for k, short, sty in (("bowl ellipse", "bowl", "orange!90!black"), ("halfway from bowl ellipse", "half-bowl", "orange!90!black,densely dashed"),
                              ("o's middle", "o", "rec,densely dashed"), ("counter axis", "axis", "red!70!black")):
            if M[k] is not None:
                lines.append((M[k], f"{short} {_off(M[k], r)}", sty))
        cls = (2,) if ch in "bd" else (0,)
        own = _landing(font, _geo(font, st, ch)["g"], font.getBestCmap()[PROBE[cls[0]]], _frame(font)[0], _frame(font)[1])
        L.append(_figure(font, st, ch, lines, cls, f"{who} {ch}, mismatch {mis:.2f}; marks {_off(own, r)}", width="0.16", bowl=True))
    L.append(r"\par")

    # Noto
    L.append(r"\clearpage\section*{How it works: Noto Serif}")
    L.append(r"Each letter in black over a copy of its o (light blue), across the slant in italic. The recommended line in bold (ink centroid for a closed letter, halfway for an open one); the others labelled with their difference from it (negative: left): halfway, bbox (or tight lane) middle, counter axis, round rule. In red, Noto's own marks where its GPOS puts them; under each letter, their difference from the recommended line. Noto Serif Italic has Libertinus italic's slant (12°).\par\medskip")
    for st, key in (("regular", "roman"), ("italic", "italic")):
        f = cfonts[("Noto Serif", key)]
        for ch in "ocebdpq":
            lines, r = _lines(f, st, ch)
            G = _geo(f, st, ch)
            cls = SIDES[ch]
            own = [_landing(f, G["g"], G["cmap"][PROBE[c]], G["t"], G["ym"]) for c in cls]
            L.append(_figure(f, st, ch, lines, cls, f"Noto {'italic ' if st == 'italic' else ''}" + " / ".join(_off(x, r) for x in own if x is not None)))
        L.append(r"\par\medskip")

    # Libertinus regular and italic
    for st in ("regular", "italic"):
        font = lib[st]
        L.append(rf"\clearpage\section*{{Libertinus {LABEL[st].lower()}}}")
        L.append(r"The same construction on the patched font, the patch's marks (the rule) in red. Then each letter with a circumflex and a macron below centred on the recommendation (bold) and on its rivals, at the patch's heights, labelled with the difference from the recommendation: halfway (closed letters), the round rule (with its lean above, in italic), the counter axis, the hull centroid (open letters), the metric candidate (in italic the tight lane), the designer's anchors (original font) and the designer's precomposed letters.\par\medskip")
        for ch in "ocebdpq":
            lines, r = _lines(font, st, ch)
            cls = SIDES[ch]
            now = [_now(font, st, ch, c) for c in cls]
            L.append(_figure(font, st, ch, lines, cls, "patch " + " / ".join(_off(x, r) for x in now)))
        L.append(r"\par\medskip")
        for ch in "cebdpq":
            L += _composites(font, st, ch, orig[st])

    # four styles
    L.append(r"\clearpage\section*{Libertinus: anchor X in the four styles}")
    L.append(r"The rule's base anchor X in the patched fonts (stage 7c; the italic letters built on b and d after stage 8), and, for each rival and for the patch itself, where a circumflex above or a macron below lands relative to the rule, per font unit (negative: left). The patch column checks the patch (0 everywhere); designer is the original font's own anchor. b and d take the rule's X above too (the ascender side), carried at the slant; p q below keep their own decisions. The bowl mismatch (o's half vs the letter's ink there) is for reference; the rule does not depend on it.\par")
    L.append(r"{\small\begin{longtable}{@{}l l l l r r r r r r r l@{}}\toprule")
    L.append(r"style & letter & method & side & mismatch & anchor X & patch & designer & round rule & halfway & counter axis & owner \\ \midrule \endhead")
    for st in STYLES:
        font = lib[st]
        cm = font.getBestCmap()
        own = _owners(st)
        t, ym, _, _ = _frame(font)
        targets = dict(rule_targets(font, st))
        targets.update(rule_targets(font, st, derived=True))
        first = True
        for cp, (target, method, classes) in targets.items():
            if isinstance(target, dict):  # the round capitals (peak rule): round_capitals_test_sheet
                continue
            ch = chr(cp)
            g = cm[cp]
            side, M, mis, _ = _models(font, ch)
            for cls in classes:
                att = _attachment(font, g, cm[PROBE[cls]])
                land = _landing(font, g, cm[PROBE[cls]], t, ym)
                if att is None or land is None:
                    continue
                d = lambda v: "–" if v is None else _off(v, target)
                dz = _landing(orig[st], g, orig[st].getBestCmap()[PROBE[cls]], t, ym) if g in orig[st].getGlyphOrder() else None
                rr = _round_target(font, st, ch, cls)[0] if ch in SIDES or ch in "bd" else None
                hw = M["halfway"] if ch in CLOSED else None
                ca = M["counter axis"] if ch not in OPEN and ch != "o" else None
                L.append(rf"{LABEL[st] if first else ''} & {ch} & {method} & {'above' if cls == 0 else 'below'} & "
                         rf"{'–' if ch == 'o' else f'{mis:.2f}'} & \textbf{{{att[0].XCoordinate}}} & {d(land)} & {d(dz)} & "
                         rf"{d(rr)} & {d(hw)} & {d(ca)} & {own.get(g, {}).get(str(cls), '')} \\")
                first = False
        L.append(r"\midrule")
    L.append(r"\bottomrule\end{longtable}}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
