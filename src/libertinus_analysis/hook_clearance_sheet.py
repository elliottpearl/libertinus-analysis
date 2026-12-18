# hook_clearance_sheet.py
"""
Test sheet (opened 2026-12-17; TODO.md, "Revise the heuristic anchors of letters with a hook, tail or stroke"):
the above anchor Y of x-height letters whose added part (a hook, mostly) rises above the base letter, e.g. ʠ.

Which letters: every derived letter of data/derived_letters.py whose base letter has its above anchor at the
x-height reference and whose own ink rises more than RISE above the base letter's top, in each style.

For each, at the patch's above anchor X:
    mark zone   the common above marks (ZONE) attached at the anchor, drawn together;
    gap         the smallest distance between a mark's ink and the letter's ink;
    target gap  the zone's tightest gap to o at o's above anchor (the clearance of an x-height letter),
                so a hooked letter is as clear of its hook as o is of its top;
    clear Y     the lowest anchor Y (from the x-height reference up) at which the gap reaches the target gap.
The clear Y is compared with the x-height reference (645) and the patch now (the ascender reference, 885/890,
for ʠ ƥ ƭ ɠ, set by derived_y; stage 6's candidate or stage 8's extreme-point shift for the others).
Reads the patched fonts; writes tex/hook_clearance_test_sheet.tex, no fonts.
PDF: cd tex && xelatex hook_clearance_test_sheet.tex
"""

import math
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from data.derived_letters import derived, derived_y
from .font_context import FONTS
from .round_rule_sheet import LABEL, STYLES, _attachment, _off, _tikz_outline

OUT = Path("tex/hook_clearance_test_sheet.tex")
RISE = 30
ZONE = [0x0300, 0x0301, 0x0302, 0x0303, 0x0304, 0x0306, 0x0307, 0x0308, 0x030A, 0x030B, 0x030C]
XH_REF = 645
ASC_REF = {"regular": 885, "italic": 890, "semibold": 885, "semibold_italic": 890}
DY = r"\texttt{derived\_y}"
SCALE = "x=0.0036cm,y=0.0036cm"


class _Pts(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.pts = []

    def _moveTo(self, p):
        self.pts.append(p); self.cur = p

    def _lineTo(self, p):
        self.pts.append(p); self.cur = p

    def _curveToOne(self, a, b, c):
        p = self.cur
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            self.pts.append((u ** 3 * p[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * c[0],
                             u ** 3 * p[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * c[1]))
        self.cur = c

    def _qCurveToOne(self, a, c):
        p = self.cur
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            self.pts.append((u * u * p[0] + 2 * u * t * a[0] + t * t * c[0], u * u * p[1] + 2 * u * t * a[1] + t * t * c[1]))
        self.cur = c

    def _closePath(self):
        pass


def _pts(gs, g, dx=0, dy=0):
    pen = _Pts(gs)
    gs[g].draw(TransformPen(pen, (1, 0, 0, 1, dx, dy)))
    return pen.pts


def _gap(A, B, R=200):
    """Smallest distance between point sets A and B, or R if none is closer (only gaps under R matter here)."""
    x0, x1 = min(p[0] for p in A) - R, max(p[0] for p in A) + R
    y0, y1 = min(p[1] for p in A) - R, max(p[1] for p in A) + R
    B = [q for q in B if x0 <= q[0] <= x1 and y0 <= q[1] <= y1]
    best = R * R
    for ax, ay in A:
        for bx, by in B:
            d = (ax - bx) ** 2 + (ay - by) ** 2
            if d < best:
                best = d
    return math.sqrt(best)


def _zone(f, base_g):
    """[(mark glyph, mark anchor xy)] of the ZONE marks that attach above (class 0) to base_g."""
    cm = f.getBestCmap()
    out = []
    for cp in ZONE:
        if cp in cm:
            att = _attachment(f, base_g, cm[cp])
            if att and att[0] is not None:
                out.append((cm[cp], att[1]))
    return out


def _zone_gap(f, g, x, y, zone, glyph_pts):
    gs = f.getGlyphSet()
    best = math.inf
    for mg, (mx, my) in zone:
        P = _pts(gs, mg, x - mx, y - my)
        best = min(best, _gap(P, glyph_pts))
    return best


STROKES = {0x00F8, 0x0247, 0x2C65}  # ø ɇ ⱥ: a stroke through the letter, not a flourish; their clear Y is within 8 of 645


def _letters(f, st):
    """[(cp, base cp)]: the derived letters whose base letter has its above anchor at the x-height reference and whose
    ink rises more than RISE above the base letter's top (strokes left out), and the derived_y letters set at the
    ascender reference (ʠ ƥ ƭ ɠ)."""
    cm, gs = f.getBestCmap(), f.getGlyphSet()
    top = lambda g: max(p[1] for p in _pts(gs, g))
    out = []
    for cp, (base, classes) in derived.items():
        if cp not in cm or base not in cm or cp in STROKES:
            continue
        att = _attachment(f, cm[base], cm[0x0302])
        if att is None or att[0].YCoordinate != XH_REF:
            continue
        if top(cm[cp]) > top(cm[base]) + RISE:
            out.append((cp, base))
    for cp, (base, ys) in derived_y.items():
        if cp in cm and ys.get(0, {}).get(st) == ASC_REF[st] and (cp, base) not in out:
            out.append((cp, base))
    return out


def _target(f):
    """The reference clearance: the mark zone's tightest gap to o at o's above anchor."""
    cm, gs = f.getBestCmap(), f.getGlyphSet()
    a = _attachment(f, cm[0x006F], cm[0x0302])[0]
    return _zone_gap(f, cm[0x006F], a.XCoordinate, a.YCoordinate, _zone(f, cm[0x006F]), _pts(gs, cm[0x006F]))


def _measure(f, st, cp, base):
    cm, gs = f.getBestCmap(), f.getGlyphSet()
    g, bg = cm[cp], cm[base]
    att = _attachment(f, g, cm[0x0302])
    if att is None:
        return None
    x_now, y_now = att[0].XCoordinate, att[0].YCoordinate
    zone = _zone(f, g)
    target = _target(f)
    gp = _pts(gs, g)
    t = math.tan(math.radians(-f["post"].italicAngle))
    at = lambda y: x_now + (y - y_now) * t   # X carried along the slant to height y
    y = XH_REF
    while y < 1100 and _zone_gap(f, g, at(y), y, zone, gp) < target:
        y += 5
    while y > XH_REF and _zone_gap(f, g, at(y - 1), y - 1, zone, gp) >= target:
        y -= 1
    return dict(x=x_now, y_now=y_now, target=target, clear_y=y, gap_xh=_zone_gap(f, g, at(XH_REF), XH_REF, zone, gp),
                gap_now=_zone_gap(f, g, x_now, y_now, zone, gp), at=at, zone=zone,
                in_derived_y=cp in derived_y, base_y=_attachment(f, bg, cm[0x0302])[0].YCoordinate)


def _figure(f, cp, x, y, label):
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    g = cm[cp]
    L = [rf"\begin{{tikzpicture}}[{SCALE}]", rf"\fill[black] {_tikz_outline(gs, g, [])};"]
    for mg, (mx, my) in _zone(f, g):
        L.append(rf"\fill[red!70!black,opacity=0.35] {_tikz_outline(gs, mg, [(1, 0, 0, 1, x - mx, y - my)])};")
    L.append(rf"\draw[rec,densely dotted] (-60,{XH_REF}) -- (760,{XH_REF});")
    L.append(r"\path (-80,-350) (800,1250);")
    L.append(r"\end{tikzpicture}")
    return (r"\begin{minipage}[t]{0.32\linewidth}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.98\linewidth}}{{\centering\tiny {label}}}\end{{minipage}}")


def write_hook_clearance_sheet():
    fonts = {st: TTFont(str(FONTS[st + "_patch"]["path"])) for st in STYLES}
    rows, figs = [], []
    letters = {}
    for st in STYLES:
        for cp, base in _letters(fonts[st], st):
            letters.setdefault((cp, base), {})[st] = _measure(fonts[st], st, cp, base)
    for (cp, base), by in sorted(letters.items()):
        for st in STYLES:
            m = by.get(st)
            if m is None:
                continue
            rows.append(rf"{chr(cp)} & {chr(base)} & {LABEL[st]} & {m['base_y']} & {m['x']} & {m['y_now']} & {m['target']:.0f} & "
                        rf"{m['gap_xh']:.0f} & \textbf{{{m['clear_y']}}} & {m['gap_now']:.0f} & "
                        rf"{_off(m['clear_y'], m['y_now'])} & {DY if m['in_derived_y'] else ''}\\")
        for st in ("regular", "italic"):
            m = by.get(st)
            if m is None:
                continue
            f = fonts[st]
            shape = r"\itshape " if st == "italic" else ""
            figs.append((chr(cp), st,
                         [_figure(f, cp, m["at"](XH_REF), XH_REF, f"x-height 645, gap {m['gap_xh']:.0f}"),
                          _figure(f, cp, m["at"](m["clear_y"]), m["clear_y"], rf"\textbf{{clear {m['clear_y']}}}, gap {m['target']:.0f}"),
                          _figure(f, cp, m["x"], m["y_now"], f"now {m['y_now']}, gap {m['gap_now']:.0f}")]))

    n_letters = len(letters)
    byc = {chr(cp): by for (cp, _), by in letters.items()}
    _rng = lambda ch: f"{min(m['clear_y'] for m in byc[ch].values())}--{max(m['clear_y'] for m in byc[ch].values())}"
    _gaps = lambda ch: "--".join(str(v) for v in sorted({round(m['gap_now']) for m in byc[ch].values()})[::max(1, len(byc[ch]) - 1)])
    L = [r"""% Generated by run_hook_clearance_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}\usepackage{tikz}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}
\begin{document}
\section*{Hooks above the x-height: the above anchor's Y (opened 2026-12-17)}"""]
    L.append(rf"""\textbf{{Question.}} An x-height letter with a hook (or another added part) that rises above the x-height, such as ʠ, has its above anchor at the ascender reference (ʠ ƥ ƭ ɠ, by \texttt{{derived\_y}}) or wherever stage 6 or stage 8 put it. Can it sit lower, at the x-height reference plus just enough clearance that the marks do not collide with the hook?

\fbox{{\parbox{{0.97\textwidth}}{{\textbf{{Findings.}}
\begin{{itemize}}\itemsep0pt
\item \textbf{{ʠ and ɠ can come down}}: their marks clear the hook at {_rng("ʠ")} (ʠ) and {_rng("ɠ")} (ɠ), 52--86 below the ascender reference where \texttt{{derived\_y}} puts them now. The hook turns away from the mark's axis, so the clearance needed is well short of its top. Proposal: Y = the clear Y, per letter and style, or one value per letter (the highest of its four styles).
\item \textbf{{ƥ ƭ (and ɓ, for comparison) stay at the ascender reference}}: the hook rises over the mark's axis to about the ascender, so these are ascender letters. Their clear Y ({_rng("ƥ")}, {_rng("ƭ")}) is above the reference only because o's x-height clearance is wider than the ascender letters' (at the reference ƥ ƭ ɓ keep gaps of 20--34; the ascender letters b h k l have 11--39 there).
\item \textbf{{ʛ collides now}} (gap {_gaps("ʛ")} against o's 36--46): the hook rises over the mark's axis, and the anchor sits at or near the x-height. Clear Y {_rng("ʛ")}.
\item \textbf{{ẚ}}: the half ring is in the zone in regular and semibold (gap 1 and 4; clear Y 817, 806), against \texttt{{derived\_letters.py}}'s note that it stays out. Italic is clear at 726 only. It is a letter with a mark, not a flourish; a decision of its own.
\item \textbf{{Hooks that turn away}} (ƈ ƴ ɚ ɝ): stage 6's candidate or stage 8 put them up to 75 above their clear Y (italic ƈ 713, semibold ƴ 768, ɚ 687--693, ɝ 757--795), because the candidate clears the bbox top, the extreme point, not the mark zone: the TODO item. Their clear Y is 645--656 for ƈ ƴ ɚ, and 745--819 for ɝ, whose hook stands over the axis.
\end{{itemize}}}}}}

\textbf{{Method.}} The letters: the derived letters (\texttt{{data/derived\_letters.py}}) whose base letter has its above anchor at the x-height reference and whose ink rises more than {RISE} above the base letter's top, leaving out the strokes through the letter (ø ɇ ⱥ, whose clear Y is within 8 of 645), and the \texttt{{derived\_y}} letters now at the ascender reference (ʠ ƥ ƭ ɠ): {n_letters} letters. The \textbf{{mark zone}} is the common above marks (grave, acute, circumflex, tilde, macron, breve, dot, diaeresis, ring, double acute, caron) attached together at the anchor (red). Each letter should be as clear of its marks as o is: the \textbf{{target gap}} is the zone's tightest gap to o at o's anchor, per style. The \textbf{{clear Y}} is the lowest anchor Y at which the zone keeps that gap, at the patch's X (carried along the slant). It is reached by moving up from the x-height reference, so where the hook turns away from the mark the clear Y can stay at 645.

\textbf{{Reading the table.}} Clear Y below the patch's Y means the patch gives more clearance than o has; above it means too little. Gaps are the smallest distance between a mark's ink and the letter's, in font units.
""")
    L.append(r"{\small\begin{longtable}{lllrrrrrrrrl}\toprule letter & base & style & base Y & X & Y now & target gap & gap at 645 & clear Y & gap now & clear − now & \\\midrule\endhead")
    L += rows
    L.append(r"\bottomrule\end{longtable}}")
    L.append(r"\clearpage\section*{Regular and italic: the mark zone at the x-height, at the clear Y, and now}")
    L.append(r"Each letter three times: the zone at the x-height reference (dotted line), at the clear Y (bold), and where the patch puts it now.\par\medskip")
    for i, (ch, st, cells) in enumerate(figs):
        L.append(r"\mbox{\begin{minipage}[t]{0.29\textwidth}{\small " + ch + " " + LABEL[st].lower() + r"}\par" + "".join(cells)
                 + r"\end{minipage}}\hspace{1.5em}" + (r"\par\medskip" if i % 3 == 2 else ""))
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
