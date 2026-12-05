# round_rule_sheet.py
"""
Test sheet for the round rule (the above and below anchors of letters drawn from o's bowl):
tex/round_rule_test_sheet.tex, run by run_round_rule_sheet.py after run_patch_font.py. It replaces
the c, e, o sheet and its consequences sheet (2026-12-04).

The round rule, for a letter drawn from o's bowl:
    o       above and below at its bbox middle (o's counter axis, within a unit or two);
    others  o is placed against the side of the letter that is o's bowl (the side where o's outline,
            aligned edge to edge, covers more of the letter's ink): the anchor is at that o's middle,
            moved SHIFT toward that side if the letter is open (OPEN: c, e and their turned forms).
            So c, e take left edge + half o's width - SHIFT; ɔ ə ǝ ɘ right edge - half o's width + SHIFT.
    italics the same, measured across the slant (de-slanted at y = x-height / 2) and carried at the
            slant; above marks LEAN further left.
Decided for c, e, o on 2026-12-04; tested here on the turned round letters and on the a-like letters
(a bowl and a stem; possibly round, not yet decided).

Compared with: the counter axis (midway between the centres of the first and last stroke, median over
the bowl's middle, y = 0.28..0.74 x-height; none where fewer than 40% of those heights cross two
strokes), the metric candidate (get_anchor_candidate, as stage 6), the extreme points (the outline's top and
bottom arc extrema: on-curve points with a horizontal tangent between two curves with handles of at least
MIN_HANDLE, so not a serif or corner; the bowl's, never a stem's), the counter extremes (the same on the
inside of the top and bottom strokes), their mean, and the precomposed glyphs.
Marks are measured as the mark-axis rule measures them: the middle of the de-slanted ink bounds.
A rule's target is where a symmetric mark lands (circumflex U+0302 above, macron below U+0331
below); the anchor moves by (target - where it lands now). Y is the patch's throughout.
Fonts: fonts/*-patch-round.otf, *-patch-roundca.otf (counter axis), *-patch-roundcand.otf (metric candidate),
*-patch-roundext.otf (extreme points), *-patch-roundextin.otf (counter extremes), *-patch-roundextmean.otf
(their mean).
"""

import json
import math
import re
import statistics
import unicodedata as ud
from pathlib import Path

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op

from .font_context import FONTS
from .font_naming import save_renamed
from .fontmetrics_extractor import get_glyph_bbox
from .fontmetrics_helpers import SLOPE, get_anchor_candidate

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
ITALIC = ("italic", "semibold_italic")
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "Semibold italic"}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
GROUPS = [("Round letters (decided 2026-12-04)", "oce"),
          ("Turned round letters", "ɔəǝɘ"),
          ("Possibly round: the a-like letters (a bowl and a stem; not yet decided)", "ɑꭤɒ")]
OPEN = set("ceɔəǝɘ")
SHIFT = 10
LEAN = 13
PROBE = {0: 0x0302, 2: 0x0331}
MARKS = {0: [0x0302, 0x0304, 0x0306, 0x0308, 0x030C, 0x0303, 0x0301, 0x0300, 0x0307],
         2: [0x0331, 0x032D, 0x0325, 0x0330, 0x0324, 0x032E, 0x0323, 0x032C, 0x032F]}
APOSTROPHE = set("ďľťĽ")
VARIANTS = {"round": "round", "ca": "roundca", "cand": "roundcand",
            "ext": "roundext", "extin": "roundextin", "extmean": "roundextmean"}
MIN_HANDLE = 10
OUT = Path("tex/round_rule_test_sheet.tex")
# Measured 2026-12-04 on the comparison fonts (roman), as on this sheet: where a symmetric mark lands
# relative to o's centre carried to the letter's left edge (above/below); Brill from precomposed glyphs.
COMPARISON = [("Gentium Plus", "10/10", "−12/−12", "−3/−7"), ("TeX Gyre Pagella", "6/6", "−13/−13", "−5/−5"),
              ("STIX Two", "4/4", "−15/−7", "−15/−15"), ("Noto Serif", "1/0", "−9/−22", "−10/−10"),
              ("Junicode", "−3/−3", "−3/−33", "−19/−42"), ("Brill", "0/0", "+3", "−6/−6")]


# ---------------------------------------------------------------- geometry

def _path(gs, g, matrix=(1, 0, 0, 1, 0, 0)):
    p = SkPath()
    gs[g].draw(TransformPen(p.getPen(glyphSet=gs), matrix))
    return p


def _cut(p, y0, y1):
    r = SkPath(); pen = r.getPen()
    pen.moveTo((-9999, y0)); pen.lineTo((9999, y0)); pen.lineTo((9999, y1)); pen.lineTo((-9999, y1)); pen.closePath()
    return op(p, r, PathOp.INTERSECTION)


def _area(p):
    a = AreaPen(); p.draw(a)
    return abs(a.value)


def _shear(st, font):
    t, ym = SLOPE[st], font["OS/2"].sxHeight / 2
    return t, ym, (1, 0, -t, 1, t * ym, 0)


def _deslanted_mid(p, t, ym):
    q = SkPath()
    p.draw(TransformPen(q.getPen(), (1, 0, -t, 1, t * ym, 0)))
    b = q.bounds
    return (b[0] + b[2]) / 2


def _mark_base(font):
    gpos = font["GPOS"].table
    idx = sorted({i for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == "mark" for i in fr.Feature.LookupListIndex})
    return [st for i in idx for st in (getattr(s, "ExtSubTable", s) for s in gpos.LookupList.Lookup[i].SubTable)
            if type(st).__name__ == "MarkBasePos"]


def _attachment(font, base, mark):
    """(base anchor, mark anchor xy) of the last subtable attaching mark to base (HarfBuzz: the last wins)."""
    res = None
    for st in _mark_base(font):
        mc, bc = st.MarkCoverage.glyphs, st.BaseCoverage.glyphs
        if mark in mc and base in bc:
            mr = st.MarkArray.MarkRecord[mc.index(mark)]
            ba = st.BaseArray.BaseRecord[bc.index(base)].BaseAnchor[mr.Class]
            if ba is not None:
                res = (ba, (mr.MarkAnchor.XCoordinate, mr.MarkAnchor.YCoordinate))
    return res


def _landing(font, base, mark, t, ym):
    att = _attachment(font, base, mark)
    if att is None:
        return None
    ba, (mx, my) = att
    return _deslanted_mid(_path(font.getGlyphSet(), mark, (1, 0, 0, 1, ba.XCoordinate - mx, ba.YCoordinate - my)), t, ym)


def _accent(gs, pre, base_bounds, above, t, ym):
    p = _path(gs, pre)
    a = _cut(p, base_bounds[3] + 5, 9999) if above else _cut(p, -9999, base_bounds[1] - 5)
    return _deslanted_mid(a, t, ym) if a.contours else None


def _bowl_side(gs, g, o_path, shear):
    """'left' or 'right': the side where o, aligned edge to edge, covers more of the letter's ink; None for o."""
    p = _path(gs, g, shear)
    b, ob = p.bounds, o_path.bounds
    cover = {}
    for side, dx in (("left", b[0] - ob[0]), ("right", b[2] - ob[2])):
        moved = SkPath()
        o_path.draw(TransformPen(moved.getPen(), (1, 0, 0, 1, dx, 0)))
        cover[side] = _area(op(p, moved, PathOp.INTERSECTION))
    return max(cover, key=cover.get)


def _counter_axis(p, xh, lo=0.28, hi=0.74):
    """Median over y of the midpoint between the centres of the first and last stroke (de-slanted path p);
    None where fewer than 40% of the heights cross two strokes."""
    ys = [lo * xh + i * (hi - lo) * xh / 20 for i in range(21)]
    mids = []
    for y in ys:
        iv = sorted(c.bounds for c in _cut(p, y, y + 1).contours)
        if len(iv) >= 2:
            mids.append(((iv[0][0] + iv[0][2]) / 2 + (iv[-1][0] + iv[-1][2]) / 2) / 2)
    return statistics.median(mids) if len(mids) >= 0.4 * len(ys) else None


# ---------------------------------------------------------------- targets and fonts

def _round_target(font, st, ch, cls):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, shear = _shear(st, font)
    o = _path(gs, cmap[0x6F], shear)
    oh = (o.bounds[2] - o.bounds[0]) / 2
    b = _path(gs, cmap[ord(ch)], shear).bounds
    lean = LEAN if st in ITALIC and cls == 0 else 0
    if ch == "o":
        return (b[0] + b[2]) / 2 - lean, None
    side = _bowl_side(gs, cmap[ord(ch)], o, shear)
    s = SHIFT if ch in OPEN else 0
    x = b[0] + oh - s if side == "left" else b[2] - oh + s
    return x - lean, side


def _ca_target(font, st, ch):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, shear = _shear(st, font)
    return _counter_axis(_path(gs, cmap[ord(ch)], shear), font["OS/2"].sxHeight)


def _candidate_x(font, st, ch, cls, y_now):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    g = cmap[ord(ch)]
    metrics = {"codepoint": {ord(ch): {"bbox": list(get_glyph_bbox(gs, g)), "width": font["hmtx"][g][0]}}}
    cand = get_anchor_candidate(st, metrics, ord(ch), str(cls))
    if cand is None:
        return None
    x, y, _ = cand
    return round(x + (y_now - y) * SLOPE[st])


# ---------------------------------------------------------------- extreme points

def _smooth_extrema(gs, g, xh):
    """On-curve points with a horizontal tangent between two curves whose handles are at least MIN_HANDLE
    long (the extremum of an arc, not a serif or corner), in the x-height body: (x, y, 'max' | 'min')."""
    r = RecordingPen()
    gs[g].draw(r)
    out, contour, start = [], [], None

    def flush():
        n = len(contour)
        for i, (kind, pts) in enumerate(contour):
            nk, npts = contour[(i + 1) % n]
            if kind != "curveTo" or nk != "curveTo":
                continue
            p, c_in, c_out = pts[2], pts[1], npts[0]
            if abs(c_in[1] - p[1]) > 1 or abs(c_out[1] - p[1]) > 1:
                continue
            if abs(p[0] - c_in[0]) < MIN_HANDLE or abs(c_out[0] - p[0]) < MIN_HANDLE or not -40 < p[1] < xh + 40:
                continue
            prev_on, next_on = contour[i - 1][1][-1], npts[-1]
            if prev_on[1] < p[1] and next_on[1] < p[1]:
                out.append((p[0], p[1], "max"))
            elif prev_on[1] > p[1] and next_on[1] > p[1]:
                out.append((p[0], p[1], "min"))

    for opname, args in r.value:
        if opname == "moveTo":
            contour, start = [], args[0]
        elif opname in ("lineTo", "curveTo", "qCurveTo"):
            contour.append((opname, args))
        elif opname in ("closePath", "endPath"):
            if contour and contour[-1][1][-1] != start:
                contour.append(("lineTo", (start,)))
            flush()
            contour = []
    return out


def _inside(gs, g, x, y):
    pen = PointInsidePen(gs, (x, y))
    gs[g].draw(pen)
    return pen.getResult()


def _extremes(font, st, ch, tol=8):
    """{0: (outer, inner), 2: (outer, inner)}: (de-slanted x, y) of the bowl's top (0) and bottom (2) arc
    extrema, or None. outer: on the outline's top (bottom); inner: on the inside of the top (bottom) stroke,
    ink just beyond it and none just inside. Only points within half of o's half width of the bowl's middle
    (so never a stem's top or foot); of those within tol of the extreme height, the one nearest the middle."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, D = _shear(st, font)
    xh = font["OS/2"].sxHeight
    ob = _path(gs, cmap[0x6F], D).bounds
    oh = (ob[2] - ob[0]) / 2
    g = cmap[ord(ch)]
    b = _path(gs, g, D).bounds
    if ch == "o":
        xo = (b[0] + b[2]) / 2
    else:
        side = _bowl_side(gs, g, _path(gs, cmap[0x6F], D), D)
        xo = b[0] + oh if side == "left" else b[2] - oh
    ds = lambda e: e[0] - t * (e[1] - ym)
    ex = [e for e in _smooth_extrema(gs, g, xh) if abs(ds(e) - xo) <= oh / 2]

    def pick(c, sgn):
        if not c:
            return None
        lim = max(sgn * e[1] for e in c)
        return min((e for e in c if sgn * e[1] >= lim - tol), key=lambda e: abs(ds(e) - xo))

    res = {}
    for cls, kind, sgn in ((0, "max", 1), (2, "min", -1)):
        outer = pick([e for e in ex if e[2] == kind], sgn)
        inner = pick([e for e in ex if e[2] == kind and outer and sgn * e[1] < sgn * outer[1] - 10
                      and _inside(gs, g, e[0], e[1] + 3 * sgn) and not _inside(gs, g, e[0], e[1] - 3 * sgn)], sgn)
        res[cls] = tuple(None if e is None else (ds(e), e[1]) for e in (outer, inner))
    return res


def _ext_target(font, st, ch, cls, variant):
    """De-slanted target x of variant ext (outer extreme point), extin (counter extreme) or extmean."""
    outer, inner = _extremes(font, st, ch)[cls]
    if variant == "ext":
        return outer and outer[0]
    if variant == "extin":
        return inner and inner[0]
    return (outer[0] + inner[0]) / 2 if outer and inner else None


def _build(st, variant):
    """A copy of the patched font with the sheet letters' anchors set by one rule; {(ch, cls): new X or None}."""
    font = TTFont(str(FONTS[st + "_patch"]["path"]))
    cmap = font.getBestCmap()
    t, ym, _ = _shear(st, font)
    out = {}
    for _, letters in GROUPS:
        for ch in letters:
            if ord(ch) not in cmap:
                continue
            for cls in (0, 2):
                g, m = cmap[ord(ch)], cmap[PROBE[cls]]
                att = _attachment(font, g, m)
                if att is None:
                    continue
                ba = att[0]
                if variant == "cand":
                    x = _candidate_x(font, st, ch, cls, ba.YCoordinate)
                    if x is not None:
                        ba.XCoordinate = x
                    out[(ch, cls)] = x
                    continue
                if variant == "round":
                    target = _round_target(font, st, ch, cls)[0]
                elif variant == "ca":
                    target = _ca_target(font, st, ch)
                else:
                    target = _ext_target(font, st, ch, cls, variant)
                if target is None:
                    out[(ch, cls)] = None
                    continue
                ba.XCoordinate = round(ba.XCoordinate + target - _landing(font, g, m, t, ym))
                out[(ch, cls)] = ba.XCoordinate
    return font, out


# ---------------------------------------------------------------- what the patch is and why

def uname(ch):
    n = ud.name(ch).lower()
    for pre in ("latin small letter ", "latin letter "):
        n = n.removeprefix(pre)
    return f"U+{ord(ch):04X} {n}"


def _owners(st):
    return json.load(open(f"data/anchor_provenance/{st}.json"))


def _curated_comment(st, cp, cls):
    lines = Path(f"data/fontanchors_human/{st}.py").read_text(encoding="utf-8").splitlines()
    key = re.compile(rf"^\s*0x{cp:04X}\s*:", re.I)
    for i, line in enumerate(lines):
        if not key.match(line):
            continue
        texts = []
        for j, line2 in enumerate(lines[i:i + 12]):
            if j and re.match(r"^\s*0x[0-9A-F]+\s*:", line2, re.I):
                break
            if "#" in line2:
                texts.append(line2.split("#", 1)[1].strip())
            if re.match(rf"^\s*{cls}\s*:", line2):
                break
        return " ".join(texts)
    return ""


def _tex(s):
    return s.replace("_", r"\_").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")


def _why(st, glyph, ch, cls, owner):
    from .font_patching_deleteanchors import load_deletions, load_keeps
    keep = load_keeps(st).get((glyph, cls))
    dele = load_deletions(st).get((glyph, cls))
    if owner == "curated":
        c = _curated_comment(st, ord(ch), cls)
        return "curated: " + (c[:160] + "…" if len(c) > 160 else c)
    if keep:
        return f"designer, kept: {keep[1]}"
    if dele:
        return f"designer deleted ({dele[1]}), so {owner}"
    if not owner:
        return "no anchor"
    return {"designer": "designer, not reviewed", "normalized": "designer, Y snapped, not reviewed",
            "heuristic": "metric candidate (no designer anchor)"}.get(owner, owner)


# ---------------------------------------------------------------- evidence

def _anchor_x(font, ch, cls):
    cmap = font.getBestCmap()
    att = _attachment(font, cmap[ord(ch)], cmap[PROBE[cls]])
    return att[0].XCoordinate if att else None


def _pre(ch, m):
    n = ud.normalize("NFC", ch + chr(m))
    return n if len(n) == 1 and n not in APOSTROPHE else None


def _pre_offset(font, st, ch, cls):
    """Median over the marks with a precomposed glyph of (composed - precomposed), de-slanted; (value, n)."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, _ = _shear(st, font)
    raw = _path(gs, cmap[ord(ch)]).bounds
    ds = []
    for m in MARKS[cls]:
        n = _pre(ch, m)
        if n is None or ord(n) not in cmap or m not in cmap:
            continue
        a = _accent(gs, cmap[ord(n)], raw, cls == 0, t, ym)
        c = _landing(font, cmap[ord(ch)], cmap[m], t, ym)
        if a is not None and c is not None:
            ds.append(c - a)
    return (statistics.median(ds), len(ds)) if ds else (None, 0)


def _o_facts(font, st):
    """o's counter axis minus its bbox middle; the counter's lean (upper half minus lower half)."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, shear = _shear(st, font)
    p, xh = _path(gs, cmap[0x6F], shear), font["OS/2"].sxHeight
    b = p.bounds
    ca = _counter_axis(p, xh)
    up, lo = _counter_axis(p, xh, .60, .85), _counter_axis(p, xh, .15, .40)
    return ca - (b[0] + b[2]) / 2, up - lo


# ---------------------------------------------------------------- the diagram

class _TikzPen(BasePen):
    """Outline -> a TikZ path (cubic, as CFF)."""
    def __init__(self, gs=None):
        super().__init__(gs)
        self.parts = []

    def _moveTo(self, p):
        self.parts.append(f"({p[0]:.1f},{p[1]:.1f})")

    def _lineTo(self, p):
        self.parts.append(f"-- ({p[0]:.1f},{p[1]:.1f})")

    def _curveToOne(self, a, b, c):
        self.parts.append(f".. controls ({a[0]:.1f},{a[1]:.1f}) and ({b[0]:.1f},{b[1]:.1f}) .. ({c[0]:.1f},{c[1]:.1f})")

    def _closePath(self):
        self.parts.append("-- cycle")

    _endPath = _closePath


def _tikz_outline(gs, g, matrices):
    """TikZ path of glyph g; matrices applied first to last."""
    pen = _TikzPen(gs)
    tp = pen
    for m in reversed(matrices):
        tp = TransformPen(tp, m)
    gs[g].draw(tp)
    return " ".join(pen.parts)


DSCALE = "x=0.0046cm,y=0.0046cm"


def _geo(font, st, ch):
    """The round rule's construction for ch, in the de-slanted frame (sheared upright about y = x-height/2)."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, D = _shear(st, font)
    o = _path(gs, cmap[0x6F], D)
    ob = o.bounds
    oh = (ob[2] - ob[0]) / 2
    g = cmap[ord(ch)]
    b = _path(gs, g, D).bounds
    side = None if ch == "o" else _bowl_side(gs, g, o, D)
    dx = b[0] - ob[0] if side != "right" else b[2] - ob[2]
    xo = (b[0] + b[2]) / 2 if side is None else b[0] + oh if side == "left" else b[2] - oh
    s = SHIFT if ch in OPEN else 0
    xr = xo - s if side == "left" else xo + s
    return dict(gs=gs, cmap=cmap, t=t, ym=ym, D=D, S=(1, 0, t, 1, -t * ym, 0), g=g, b=b, dx=dx,
                xo=xo, xr=xr, xm=(b[0] + b[2]) / 2, side=side, xh=font["OS/2"].sxHeight)


def _bbox_path(xc, y0, y1):
    return rf"\path ({xc:.1f},{y0}) ({xc:.1f},{y1});"


Y0, Y1 = -220, 740  # vertical extent of every picture (font units), so that pictures in a row line up


def _construction(font, st, ch, lines, caption, width="0.24", dots=()):
    """ch as drawn, with a copy of o against its bowl side (in italic: set against it upright, sheared back)
    and vertical lines (de-slanted x, label, style), carried at the slant in italic."""
    G = _geo(font, st, ch)
    t, ym = G["t"], G["ym"]
    P = lambda x, y: (x + t * (y - ym), y)
    ghost = [G["D"], (1, 0, 0, 1, G["dx"], 0), G["S"]]
    L = [rf"\begin{{tikzpicture}}[{DSCALE}]"]
    L.append(rf"\fill[rec!13] {_tikz_outline(G['gs'], G['cmap'][0x6F], ghost)};")
    L.append(rf"\fill[black] {_tikz_outline(G['gs'], G['g'], [])};")
    L.append(rf"\draw[rec,densely dashed,line width=0.5pt] {_tikz_outline(G['gs'], G['cmap'][0x6F], ghost)};")
    if t:
        lo, hi = min(G["b"][0], G["b"][0] + G["dx"]) - 60, G["b"][2] + 60
        L.append(rf"\draw[dim,dotted,thick] ({lo:.1f},{ym}) -- ({hi:.1f},{ym}) node[right,font=\scriptsize,inner sep=1pt] {{pivot}};")
    order = sorted(x for x, _, _ in lines)
    y0, y1 = -150, G["xh"] + 230
    for x, label, style in lines:
        (a, ya), (c, yc) = P(x, y0), P(x, y1)
        L.append(rf"\draw[{style}] ({a:.1f},{ya}) -- ({c:.1f},{yc});")
        if x == order[0] and len(order) > 1:
            anchor, yl = "south east", yc
        elif x == order[-1] and len(order) > 1:
            anchor, yl = "south west", yc
        else:
            anchor, yl = "south", yc + 70
            L.append(rf"\draw[{style}] ({c:.1f},{yc}) -- ({c:.1f},{yl});")
        L.append(rf"\node[anchor={anchor},font=\scriptsize,inner sep=1pt,align=center] at ({c:.1f},{yl}) {{{label}}};")
    for x, y, filled in dots:
        L.append(rf"\filldraw[draw=rec,fill={'rec' if filled else 'white'},line width=0.6pt] ({P(x, y)[0]:.1f},{y}) circle (11);")
    L.append(_bbox_path(G["xo"], Y0 - 60, Y1))
    L.append(r"\end{tikzpicture}")
    return (rf"\begin{{minipage}}[t]{{{width}\textwidth}}\centering " + "\n".join(L)
            + rf"\par\smallskip\parbox{{0.97\linewidth}}{{\scriptsize {caption}}}\end{{minipage}}")


def _composite(font, st, ch, targets, label, pre=None, width="0.105"):
    """ch as drawn with a circumflex above and a macron below, each mark's de-slanted ink middle at
    targets[cls] (None: no mark); Y as the patch has it. pre: draw this precomposed letter instead."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    t, ym, D = _shear(st, font)
    g = cmap[ord(ch)]
    L = [rf"\begin{{tikzpicture}}[{DSCALE}]"]
    if pre:
        L.append(rf"\fill[black] {_tikz_outline(gs, cmap[ord(pre)], [])};")
    else:
        L.append(rf"\fill[black] {_tikz_outline(gs, g, [])};")
        for cls, x in targets.items():
            att = _attachment(font, g, cmap[PROBE[cls]])
            if x is None or att is None:
                continue
            ba, (mx, my) = att
            m = (1, 0, 0, 1, ba.XCoordinate - mx, ba.YCoordinate - my)
            now = _deslanted_mid(_path(gs, cmap[PROBE[cls]], m), t, ym)
            m = (1, 0, 0, 1, m[4] + x - now, m[5])
            L.append(rf"\fill[black] {_tikz_outline(gs, cmap[PROBE[cls]], [m])};")
    b = _path(gs, g).bounds
    L.append(_bbox_path((b[0] + b[2]) / 2, Y0, Y1))
    L.append(r"\end{tikzpicture}")
    return (rf"\begin{{minipage}}[t]{{{width}\textwidth}}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.97\linewidth}}{{\centering\scriptsize {label}}}\end{{minipage}}")


def _off(x, ref):
    v = round(x - ref)
    return "0" if v == 0 else f"{v:+d}".replace("-", "−")


def _now(font, st, ch, cls):
    cmap = font.getBestCmap()
    t, ym, _ = _shear(st, font)
    return _landing(font, cmap[ord(ch)], cmap[PROBE[cls]], t, ym)


def _counter_line(font, st):
    """o's counter axis as a line x = mx + k (y - my), de-slanted frame, fitted to the counter's middle in
    five bands of the x-height; also the points."""
    G = _geo(font, st, "o")
    p = _path(G["gs"], G["cmap"][0x6F], G["D"])
    xh = G["xh"]
    pts = [((lo + hi) / 2 * xh, _counter_axis(p, xh, lo, hi))
           for lo, hi in ((0.15, 0.30), (0.30, 0.45), (0.45, 0.60), (0.60, 0.75), (0.75, 0.88))]
    my = statistics.mean(y for y, _ in pts)
    mx = statistics.mean(x for _, x in pts)
    k = sum((y - my) * (x - mx) for y, x in pts) / sum((y - my) ** 2 for y, _ in pts)
    return mx, my, k, pts


def _mark_mid_y(font, ch, cls):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    ba, (mx, my) = _attachment(font, cmap[ord(ch)], cmap[PROBE[cls]])
    mb = _path(gs, cmap[PROBE[cls]]).bounds
    return (mb[1] + mb[3]) / 2 - my + ba.YCoordinate


def _lean_panel(font, st, caption):
    """Italic o: the slant line through its centre vs its counter's own axis, carried to the marks' heights."""
    G = _geo(font, st, "o")
    t, ym = G["t"], G["ym"]
    P = lambda x, y: x + t * (y - ym)
    mx, my, k, pts = _counter_line(font, st)
    ya, yb = _mark_mid_y(font, "o", 0), _mark_mid_y(font, "o", 2)
    axis = lambda y: mx + k * (y - my)
    L = [rf"\begin{{tikzpicture}}[{DSCALE}]"]
    L.append(rf"\fill[black!25] {_tikz_outline(G['gs'], G['g'], [])};")
    y0, y1 = -170, G["xh"] + 230
    L.append(rf"\draw[rec] ({P(G['xo'], y0):.1f},{y0}) -- ({P(G['xo'], y1):.1f},{y1});")
    L.append(rf"\draw[red!70!black] ({P(axis(y0), y0):.1f},{y0}) -- ({P(axis(y1), y1):.1f},{y1});")
    for y, x in pts:
        L.append(rf"\fill[red!70!black] ({P(x, y):.1f},{y:.1f}) circle (9);")
    for y, name in ((ya, "above"), (yb, "below")):
        a, c = P(G["xo"], y), P(axis(y), y)
        d = axis(y) - G["xo"]
        L.append(rf"\draw[densely dotted] ({min(a, c) - 70:.1f},{y:.1f}) -- ({max(a, c) + 70:.1f},{y:.1f});")
        L.append(rf"\node[anchor=west,font=\scriptsize,inner sep=2pt] at ({max(a, c) + 70:.1f},{y:.1f}) {{{name}: {_off(d, 0)}}};")
    L.append(_bbox_path(G["xo"], Y0 - 60, Y1))
    L.append(r"\end{tikzpicture}")
    return (r"\begin{minipage}[t]{0.27\textwidth}\centering " + "\n".join(L)
            + rf"\par\smallskip\parbox{{0.97\linewidth}}{{\scriptsize {caption}}}\end{{minipage}}")


def _pair(a, b, ref):
    """'x' if a and b round to the same offset, else 'a / b' (above / below); ref: a number, or (above, below)."""
    ra, rb = ref if isinstance(ref, tuple) else (ref, ref)
    if a is None and b is None:
        return "none"
    fa = "–" if a is None else _off(a, ra)
    fb = "–" if b is None else _off(b, rb)
    return fa if fa == fb else f"{fa} / {fb}"


def _ext_cands(font, st, ch, ref):
    """Composites' (targets, label) for the extreme points, the counter extremes and their mean."""
    E = _extremes(font, st, ch)
    out = []
    for i, name in ((0, "extreme points"), (1, "counter extremes")):
        tg = {cls: (E[cls][i] and E[cls][i][0]) for cls in (0, 2)}
        out.append((tg, f"{name}\\\\ {_pair(tg[0], tg[2], ref)}"))
    tg = {cls: ((E[cls][0][0] + E[cls][1][0]) / 2 if E[cls][0] and E[cls][1] else None) for cls in (0, 2)}
    out.append((tg, f"mean of the two\\\\ {_pair(tg[0], tg[2], ref)}"))
    return out


def _ext_dots(font, st, ch):
    E = _extremes(font, st, ch)
    return [(e[0], e[1], i == 0) for cls in (0, 2) for i, e in enumerate(E[cls]) if e]


def _diagram(fonts):
    reg, it = fonts[("regular", "patch")], fonts[("italic", "patch")]
    o = _geo(reg, "regular", "o")
    ext = {ch: _extremes(reg, "regular", ch) for ch in "ce"}
    xoc = {ch: _geo(reg, "regular", ch)["xo"] for ch in "ce"}
    eo = lambda ch, cls, i: _off(ext[ch][cls][i][0], xoc[ch])
    L = [r"\clearpage\section*{How the rule is built}",
         rf"""Left of each row: the letter with a copy of o (light blue, dashed) set against its bowl side, edge to edge, the candidate lines, and the extreme points (blue dots: the outline's; open dots: the counter's). Then the letter with a circumflex and a macron below centred on each candidate, at the patch's heights, and the designer's precomposed letter. Every label has the candidate's name, then its difference from the round rule, the recommendation (in bold): negative is left of it; one number, the same above and below; two, above / below. The first of each row is o, where every candidate but the counter's gives its bbox middle.

\textbf{{\color{{rec}}m.}} The round rule is o's middle moved m toward the bowl; m = {SHIFT} for an open letter, 0 for a closed one. Some compensation is needed for the openness compared with o; m = {SHIFT} is set by eye (2026-12-04). ``Round rule without m'' is o's middle, the rule without that compensation.

\textbf{{\color{{rec}}Extreme points.}} The top and bottom of the bowl's arc: an on-curve point with a horizontal tangent between two curves with handles of at least {MIN_HANDLE}, so never a serif, a corner or a stem; of the points at about the same height, the one nearest o's middle. Relative to o's middle, in regular c the outline's top is {eo('c', 0, 0)}, its bottom {eo('c', 2, 0)}; in e {eo('e', 0, 0)} and {eo('e', 2, 0)}: the outline itself gives about m = {SHIFT}. The counter extremes (the inside of the top and bottom strokes) follow the bowl's humanist stress: in o the counter's top is {_off(_extremes(reg, 'regular', 'o')[0][1][0], o['xo'])} and its bottom {_off(_extremes(reg, 'regular', 'o')[2][1][0], o['xo'])}, the negative slope of its axis, so they tilt the marks (above left, below right) wherever the stroke is thick at the bottom left and top right. The designer's precomposed letters are further toward the bowl (\char"0109\ 26, \char"00EA\ 16--24 in regular), close to the bbox middle.\par\medskip"""]
    for ch, pre in (("c", "ĉ"), ("e", "ê")):
        G = _geo(reg, "regular", ch)
        xo = G["xo"]
        L.append(_construction(reg, "regular", ch,
                               [(G["xm"], f"bbox {_off(G['xm'], G['xr'])}", "dim,densely dashed"),
                                (xo, f"o {_off(xo, G['xr'])}", "rec,densely dashed"),
                                (G["xr"], r"\textbf{round rule}", "rec")],
                               "c: o cut open on the right." if ch == "c" else "e: open below the bar.",
                               width="0.13", dots=_ext_dots(reg, "regular", ch)))
        L.append(_composite(reg, "regular", "o", {0: o["xo"], 2: o["xo"]}, "o: round rule\\\\ (bbox middle)"))
        rr = G["xr"]
        L.append(_composite(reg, "regular", ch, {0: rr, 2: rr}, r"\textbf{round rule}"))
        L.append(_composite(reg, "regular", ch, {0: xo, 2: xo}, f"round rule without m\\\\ {_off(xo, rr)}"))
        L.append(_composite(reg, "regular", ch, {0: G["xm"], 2: G["xm"]}, f"bbox middle\\\\ {_off(G['xm'], rr)}"))
        for tg, lab in _ext_cands(reg, "regular", ch, rr):
            L.append(_composite(reg, "regular", ch, tg, lab))
        raw = _path(G["gs"], G["g"]).bounds
        a = _accent(G["gs"], G["cmap"][ord(pre)], raw, True, 0, 0)
        L.append(_composite(reg, "regular", ch, {}, rf'precomposed \char"{ord(pre):04X}\\ {_off(a, rr)}', pre=pre))
        L.append(r"\par\medskip")

    # where the rule fails
    ep = _extremes(reg, "regular", "p")[0]
    gp, gq = _geo(reg, "regular", "p"), _geo(reg, "regular", "q")
    cap, caq = _ca_target(reg, "regular", "p"), _ca_target(reg, "regular", "q")
    L.append(rf"""\clearpage\section*{{Where the rule fails: a stem}}
p and q are o's bowl and a stem: the copy of o covers 87\% and 91\% of the letter's bowl side, more than in c and e. Above, the round rule (o's middle: p and q are closed, so m = 0) agrees with the patch and with \char"1E57\ (the dot of ṗ is 2 left of the bowl's middle). Below, the mark hangs at the descender, where there is no bowl, only the stem's foot. Under q the rule puts it under the bowl, beside the descender, 140 left of the curated anchor, which centres it on the stem; under p it is 28 right of the bbox middle (the patch's metric candidate), half off the foot serif. The stem has a large optical weight, and the rule has nothing to say about it; so it is kept to letters with no stem (o, c, e and the turned round letters), and the a-like letters (\char"0251\ \char"0252\ \char"AB64) are only tested.

\textbf{{\color{{rec}}Extreme points above p.}} Over the bowl, the extreme point is the bowl's top, never the stem's: ({ep[0][0]:.0f}, {ep[0][1]}), {_off(ep[0][0], gp['xo'])}; the counter's top is ({ep[1][0]:.0f}, {ep[1][1]}), {_off(ep[1][0], gp['xo'])}; their mean {_off((ep[0][0] + ep[1][0]) / 2, gp['xo'])}. p's arch springs from the stem as n's does, so its top is right of the bowl's middle; the counter's top is nearer it.

\textbf{{\color{{rec}}Counter axis.}} The red line: midway between the centres of the stem and of the bowl's far stroke, median over the bowl's middle heights (p {_off(cap, gp['xo'])}, q {_off(caq, gq['xo'])} in regular; semibold p +21, q −18). The stem's centre lies further in than the centre of o's stroke on that side (regular p 18, semibold 42), so the axis is off o's middle, away from the stem. b and d are on their counter axis above and below in all four styles (decided 2026-12-01, \texttt{{tex/bd\_anchor\_test\_sheet.pdf}}), where it is away from the stem too; p and q above have not been compared on it (q above kept 2026-11-18, p above kept in the italics).\par\medskip""")
    for ch in "pq":
        G = _geo(reg, "regular", ch)
        xo = G["xo"]
        ca = _ca_target(reg, "regular", ch)
        L.append(_construction(reg, "regular", ch,
                               [(G["xm"], f"bbox {_off(G['xm'], xo)}", "dim,densely dashed"),
                                (xo, r"\textbf{round rule}", "rec"),
                                (ca, f"axis {_off(ca, xo)}", "red!70!black")],
                               rf"{ch}: closed, so m = 0.", width="0.13", dots=_ext_dots(reg, "regular", ch)))
        nowa, nowb = _now(reg, "regular", ch, 0), _now(reg, "regular", ch, 2)
        own = _owners("regular").get(G["g"], {})
        L.append(_composite(reg, "regular", ch, {0: xo, 2: xo}, r"\textbf{round rule}"))
        for tg, lab in _ext_cands(reg, "regular", ch, xo):
            L.append(_composite(reg, "regular", ch, tg, lab))
        L.append(_composite(reg, "regular", ch, {0: ca, 2: ca}, f"counter axis\\\\ {_off(ca, xo)}"))
        L.append(_composite(reg, "regular", ch, {0: nowa, 2: nowb},
                            f"patch now {_pair(nowa, nowb, xo)}\\\\ ({own.get('0', '')} / {own.get('2', '')})"))
        L.append(_composite(reg, "regular", ch, {0: G["xm"], 2: G["xm"]}, f"bbox middle\\\\ {_off(G['xm'], xo)}"))
        if ch == "p":
            raw = _path(G["gs"], G["g"]).bounds
            a = _accent(G["gs"], G["cmap"][0x1E57], raw, True, 0, 0)
            L.append(_composite(reg, "regular", ch, {}, rf'precomposed \char"1E57\\ {_off(a, xo)}', pre="ṗ"))
        L.append(r"\par\medskip")

    # italic
    G = _geo(it, "italic", "c")
    xo = G["xo"]
    mx, my, k, _ = _counter_line(it, "italic")
    mxs, mys, ks, _ = _counter_line(fonts[("semibold_italic", "patch")], "semibold_italic")
    ang = lambda kk: math.degrees(math.atan(-kk))
    sbi = fonts[("semibold_italic", "patch")]
    gap = lambda font, st, cls: (lambda c, g: c[0] + c[2] * (_mark_mid_y(font, "o", cls) - c[1]) - g["xo"])(
        _counter_line(font, st), _geo(font, st, "o"))
    d_above, d_below = gap(it, "italic", 0), gap(it, "italic", 2)
    ie = {ch: (_extremes(it, "italic", ch), _geo(it, "italic", ch)["xo"]) for ch in "ce"}
    iext = lambda ch, cls: _off(ie[ch][0][cls][0][0], ie[ch][1])
    L.append(rf"""\clearpage\section*{{Italic}}
The rule is the roman one, applied with the slant taken out: the letter is sheared upright about half the x-height (each point moves sideways by its height above that line times tan θ; points at one height move together, so every horizontal distance is kept), the copy of o is set against it there, and the result is sheared back. So in the italic the copy of o is the italic o, fitting the italic c as the roman o fits the roman c, and every line runs at the style's slant (left). The slant itself needs no number; the extreme points are measured the same way, across the slant.

The {LEAN} is not the slant: it is the bowl being drawn more upright than the slant. Fitted through the middle of o's counter at five heights (red dots), the counter's own axis is {ang(k):.1f}° more upright than the italic's 12° (semibold italic {ang(ks):.1f}° than 11.5°). Carried to the marks' heights it is {abs(d_above):.0f} left of the slant line at the circumflex and {abs(d_below):.0f} right at the macron below (semibold italic {abs(gap(sbi, 'semibold_italic', 0)):.0f} and {abs(gap(sbi, 'semibold_italic', 2)):.0f}). The rule moves above marks {LEAN} left, set by eye, close to what the counter's axis gives; below marks stay on the slant line, though the axis would put them about as far right.

In italic the extreme points part (relative to o's middle): c {iext('c', 0)} above, {iext('c', 2)} below; e {iext('e', 0)} and {iext('e', 2)}. The italic e's top is right of o's middle and its bottom far left of it, a tilt its precomposed letters do not have (\char"00EA\ \char"0115\ \char"0113\ about −24 above, \char"1E19\ \char"1E1B\ \char"1EB9\ about −22 below).\par\medskip""")
    L.append(_construction(it, "italic", "c",
                           [(G["xm"], f"bbox {_off(G['xm'], G['xr'])}", "dim,densely dashed"),
                            (xo, f"o {_off(xo, G['xr'])}", "rec,densely dashed"),
                            (G["xr"], r"\textbf{round rule}", "rec")],
                           "c as drawn, the construction carried at the slant; the bbox and o's middle are taken where c is sheared upright.",
                           width="0.24", dots=_ext_dots(it, "italic", "c")))
    L.append(r"\hspace{1cm}")
    L.append(_lean_panel(it, "italic",
                         rf"Italic o: the slant line through its middle (blue) and its counter's axis (red), {ang(k):.1f}° more upright."))
    L.append(r"\par\medskip")
    oi = _geo(it, "italic", "o")
    cand = fonts[("italic", "cand")]
    for ch, pre in (("c", "ĉ"), ("e", "ê")):
        G = _geo(it, "italic", ch)
        xo = G["xo"]
        ca, cb = _now(cand, "italic", ch, 0), _now(cand, "italic", ch, 2)
        raw = _path(G["gs"], G["g"]).bounds
        a = _accent(G["gs"], G["cmap"][ord(pre)], raw, True, G["t"], G["ym"])
        RR = (G["xr"] - LEAN, G["xr"])
        L.append(_composite(it, "italic", "o", {0: oi["xo"] - LEAN, 2: oi["xo"]}, "o: round rule"))
        L.append(_composite(it, "italic", ch, {0: RR[0], 2: RR[1]}, r"\textbf{round rule}"))
        L.append(_composite(it, "italic", ch, {0: xo - LEAN, 2: xo},
                            f"round rule without m\\\\ {_pair(xo - LEAN, xo, RR)}"))
        L.append(_composite(it, "italic", ch, {0: G["xr"], 2: G["xr"]},
                            f"round rule without lean\\\\ {_pair(G['xr'], G['xr'], RR)}"))
        L.append(_composite(it, "italic", ch, {0: ca, 2: cb}, f"metric candidate\\\\ {_pair(ca, cb, RR)}"))
        for tg, lab in _ext_cands(it, "italic", ch, RR):
            L.append(_composite(it, "italic", ch, tg, lab))
        L.append(_composite(it, "italic", ch, {}, rf'precomposed \char"{ord(pre):04X}\\ {_off(a, RR[0])}', pre=pre))
        L.append(r"\par\medskip")
    return L


# ---------------------------------------------------------------- the sheet

def write_round_rule_sheet():
    fonts, xs = {}, {}
    for st in STYLES:
        p = FONTS[st + "_patch"]["path"]
        fonts[(st, "patch")] = TTFont(str(p))
        for v, suffix in VARIANTS.items():
            font, out = _build(st, v)
            path = p.with_name(f"{p.stem}-{suffix}.otf")
            save_renamed(font, path)
            print(f"wrote {path}")
            fonts[(st, v)] = TTFont(str(path))
            xs[(st, v)] = out

    def fam_line(fam, suffix):
        f = {st: FONTS[st + "_patch"]["path"].stem + (f"-{suffix}" if suffix else "") + ".otf" for st in STYLES}
        return (rf"\newfontfamily{fam}[Path=../fonts/, UprightFont={f['regular']}, BoldFont={f['semibold']}, "
                rf"ItalicFont={f['italic']}, BoldItalicFont={f['semibold_italic']}]{{{fam[1:]}}}")

    facts = {st: _o_facts(fonts[(st, "patch")], st) for st in STYLES}
    reg = [ch for _, letters in GROUPS for ch in letters if (ch, 0) in xs[("regular", "ca")]]
    has_ca = " ".join(ch for ch in reg if xs[("regular", "ca")][(ch, 0)] is not None)
    no_ca = " ".join(ch for ch in reg if xs[("regular", "ca")][(ch, 0)] is None)
    worst = max(abs(facts[st][0]) for st in STYLES)
    ca_o = "under 1 unit in every style" if worst < 1 else f"at most {worst:.0f} units"
    tilt = ", ".join(f"{LABEL[st].lower()} {facts[st][1]:+.0f}" for st in ITALIC)
    gap = []
    for st in STYLES:
        r = {ch: xs[(st, "round")].get((ch, 2)) for ch in "ce"}
        c = {ch: xs[(st, "cand")].get((ch, 2)) for ch in "ce"}
        gap.append(f"{LABEL[st].lower()} c {r['c'] - c['c']:+d}, e {r['e'] - c['e']:+d}")
    gap = "; ".join(gap)

    L = [r"""% Generated by run_round_rule_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}\usepackage{tikz}\usetikzlibrary{arrows.meta}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newcommand{\cgj}{\char"034F }
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}"""]
    L.append(fam_line(r"\FPatch", ""))
    for v, suffix in VARIANTS.items():
        L.append(fam_line({"round": r"\FRound", "ca": r"\FCa", "cand": r"\FCand", "ext": r"\FExt", "extin": r"\FExtIn", "extmean": r"\FExtMean"}[v], suffix))
    L.append(rf"""\begin{{document}}
\section*{{The round rule}}
\textbf{{\color{{rec}}The rule.}} Some letters are o's bowl, or o's bowl opened or flattened on one side: c and e are o with the right side cut open, and \char"0254\ \char"0259\ \char"01DD\ \char"0258\ (open o, schwa, turned e, reversed e) are the same turned or reversed, with the bowl on the right. Their marks are placed from o:
\begin{{itemize}}\setlength{{\itemsep}}{{0pt}}
\item \textbf{{o}}: above and below at its bbox middle, the same X for both. o is symmetric, so this is also its counter axis, the line midway between its two strokes (the two differ by {ca_o}).
\item \textbf{{A letter drawn from o}}: put a copy of o against the side of the letter that is o's bowl, edge to edge, and centre the marks on that o. If the letter is open, move them m = {SHIFT} toward the bowl side. Which side is the bowl is measured, not listed: it is the side where the copy of o covers more of the letter's ink. So c and e take their left edge plus half o's width, less {SHIFT}; \char"0254\ \char"0259\ \char"01DD\ \char"0258\ their right edge less half o's width, plus {SHIFT}. It is one rule; only the side differs.
\end{{itemize}}

\textbf{{\color{{rec}}Why.}} An open letter is narrower than o: its open side is cut away. Its own bbox middle, the metric candidate, therefore sits toward the closed side by half of what is missing, and a mark there looks pushed toward the closed side. The reader sees the whole bowl (the eye completes the open side), so the marks are centred on the bowl the letter is drawn from. The open side carries less ink than a closed one, so the letter's weight is a little toward the closed side; m = {SHIFT} is that compensation for the openness, set by eye (2026-12-04); in roman the extreme points of c and e land about there (see "How the rule is built"). Below c and e, the round rule is right of the metric candidate by {gap}. This is an optical argument, not a geometric one: unlike the candidate (the centre of the outline) and the counter axis (the centre of the counter), it centres marks on a shape the letter only implies. Its support is that good fonts do it. Measured where a symmetric mark lands, relative to o's centre carried to the letter's left edge (roman; above/below):

{{\small\begin{{tabular}}{{@{{}}l r r r@{{}}}}\toprule
font & o & c & e \\ \midrule
""" + "\n".join(rf"{f} & {o} & {c} & {e} \\" for f, o, c, e in COMPARISON) + rf"""
\bottomrule\end{{tabular}}}}

Every one of them keeps o centred and puts c and e at o's centre or a little toward the bowl side, a median of about 10; none at the letter's own bbox middle, which is 25--48 further left. Libertinus's own precomposed letters put them further left still (c about 26, e 16--20).

\textbf{{\color{{rec}}Italics.}} Every position is taken across the slant: the letter is sheared upright about the middle of the x-height, the rule is applied there, and the anchor is carried back at the style's slant to its own height, as the anchor model does for every italic anchor. Then above marks go {LEAN} further left. The italic bowl is drawn a little more upright than the font's slant: the middle of o's counter in its upper half is left of the middle in its lower half by {tilt.replace('-', '−')} (upper minus lower) in Libertinus, and by 4--14 in the comparison italics except Pagella (4 the other way). A mark above sits over the top of the bowl and a mark below under its bottom, so the two part the same way. Pagella, STIX and Brill italic put above marks 9--12 left of below marks; Gentium and Noto 0--3. The {LEAN} was set by eye (2026-12-04). It is a property of round bowls: in letters with a stem (b d p q u) the precomposed marks do not follow the counter's lean, and b and d have no lean. The a-like letters, tested here as possibly round, take the lean in their round-rule rows.

\textbf{{\color{{rec}}On this sheet}}, per style, one block per letter and side. Each block names what the patch has now and why, then the round rule, the counter axis (where at least 40\% of the bowl's middle heights cross two strokes; in regular {has_ca}, not {no_ca}), the metric candidate, the extreme point (the bowl's top or bottom arc extremum: an on-curve point with a horizontal tangent between two curves with handles of at least {MIN_HANDLE}, so never a serif, a corner or a stem), the counter extreme (the same on the inside of the stroke), the mean of the two, and the precomposed glyphs where they exist. With each X: the median offset of the composed marks from the precomposed glyphs. Marks are composed with CGJ. Letters built on these by inheritance (stages 8 and 9: \char"00F8\ \char"0275\ from o, \char"0188\ \char"0255\ from c, \char"0247\ from e) are not shown.
""")
    L += _diagram(fonts)
    # anchors that the round rule changes
    L.append(r"\clearpage\section*{Anchors the round rule changes}")
    L.append(r"{\small\begin{longtable}{@{}l l l l r r l@{}}")
    L.append(r"style & letter & name & side & patch now & round rule & patch set by \\ \hline \endhead")
    for st in STYLES:
        own = _owners(st)
        cmap = fonts[(st, "patch")].getBestCmap()
        first = True
        for _, letters in GROUPS:
            for ch in letters:
                for cls in (0, 2):
                    new = xs[(st, "round")].get((ch, cls))
                    old = _anchor_x(fonts[(st, "patch")], ch, cls) if ord(ch) in cmap else None
                    if new is None or old is None or old == new:
                        continue
                    o = own.get(cmap[ord(ch)], {}).get(str(cls), "")
                    val = (rf"\textbf{{\color{{rec}}{new}}} ({new - old:+d})" if abs(new - old) >= 10
                           else rf"{{\color{{dim}}{new} ({new - old:+d})}}")
                    L.append(rf"{LABEL[st] if first else ''} & {ch} & {uname(ch)} & {'above' if cls == 0 else 'below'} & {old} & {val} & {o} \\")
                    first = False
        L.append(r"[3pt]")
    L.append(r"\end{longtable}}")

    W, SIZE = "1.25em", 19

    def cells(fam, st, ch, cls, precomposed=False):
        out = []
        for m in MARKS[cls]:
            if precomposed:
                n = _pre(ch, m)
                txt = rf'\char"{ord(n):04X}' if n else ""
            else:
                txt = rf'\char"{ord(ch):04X}\cgj\char"{m:04X} '
            out.append(rf"\makebox[{W}][c]{{{txt}}}")
        return rf"{{{fam}{SHAPE[st]}\fontsize{{{SIZE}}}{{{SIZE + 13}}}\selectfont " + "".join(out) + r"\rule[-0.5em]{0pt}{1em}}"

    def ev(v, st, ch, cls):
        x = _anchor_x(fonts[(st, v)], ch, cls)
        po, n = _pre_offset(fonts[(st, v)], st, ch, cls)
        return x, (rf", vs precomposed {po:+.0f}" if n else "")

    def block(st, ch, cls):
        cmap = fonts[(st, "patch")].getBestCmap()
        glyph = cmap[ord(ch)]
        side = "above" if cls == 0 else "below"
        now = _anchor_x(fonts[(st, "patch")], ch, cls)
        if now is None:
            return []
        owner = _owners(st).get(glyph, {}).get(str(cls), "")
        why = _tex(_why(st, glyph, ch, cls, owner))
        rx, rev = ev("round", st, ch, cls)
        _, bowl = _round_target(fonts[(st, "patch")], st, ch, cls)
        rule_note = "o: bbox middle" if bowl is None else f"bowl on the {bowl}" + (f", open: m = {SHIFT} toward it" if ch in OPEN else ", m = 0")
        head = (rf"{{\FPatch{SHAPE[st]}\Large {ch}}} {side}\newline{{\scriptsize {uname(ch)}}}"
                rf"\newline{{\scriptsize\color{{dim}} patch now {now}: {why}}}")
        rows = [rf"{head} & {{\color{{rec}}\textbf{{round rule}}}} {rx}{rev}\newline{{\scriptsize {rule_note}}} & "
                + cells(r"\FRound", st, ch, cls) + r" \\"]
        cx = xs[(st, "ca")].get((ch, cls))
        if cx is not None:
            _, cev = ev("ca", st, ch, cls)
            same = " (= round rule)" if abs(cx - rx) <= 2 else ""
            rows.append(rf" & counter axis {cx}{same}{cev} & " + cells(r"\FCa", st, ch, cls) + r" \\")
        else:
            rows.append(r" & {\color{dim}counter axis: none} & \\")
        dx = xs[(st, "cand")].get((ch, cls))
        if dx is not None:
            _, dev = ev("cand", st, ch, cls)
            same = " (= round rule)" if abs(dx - rx) <= 2 else ""
            rows.append(rf" & metric candidate {dx}{same}{dev} & " + cells(r"\FCand", st, ch, cls) + r" \\")
        for v, fam, name in (("ext", r"\FExt", "extreme point"), ("extin", r"\FExtIn", "counter extreme"),
                             ("extmean", r"\FExtMean", "mean of the two")):
            ex = xs[(st, v)].get((ch, cls))
            if ex is None:
                rows.append(rf" & {{\color{{dim}}{name}: none}} & \\")
                continue
            _, eev = ev(v, st, ch, cls)
            same = " (= round rule)" if abs(ex - rx) <= 2 else ""
            rows.append(rf" & {name} {ex}{same}{eev} & " + cells(fam, st, ch, cls) + r" \\")
        if any(_pre(ch, m) for m in MARKS[cls]):
            rows.append(r" & precomposed & " + cells(r"\FPatch", st, ch, cls, precomposed=True) + r" \\")
        rows.append(r"[2pt]\hline\noalign{\vskip 3pt}")
        return rows

    TAB = r"\begin{longtable}{@{}p{5.2cm} p{8.6cm} l@{}}"
    for st in STYLES:
        L.append(rf"\clearpage\section*{{{LABEL[st]}}}")
        cmap = fonts[(st, "patch")].getBestCmap()
        for title, letters in GROUPS:
            rows = [r for ch in letters if ord(ch) in cmap for cls in (0, 2) for r in block(st, ch, cls)]
            if rows:
                L += [rf"\subsection*{{{title}}}", TAB] + rows + [r"\end{longtable}"]
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
