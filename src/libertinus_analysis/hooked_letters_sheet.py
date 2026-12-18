# hooked_letters_sheet.py
"""
Test sheet (2026-12-17): the above and below anchors of ɚ (schwa with hook) and ƈ (c with hook), whose hook rises
from the bowl's upper right, away from the mark's axis.

Options, per style and side (X in font units; Y at the reference, 645 above and the base letter's below, since a few
units' less gap to the hook than o's is tolerated):
    now         the patched font (ɚ: designer or the metric candidate of the whole glyph above, curated below;
                ƈ: inherited from c with Y raised by stage 8's extreme-point clearance, or in italic stage 6's
                metric candidate, the fit to c being 79% above and 65% below);
    hookless    the metric candidate of the letter without its hook: the outline cut at the bowl's right extreme
                (the rightmost ink below 0.55 x-height), across the slant; X is the cut's bbox middle in roman, and
                in italic the advance lane's midline of a virtual advance (the cut's right edge plus the base
                letter's right sidebearing), at the anchor's height, less K (proposed for ɚ);
    halfway     ƈ only: c's rounded letter rule (the halfway rule) on ƈ without its hook (proposed for ƈ);
    inherited   ƈ only: c's final anchor moved by stage 8's fit (fit_base), whatever the match.
The figures draw the base letter in gray at the translation that best matches it to the letter (median distance).
For each, the gap between the common above marks and the letter at Y 645 against o's (hook_clearance_sheet).
Reads the patched fonts; writes tex/hooked_letters_test_sheet.tex, no fonts.
PDF: cd tex && xelatex hooked_letters_test_sheet.tex
"""

import math
from pathlib import Path

from fontTools.ttLib import TTFont
from pathops import PathOp, op

from .font_context import FONTS
from .fontmetrics_helpers import SHIFT_K, SLOPE
from .font_patching_inherit import fit_base
from .font_patching_roundedletters import _frame, _path, _rect, find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph, landing
from .hook_clearance_sheet import _Pts
from fontTools.pens.transformPen import TransformPen
import statistics
from .hook_clearance_sheet import _attachment, _pts, _target, _zone, _zone_gap
from .round_rule_sheet import LABEL, STYLES, _off, _tikz_outline

OUT = Path("tex/hooked_letters_test_sheet.tex")
LETTERS = [(0x025A, 0x0259), (0x0188, 0x0063)]  # ɚ < ə, ƈ < c
PROPOSAL = {0x025A: "hookless", 0x0188: "halfway"}
OPTIONS = {0x025A: ("now", "hookless"), 0x0188: ("now", "halfway", "inherited", "hookless")}
ZONE_B = [0x0325, 0x0329, 0x032A, 0x032C, 0x032D, 0x0330, 0x0331]
REF_Y = {0: 645}
SCALE = "x=0.0042cm,y=0.0042cm"


def _hookless(f, st, g, base_g, cls, y):
    """The metric candidate X of g without its hook, at height y. Measured across the slant (sheared upright about
    the baseline): the hook is cut off at the bowl's right extreme (the rightmost ink below 0.55 x-height); in roman X
    is the cut's bbox middle, in italic the midline of the advance lane of a virtual advance (the cut's right edge
    plus the base letter's right sidebearing, both across the slant), carried to y at the slant, less K."""
    gs = f.getGlyphSet()
    t = SLOPE[st]
    D = (1, 0, -t, 1, 0, 0)
    xh = f["OS/2"].sxHeight
    p = _path(gs, g, D)
    low = op(p, _rect(-9999, 9999, -50, 0.55 * xh), PathOp.INTERSECTION).bounds
    body = op(p, _rect(-9999, low[2] + 0.5, -2000, 2000), PathOp.INTERSECTION).bounds
    if t == 0:
        return (body[0] + body[2]) / 2, body
    rsb = f["hmtx"][base_g][0] - _path(gs, base_g, D).bounds[2]
    return (body[2] + rsb) / 2 + y * t - SHIFT_K.get(st, {}).get(str(cls), 0), body


def _below_gap(f, g, x, y):
    cm, gs = f.getBestCmap(), f.getGlyphSet()
    zone = []
    for cp in ZONE_B:
        if cp in cm:
            att = _attachment(f, g, cm[cp])
            if att:
                zone.append((cm[cp], att[1]))
    return _zone_gap(f, g, x, y, zone, _pts(gs, g)), zone


def _halfway_hookless(f, st, g, cls, y, lookup_index):
    """Anchor X at height y that puts the probe mark at c's halfway rule on g without its hook: halfway between
    o's middle (o set against the bowl's left side) and the hookless bbox middle, across the slant."""
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    _, _, D = _frame(f, st)
    xh = f["OS/2"].sxHeight
    p = _path(gs, g, D)
    low = op(p, _rect(-9999, 9999, -50, 0.55 * xh), PathOp.INTERSECTION).bounds
    b = op(p, _rect(-9999, low[2] + 0.5, -2000, 2000), PathOp.INTERSECTION).bounds
    ob = _path(gs, cm[0x006F], D).bounds
    target = (b[0] + (ob[2] - ob[0]) / 2 + (b[0] + b[2]) / 2) / 2
    sub = find_mark_to_base_subtables(f, lookup_index)[0]
    xy = get_anchor_from_baserec(get_base_record_for_glyph(sub, g)[0], cls)
    x_at = xy[0] + (y - xy[1]) * SLOPE[st]
    return x_at + target - landing(f, st, sub, (x_at, y), cls)


def _dense(gs, g):
    pen = _Pts(gs)
    gs[g].draw(pen)
    return pen.pts


def _base_match(f, g, bg):
    """(dx, share): the translation of the base letter that best matches the letter (median nearest distance of
    the base's outline points), and the share of its points then within 3 units."""
    gs = f.getGlyphSet()
    B, G = _dense(gs, bg)[::2], _dense(gs, g)
    def dists(dx):
        return [min((x + dx - a) ** 2 + (y - b) ** 2 for a, b in G) ** 0.5 for x, y in B]
    best = min(range(-60, 61, 2), key=lambda dx: statistics.median(dists(dx)))
    d = dists(best)
    return best, sum(v <= 3 for v in d) / len(d), statistics.median(d)


def _rows(f, st):
    cm = f.getBestCmap()
    t = SLOPE[st]
    li = FONTS[st + "_patch"]["lookup_index"]
    out = {}
    for cp, base in LETTERS:
        g, bg = cm[cp], cm[base]
        for cls in (0, 2):
            probe = cm[0x0302 if cls == 0 else 0x0331]
            ba = _attachment(f, bg, probe)[0]
            y = REF_Y.get(cls, ba.YCoordinate)
            now = _attachment(f, g, probe)[0]
            hk, body = _hookless(f, st, g, bg, cls, y)
            dx, match, _ = fit_base(f, st, g, bg, cls, (ba.XCoordinate, ba.YCoordinate))
            opts = {"now": (now.XCoordinate, now.YCoordinate), "hookless": (round(hk), y)}
            if cp == 0x0188:
                opts["inherited"] = (round(ba.XCoordinate + dx + (y - ba.YCoordinate) * t), y)
                opts["halfway"] = (round(_halfway_hookless(f, st, g, cls, y, li)), y)
            gaps = {}
            for k, (x, yy) in opts.items():
                if cls == 0:
                    gaps[k] = _zone_gap(f, g, x, yy, _zone(f, g), _pts(f.getGlyphSet(), g))
                else:
                    gaps[k] = _below_gap(f, g, x, yy)[0]
            out[(cp, cls)] = dict(opts=opts, gaps=gaps, match=match, body=body)
        out[cp] = _base_match(f, g, bg)
    return out


def _figure(f, g, bg, bdx, xa, ya, xb, yb, label, width=0.23):
    gs, cm = f.getGlyphSet(), f.getBestCmap()
    L = [rf"\begin{{tikzpicture}}[{SCALE}]", rf"\fill[black] {_tikz_outline(gs, g, [])};",
         rf"\draw[gray!55,line width=0.7pt] {_tikz_outline(gs, bg, [(1, 0, 0, 1, bdx, 0)])};"]
    for mg, (mx, my) in _zone(f, g):
        L.append(rf"\fill[red!70!black,opacity=0.35] {_tikz_outline(gs, mg, [(1, 0, 0, 1, xa - mx, ya - my)])};")
    for cp in ZONE_B:
        if cp in cm:
            att = _attachment(f, g, cm[cp])
            if att:
                mx, my = att[1]
                L.append(rf"\fill[blue!70!black,opacity=0.35] {_tikz_outline(gs, cm[cp], [(1, 0, 0, 1, xb - mx, yb - my)])};")
    L.append(r"\path (-80,-450) (800,1100);")
    L.append(r"\end{tikzpicture}")
    return (r"\begin{minipage}[t]{" + f"{width}" + r"\linewidth}\centering " + "\n".join(L)
            + rf"\par\parbox{{0.98\linewidth}}{{\centering\tiny {label}}}\end{{minipage}}")


def write_hooked_letters_sheet():
    fonts = {st: TTFont(str(FONTS[st + "_patch"]["path"])) for st in STYLES}
    R = {st: _rows(fonts[st], st) for st in STYLES}
    T = {st: _target(fonts[st]) for st in STYLES}
    M = lambda st, cp: R[st][cp]
    L = [r"""% Generated by run_hooked_letters_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{longtable}\usepackage{booktabs}\usepackage{tikz}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\begin{document}
\section*{Test sheet: the anchors of ɚ and ƈ (2026-12-17)}"""]
    match_txt = lambda cp: "; ".join(f"{LABEL[st].lower()} {M(st, cp)[1]:.0%} (median {M(st, cp)[2]:.1f})" for st in STYLES).replace("%", r"\%")
    pc = lambda st, cp: f"{M(st, cp)[1]:.0%}".replace("%", r"\%")
    L.append(rf"""\fbox{{\parbox{{0.97\textwidth}}{{\textbf{{Proposal.}} Y at the reference, 645 above and the base letter's Y below (a few units less gap to the hook than o's is tolerated), and X:
\begin{{itemize}}\itemsep0pt
\item \textbf{{ɚ}}: the \textbf{{metric candidate of ɚ without its hook}} (the outline cut at the bowl's right extreme), above and below. ɚ is not drawn from ə in any style: at the best shift, the share of ə's outline within 3 units of ɚ's is {match_txt(0x025A)}; italic and semibold italic ɚ are regular and semibold ɚ slanted (median 2.5 and 1.6). So nothing is inherited from ə, and the rounded letter rule is not applied to this virtual schwa.
\item \textbf{{ƈ}}: \textbf{{c's halfway rule on ƈ without its hook}}, above and below, in every style. In regular and semibold ƈ is c plus a hook (c's outline within 3 units: {pc("regular", 0x0188)}, {pc("semibold", 0x0188)}; the rest is the terminal the hook replaces), and the rule gives c's inherited X within 1. In italic and semibold italic ƈ is regular and semibold ƈ slanted (median 4.2 and 2.5 against italic c's 7.9 and 5.8 to slanted regular c; italic ƈ has regular's advance, 493), not italic c ({pc("italic", 0x0188)}, {pc("semibold_italic", 0x0188)}): hence stage 8's weak fit (italic 79\% above, 65\% below), and inheriting italic c's anchor is not founded. The rule replaces stage 6's candidate of the whole glyph in italic, and drops stage 8's lift of Y in the others.
\item \textbf{{The cut}}: ɚ's bowl has its right extreme at y 220--260 and recedes above it to where the hook leaves (regular 399 at the extreme, 391--383 at y 300--340), so deleting the hook's points in the SFD and closing the bowl smoothly would leave the extreme, and the hookless candidate, unchanged (within a unit or two, depending on the closing curve).
\item \textbf{{Check of the construction}}: on c and ə themselves the hookless candidate is their own metric candidate (within 2); ə's rounded letter rule is 8--14 left of it, so ɚ's marks sit that much further right than ə's would on the same bowl.
\end{{itemize}}}}}}

Options: \textbf{{now}} (the patched font); \textbf{{hookless}} (the metric candidate of the letter cut at its bowl's right extreme, across the slant: the cut's bbox middle in roman; in italic the midline of the advance lane of a virtual advance, the cut's right edge plus the base letter's right sidebearing, at the anchor's height, less K); for ƈ also \textbf{{halfway}} (c's halfway rule on the hookless outline: halfway between o set against the bowl's left side and the hookless bbox middle) and \textbf{{inherited}} (c's anchor moved by stage 8's fit, whatever the match). Gap: the smallest distance between the common above marks (or the below marks) and the letter, against o's gap with the same above marks.
""")
    for cp, base in LETTERS:
        opts = OPTIONS[cp]
        L.append(rf"\subsection*{{{chr(cp)} (gray in the figures: {chr(base)})}}")
        L.append(r"{\small\begin{longtable}{lll" + "rr" * len(opts) + "r}\\toprule style & side & fit to " + chr(base) + " & "
                 + " & ".join(f"{k} & gap" for k in opts) + r" & o's gap\\\midrule\endhead")
        for st in STYLES:
            for cls in (0, 2):
                r = R[st][(cp, cls)]
                cell = lambda k: (rf"\textbf{{{r['opts'][k][0]}, {r['opts'][k][1]}}}" if k == PROPOSAL[cp] else f"{r['opts'][k][0]}, {r['opts'][k][1]}")
                L.append(rf"{LABEL[st] if cls == 0 else ''} & {'above' if cls == 0 else 'below'} & {r['match']:.0%} & ".replace("%", r"\%")
                         + " & ".join(f"{cell(k)} & {r['gaps'][k]:.0f}" for k in opts) + f" & {(f'{T[st]:.0f}' if cls == 0 else '')}" + r"\\")
        L.append(r"\bottomrule\end{longtable}}")
    L.append(r"\clearpage\section*{The options drawn: above marks (red), below marks (blue), the base letter's outline at its best shift (gray)}")
    for cp, base in LETTERS:
        for st in STYLES:
            f = fonts[st]
            cm = f.getBestCmap()
            g, bg = cm[cp], cm[base]
            bdx = M(st, cp)[0]
            cells = []
            for k in OPTIONS[cp]:
                (xa, ya), (xb, yb) = R[st][(cp, 0)]["opts"][k], R[st][(cp, 2)]["opts"][k]
                lab = (rf"\textbf{{{k}}}" if k == PROPOSAL[cp] else k) + f" {R[st][(cp, 0)]['gaps'][k]:.0f}"
                cells.append(_figure(f, g, bg, bdx, xa, ya, xb, yb, lab, 0.48 if cp == 0x025A else 0.23))
            w = 0.47 if cp == 0x025A else 0.97
            L.append(r"\mbox{\begin{minipage}[t]{" + f"{w}" + r"\textwidth}{\small " + chr(cp) + " " + LABEL[st].lower()
                     + f" (gray: {chr(base)} at {bdx:+d})" + r"}\par" + "".join(cells) + r"\end{minipage}}"
                     + (r"\par\medskip" if cp == 0x0188 or st in ("italic", "semibold_italic") else r"\hspace{1em}"))
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
