# ceo_anchor_sheet.py
"""
Test sheet for the above and below anchors of c, e, o: tex/ceo_anchor_test_sheet.tex, run by
run_ceo_anchor_sheet.py after run_patch_font.py.

c and e are o's bowl with less on the right (aligned at the left edge they cover 93-98% of
the left half of o's ink). The recommendation, a rule from o's geometry:
    o       above and below at its bbox middle;
    c, e    above and below at o's centre carried to their left edge (left edge + half o's
            width), less SHIFT_CE;
    italics the same targets, de-slanted to the bowl's middle (y = x-height / 2) and carried at
            the style's slant; above marks LEAN further left (approved by eye on 2026-12-04, when
            the sheet's measure read about 12 too far left in the italics and its "25" was about 13;
            Pagella, STIX and Brill italic put above marks 9-12 left of below ones, Gentium and Noto 0-3).
Marks are measured as the mark-axis rule measures them: the middle of the ink bounds after
de-slanting (before 2026-12-04, the middle of the slanted bounds, de-slanted at their centre).
A target is where a symmetric mark's ink lands, de-slanted: the circumflex U+0302 above, the
macron below U+0331 below. The anchor moves by (target - where the mark lands now); Y is
unchanged. Fonts: fonts/*-patch-ceorec.otf (the recommendation) and, for the italics,
fonts/*-patch-ceoflat.otf (the recommendation without the lean); copies of the patched fonts
with only the above and below anchors of c, e, o changed.

Compared with: the precomposed glyphs (a row aligned with the composed marks), the patch now,
and in the italics the recommendation without the lean.
"""

import statistics
import unicodedata as ud
from pathlib import Path

from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op

from .font_context import FONTS
from .font_naming import save_renamed
from .fontmetrics_helpers import SLOPE

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
ITALIC = ("italic", "semibold_italic")
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "Semibold italic"}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
LETTERS = {"c": 0x63, "e": 0x65, "o": 0x6F}
PROBE = {0: 0x0302, 2: 0x0331}
SHIFT_CE = 10
LEAN = 13
MARKS = {0: [0x0302, 0x0303, 0x0304, 0x0306, 0x0307, 0x0308, 0x030C, 0x0301, 0x0300],
         2: [0x0323, 0x0324, 0x0325, 0x0331, 0x032D, 0x032C, 0x032E, 0x032F, 0x0330]}
FAM = {"rec": r"\FRec", "flat": r"\FFlat", "patch": r"\FPatch"}
OUT = Path("tex/ceo_anchor_test_sheet.tex")


def _path(gs, g, matrix=(1, 0, 0, 1, 0, 0)):
    p = SkPath()
    gs[g].draw(TransformPen(p.getPen(glyphSet=gs), matrix))
    return p


def _cut(p, y0, y1):
    r = SkPath(); pen = r.getPen()
    pen.moveTo((-9999, y0)); pen.lineTo((9999, y0)); pen.lineTo((9999, y1)); pen.lineTo((-9999, y1)); pen.closePath()
    return op(p, r, PathOp.INTERSECTION)


def _centre(b, t, ym):
    """The de-slanted centre X of bounds b."""
    return (b[0] + b[2]) / 2 - ((b[1] + b[3]) / 2 - ym) * t


def _mark_base(font):
    gpos = font["GPOS"].table
    idx = sorted({i for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == "mark" for i in fr.Feature.LookupListIndex})
    return [st for i in idx for st in (getattr(s, "ExtSubTable", s) for s in gpos.LookupList.Lookup[i].SubTable)
            if type(st).__name__ == "MarkBasePos"]


def _attachment(subs, base, mark):
    """(base anchor object, mark anchor xy) of the last subtable that attaches mark to base (HarfBuzz: the last wins)."""
    res = None
    for st in subs:
        mc, bc = st.MarkCoverage.glyphs, st.BaseCoverage.glyphs
        if mark in mc and base in bc:
            mr = st.MarkArray.MarkRecord[mc.index(mark)]
            ba = st.BaseArray.BaseRecord[bc.index(base)].BaseAnchor[mr.Class]
            if ba is not None:
                res = (ba, (mr.MarkAnchor.XCoordinate, mr.MarkAnchor.YCoordinate))
    return res


def _deslanted_mid(p, t, ym):
    """The middle X of the ink bounds of path p after de-slanting it to y = ym (x - (y - ym) tan), as the
    mark-axis rule measures a mark's axis; in roman, the bbox middle."""
    q = SkPath()
    p.draw(TransformPen(q.getPen(), (1, 0, -t, 1, t * ym, 0)))
    b = q.bounds
    return (b[0] + b[2]) / 2


def _landing(font, base, mark, t, ym):
    """The de-slanted centre X of the mark's ink, attached to base; None if it does not attach."""
    att = _attachment(_mark_base(font), base, mark)
    if att is None:
        return None
    ba, (mx, my) = att
    return _deslanted_mid(_path(font.getGlyphSet(), mark, (1, 0, 0, 1, ba.XCoordinate - mx, ba.YCoordinate - my)), t, ym)


def _accent(gs, pre, base_bounds, above, t, ym):
    """The de-slanted centre X of a precomposed glyph's accent: its ink above the base letter's top (below its bottom)."""
    p = _path(gs, pre)
    a = _cut(p, base_bounds[3] + 5, 9999) if above else _cut(p, -9999, base_bounds[1] - 5)
    return _deslanted_mid(a, t, ym) if a.contours else None


def precomposed(base_cp, mark):
    s = ud.normalize("NFC", chr(base_cp) + chr(mark))
    return ord(s) if len(s) == 1 else None


def _variant(st, lean):
    """A copy of the patched font with the c, e, o anchors on the rule; returns (font, {(ch, cls): (old xy, new x)})."""
    meta = FONTS[st + "_patch"]
    font = TTFont(str(meta["path"]))
    gs, cmap, t = font.getGlyphSet(), font.getBestCmap(), SLOPE[st]
    ym = font["OS/2"].sxHeight / 2
    shear = (1, 0, -t, 1, t * ym, 0)
    bounds = {ch: _path(gs, cmap[cp], shear).bounds for ch, cp in LETTERS.items()}
    o_half = (bounds["o"][2] - bounds["o"][0]) / 2
    moves = {}
    for ch, cp in LETTERS.items():
        for cls in (0, 2):
            target = bounds[ch][0] + o_half - (SHIFT_CE if ch in "ce" else 0) - (LEAN if lean and cls == 0 else 0)
            now = _landing(font, cmap[cp], cmap[PROBE[cls]], t, ym)
            ba, _ = _attachment(_mark_base(font), cmap[cp], cmap[PROBE[cls]])
            old = (ba.XCoordinate, ba.YCoordinate)
            ba.XCoordinate = round(ba.XCoordinate + target - now)
            moves[(ch, cls)] = (old, ba.XCoordinate)
    return font, moves


def _offsets(font, st):
    """{(ch, cls): (median over the marks with a precomposed glyph of (composed - precomposed), de-slanted; count)}."""
    gs, cmap, t = font.getGlyphSet(), font.getBestCmap(), SLOPE[st]
    ym = font["OS/2"].sxHeight / 2
    out = {}
    for ch, cp in LETTERS.items():
        raw = _path(gs, cmap[cp]).bounds
        for cls in (0, 2):
            ds = []
            for m in MARKS[cls]:
                pc = precomposed(cp, m)
                if pc is None or pc not in cmap or m not in cmap:
                    continue
                a = _accent(gs, cmap[pc], raw, cls == 0, t, ym)
                c = _landing(font, cmap[cp], cmap[m], t, ym)
                if a is not None and c is not None:
                    ds.append(c - a)
            out[(ch, cls)] = (statistics.median(ds), len(ds)) if ds else (None, 0)
    return out


def write_ceo_anchor_sheet():
    rows, offs = {}, {}
    for st in STYLES:
        meta = FONTS[st + "_patch"]
        offs[(st, "patch")] = _offsets(TTFont(str(meta["path"])), st)
        for v, lean in (("rec", st in ITALIC), ("flat", False)):
            if v == "flat" and st not in ITALIC:
                continue
            font, moves = _variant(st, lean)
            rows[(st, v)] = moves
            out = meta["path"].with_name(f"{meta['path'].stem}-ceo{v}.otf")
            save_renamed(font, out)
            print(f"wrote {out}")
            offs[(st, v)] = _offsets(TTFont(str(out)), st)
        print(f"[{st}] " + "; ".join(f"{ch} {'above' if cls == 0 else 'below'} {old[0]} -> {new}"
                                     for (ch, cls), (old, new) in rows[(st, 'rec')].items()))

    def fam_file(st, v):
        p = FONTS[st + "_patch"]["path"]
        if v == "flat" and st not in ITALIC:
            v = "rec"
        return p.name if v == "patch" else f"{p.stem}-ceo{v}.otf"

    L = [r"""% Generated by run_ceo_anchor_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]
\newcommand{\cgj}{\char"034F }
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}"""]
    for v, fam in FAM.items():
        L.append(rf"\newfontfamily{fam}[Path=../fonts/, UprightFont={fam_file('regular', v)}, BoldFont={fam_file('semibold', v)}, "
                 rf"ItalicFont={fam_file('italic', v)}, BoldItalicFont={fam_file('semibold_italic', v)}]{{Libertinus ceo {v}}}")

    def spread(st, v, cls, letters="ceo"):
        xs = [offs[(st, v)][(ch, cls)][0] for ch in letters if offs[(st, v)][(ch, cls)][0] is not None]
        return f"{min(xs):+.0f} to {max(xs):+.0f}" if len(xs) > 1 else f"{xs[0]:+.0f}"
    evidence = "; ".join(
        f"{LABEL[st].lower()}: above {spread(st, 'flat', 0)}, below {spread(st, 'rec', 2, 'eo')}" for st in ITALIC)
    L.append(rf"""\begin{{document}}
\section*{{c, e, o: one rule for the above and below anchors}}
\textbf{{\color{{rec}}Recommendation.}} c and e are o's bowl with less on the right, so all three take their marks from o's geometry:
\begin{{itemize}}\setlength{{\itemsep}}{{0pt}}
\item o: above and below at its bbox middle;
\item c, e: above and below at o's centre carried to their left edge (left edge + half o's width), less {SHIFT_CE};
\item italics: the same, measured across the slant (de-slanted to the bowl's middle) and carried at the style's slant; above marks {LEAN} further left.
\end{{itemize}}
Regular below is decided (anything not centred under the bowl looks wrong), and so is the italic lean of {LEAN} for above marks (by eye, 2026-12-04; the sheet then measured marks on their slanted bounds, which read about 12 too far left and called this lean 25). Pagella, STIX and Brill italic put above marks 9--12 left of below marks (median over a c e o n u v x z), Gentium and Noto 0--3, Junicode mixed. Libertinus's italic precomposed glyphs point the same way, though less consistently: without the lean, composed marks land right of the precomposed accents by more above than below ({evidence}; composed minus precomposed, median over the marks, as in the table). If the lean is kept, it is probably a property of the italic model, to be checked on other round letters (a, d, g, q, u) before it becomes a rule.

\textbf{{Compare with:}} the precomposed glyphs (what HarfBuzz substitutes in running text; aligned under the composed marks, mark by mark), the patch now, and in the italics the recommendation without the lean. Composed marks are set with CGJ, so they are never replaced by a precomposed glyph.

\section*{{Anchors}}
X of the anchor, patch $\to$ recommended (Y unchanged), and how far the composed marks land from the precomposed glyphs' accents (median over the marks that have a precomposed glyph, with their number; de-slanted; negative: left of the precomposed accent).
\par\smallskip
{{\small\begin{{tabular}}{{@{{}}l l r r r r @{{\hspace{{2.5em}}}} r r r r@{{}}}}
 & & \multicolumn{{4}}{{c}}{{above}} & \multicolumn{{4}}{{c}}{{below}} \\
 & & \multicolumn{{2}}{{c}}{{anchor X}} & \multicolumn{{2}}{{c}}{{vs precomposed}} & \multicolumn{{2}}{{c}}{{anchor X}} & \multicolumn{{2}}{{c}}{{vs precomposed}} \\
style & letter & patch & recommended & patch & recommended & patch & recommended & patch & recommended \\ \hline
""")
    f0 = lambda x: "--" if x is None else f"{x:+.0f}"
    for st in STYLES:
        for ch in LETTERS:
            cells = []
            for cls in (0, 2):
                (old, new) = rows[(st, "rec")][(ch, cls)]
                po, n = offs[(st, "patch")][(ch, cls)]
                ro, _ = offs[(st, "rec")][(ch, cls)]
                cells += [str(old[0]), rf"\textbf{{\color{{rec}}{new}}}",
                          f"{f0(po)} ({n})" if n else "--", rf"\textbf{{\color{{rec}}{f0(ro)}}}" if n else "--"]
            L.append(rf"{LABEL[st] if ch == 'c' else ''} & {ch} & " + " & ".join(cells)
                     + (r" \\[3pt]" if ch == "o" else r" \\"))
    L.append(r"\end{tabular}}")
    L.append(r"\par\smallskip{\small Without the lean (italics), above anchor X: "
             + "; ".join(f"{LABEL[st]} " + ", ".join(f"{ch} {rows[(st, 'flat')][(ch, 0)][1]}" for ch in LETTERS)
                         + " (vs precomposed " + ", ".join(f"{f0(offs[(st, 'flat')][(ch, 0)][0])}" for ch in LETTERS) + ")"
                         for st in ITALIC)
             + r".}")

    W = "1.25em"

    def composed(fam, st, cp, marks, size):
        return rf"{{{fam}{SHAPE[st]}\fontsize{{{size}}}{{{size + 12}}}\selectfont " + "".join(
            rf'\makebox[{W}][c]{{\char"{cp:04X}\cgj\char"{m:04X} }}' for m in marks) + "}"

    def pre_row(st, cp, marks, size):
        cells = []
        for m in marks:
            pc = precomposed(cp, m)
            cells.append(rf'\makebox[{W}][c]{{\char"{pc:04X}}}' if pc else rf"\makebox[{W}][c]{{}}")
        return rf"{{\FPatch{SHAPE[st]}\fontsize{{{size}}}{{{size + 12}}}\selectfont " + "".join(cells) + "}"

    def block(st, cls, size):
        out = [r"\begin{tabular}{@{}>{\raggedright}p{3.1cm} l l l@{}}"]
        rowdefs = [("rec", rf"\textbf{{\color{{rec}}recommended}}"), ("pre", "precomposed"), ("patch", r"{\color{dim}patch now}")]
        if st in ITALIC and cls == 0:
            rowdefs.append(("flat", r"{\color{dim}without the lean}"))
        for v, label in rowdefs:
            xs = ""
            if v != "pre":
                key = "rec" if v == "patch" else v
                xs = r"\newline{\scriptsize " + ", ".join(
                    f"{ch} {rows[(st, key)][(ch, cls)][0][0] if v == 'patch' else rows[(st, key)][(ch, cls)][1]}"
                    for ch in LETTERS) + "}"
            cells = [pre_row(st, cp, MARKS[cls], size) if v == "pre" else composed(FAM[v], st, cp, MARKS[cls], size)
                     for cp in LETTERS.values()]
            out.append(label + xs + " & " + " & ".join(cells) + r" \\[8pt]")
        out.append(r"\end{tabular}")
        return "\n".join(out)

    for st in STYLES:
        L.append(rf"\clearpage\section*{{{LABEL[st]}}}")
        L.append(r"Composed marks in the recommended font, the precomposed glyphs under them (an empty cell: no precomposed glyph), then the patch now"
                 + (r" and, above, the recommendation without the lean" if st in ITALIC else "")
                 + r". Under each row label: the anchor X of c, e, o.")
        L.append(r"\subsection*{Above}" + block(st, 0, 18))
        L.append(r"\subsection*{Below}" + block(st, 2, 18))

    few = {0: [0x0302, 0x0304, 0x0301], 2: [0x0323, 0x032D, 0x0330]}
    L.append(r"\clearpage\section*{All styles: recommended, precomposed, patch now}")
    L.append(r"\begin{tabular}{@{}l " + "p{5.9cm} " * 4 + r"@{}}")
    L.append(r" & " + " & ".join(LABEL[st] for st in STYLES) + r" \\[4pt]")
    for cls in (0, 2):
        for v, label in (("rec", rf"\textbf{{\color{{rec}}recommended}}"), ("pre", "precomposed"), ("patch", r"{\color{dim}patch now}")):
            cells = [r"\hspace{0.4em}".join(pre_row(st, cp, few[cls], 14) if v == "pre" else composed(FAM[v], st, cp, few[cls], 14)
                                            for cp in LETTERS.values()) for st in STYLES]
            L.append(label + " & " + " & ".join(cells) + (r" \\[16pt]" if v == "patch" else r" \\[6pt]"))
    L.append(r"\end{tabular}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
