# f_anchor_sheet.py
"""
Test sheet for the above and below anchors of f: tex/f_anchor_test_sheet.tex, run by
run_f_anchor_sheet.py after run_patch_font.py. Above was decided on 2026-12-03 (the counter
apex, curated in all four styles, so the patch row equals it), and below too (stem midline in
roman, counter apex in the italics; the patch rows equal those). Kept as the record.

Above:
Four rules for the anchor X are compared with the patched fonts' anchor, in all four
styles; Y is the patch's (the ascender reference, 885 or 890) in every variant:
    arch apex       the top of the upper arch: the middle of the ink at f's ymax;
    counter apex    the top of the counter under the arch: the X of the highest point
                    of the arch's underside, right of the stem; carried to the
                    anchor's height at the style's slant;
    counter upright the counter apex with the anchor straight above it (no slant;
                    differs from the counter apex only in the italics);
    implied by ḟ    where the composed f + U+0307 puts the dot exactly on the dot of the
                    precomposed ḟ (dot centres matched; the mark's axis carried to the
                    anchor's height at the style's slant).
Semibold italic subtracts K = 150 from each geometric X. Each rule is written to its own
fonts, fonts/*-patch-f{apex,counter,upright,dot}.otf: copies of the patched fonts with
only f's above anchor changed.

Below (Y: the patch's, -110 in roman, the descender reference -319 in the italics, where f
descends into a hook curling left):
    stem midline    the stem's midline on the style's slanted axis (median over y 40-300,
                    below the crossbar), carried to the anchor's height at the slant;
    counter apex    the bottom of the counter over the lower hook: the X of the lowest point
                    of the hook's upper edge, left of the stem, carried at the slant
                    (italics only; in roman, f has no lower hook and the row repeats the
                    stem midline);
    counter upright the anchor straight below the counter apex.
Semibold italic adds 12 (K below = -12). Fonts: fonts/*-patch-fb{stem,counter,upright}.otf,
with only f's below anchor changed.
"""

import unicodedata as ud
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op

from .font_context import FONTS
from .font_naming import save_renamed
from .fontmetrics_helpers import SHIFT_K, SLOPE

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "Semibold italic"}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
# Above marks: symmetric first, then the asymmetric ones; U+0307 is in the main lookup for f (not in data/dot_letters.py).
MARKS = [[0x0307, 0x0308, 0x0304, 0x0306, 0x030A, 0x0303],
         [0x0302, 0x030C, 0x0311, 0x030D, 0x033D, 0x0310],
         [0x0300, 0x0301, 0x030B, 0x030F, 0x0309, 0x0313]]
VARIANTS = {"fapex": "arch apex", "fcounter": "counter apex", "fupright": "counter upright", "fdot": "implied by ḟ"}
# Below marks: symmetric, then asymmetric; U+0323 is in the main lookup for f (excluded from DOT_BELOW).
MARKS_BELOW = [0x0323, 0x0324, 0x0325, 0x0331, 0x032D, 0x032C, 0x032E, 0x032F, 0x0330, 0x0329, 0x031D, 0x031E,
               0x0316, 0x0317, 0x031C, 0x0339, 0x0326, 0x0318]
VARIANTS_BELOW = {"fbstem": "stem midline", "fbcounter": "counter apex", "fbupright": "counter upright"}
OUT = Path("tex/f_anchor_test_sheet.tex")
FDOT = r'\char"1E1F '   # ḟ


def _glyph_path(gs, g):
    p = SkPath()
    gs[g].draw(p.getPen(glyphSet=gs))
    return p


def _cut(path, x0, y0, x1, y1):
    r = SkPath()
    pen = r.getPen()
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return op(path, r, PathOp.INTERSECTION)


def measure(gs, g="f"):
    """{'apex': (x, y), 'counter': (x, y)}: the top of the arch and the top of the counter under it."""
    path = _glyph_path(gs, g)
    x0, y0, x1, y1 = path.bounds
    top = _cut(path, x0 - 1, y1 - 1, x1 + 1, y1 + 1).bounds
    apex = ((top[0] + top[2]) / 2, y1)
    # Arch underside: in each 1-unit column, the bottom of the ink run that starts at the top.
    # Columns whose run goes below 400 are the stem (or the crossbar under it) and are skipped.
    under = {}
    for x in range(int(x0), int(x1) + 1):
        col = _cut(path, x, 400, x + 1, y1 + 1)
        runs = sorted((c.bounds for c in col.contours), key=lambda b: -b[3])
        if not runs:
            continue
        lo = runs[0][1]
        if lo > 401:
            under[x] = lo
    ymax = max(under.values())
    xs = [x for x, y in under.items() if y >= ymax - 1]
    counter = ((min(xs) + max(xs) + 1) / 2, ymax)
    return {"apex": apex, "counter": counter}


def measure_below(gs, slope, g="f"):
    """{'stem': axis X on the slanted axis, 'counter': (x, y) or None}: the stem's midline, and the
    bottom of the counter over the lower hook (the lowest point of the hook's upper edge)."""
    import statistics
    path = _glyph_path(gs, g)
    x0, y0, x1, y1 = path.bounds
    mids = []
    for y in range(40, 301, 20):
        runs = [c.bounds for c in _cut(path, x0 - 1, y, x1 + 1, y + 1).contours]
        r = max(runs, key=lambda b: b[2] - b[0])
        mids.append((r[0] + r[2]) / 2 - y * slope)
    out = {"stem": statistics.median(mids), "counter": None}
    if y0 < -100:
        # In each column, the ink run that starts at the bottom; its top edge. Runs reaching y 0 are the stem.
        low = {}
        for x in range(int(x0), int(x1) + 1):
            rs = sorted((c.bounds for c in _cut(path, x, y0 - 1, x + 1, 0).contours), key=lambda b: b[1])
            if rs and rs[0][3] < -1:
                low[x] = rs[0][3]
        ymin = min(low.values())
        xs = [x for x, y in low.items() if y <= ymin + 1]
        out["counter"] = ((min(xs) + max(xs) + 1) / 2, ymin)
    return out


def _dot_centre(gs, g, above):
    """Centre of the bounds of the contours of g lying entirely above y = above."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    rp = DecomposingRecordingPen(gs)
    gs[g].draw(rp)
    boxes, cur = [], []
    for opname, args in rp.value:
        cur.append((opname, args))
        if opname in ("closePath", "endPath"):
            bp = BoundsPen(None)
            for o, a in cur:
                getattr(bp, o)(*a)
            if bp.bounds and bp.bounds[1] > above:
                boxes.append(bp.bounds)
            cur = []
    return ((min(b[0] for b in boxes) + max(b[2] for b in boxes)) / 2,
            (min(b[1] for b in boxes) + max(b[3] for b in boxes)) / 2)


def _bounds(gs, g):
    bp = BoundsPen(gs)
    gs[g].draw(bp)
    return bp.bounds


def _subtable(font, lookup_index):
    return font["GPOS"].table.LookupList.Lookup[lookup_index].SubTable[0]


def write_f_anchor_sheet():
    rows, meas, fdot = {}, {}, {}
    for st in STYLES:
        meta = FONTS[st + "_patch"]
        t = SLOPE[st]
        K = SHIFT_K.get(st, {}).get("0", 0)
        base = TTFont(str(meta["path"]))
        gs = base.getGlyphSet()
        sub = _subtable(base, meta["lookup_index"])
        a = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index("f")].BaseAnchor[0]
        ax, ay = a.XCoordinate, a.YCoordinate
        m = meas[st] = measure(gs)
        # implied by ḟ: the composed dot's centre, with the current anchor, against the precomposed dot's
        mr = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index("uni0307")].MarkAnchor
        db = _bounds(gs, "uni0307")
        comp = (ax - mr.XCoordinate + (db[0] + db[2]) / 2, ay - mr.YCoordinate + (db[1] + db[3]) / 2)
        pd = fdot[st] = _dot_centre(gs, "uni1E1F", _bounds(gs, "f")[3] - 5)
        implied = ax + (pd[0] - comp[0]) - (pd[1] - comp[1]) * t

        def slanted(p):
            return p[0] + (ay - p[1]) * t - K
        xs = {"patch": ax,
              "fapex": slanted(m["apex"]),
              "fcounter": slanted(m["counter"]),
              "fupright": m["counter"][0] - K,
              "fdot": implied}
        rows[st] = {v: round(x) for v, x in xs.items()}
        rows[st]["y"] = ay
        for v in VARIANTS:
            f = TTFont(str(meta["path"]))
            s = _subtable(f, meta["lookup_index"])
            s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index("f")].BaseAnchor[0].XCoordinate = rows[st][v]
            out = meta["path"].with_name(f"{meta['path'].stem}-{v}.otf")
            save_renamed(f, out)
            print(f"wrote {out}")
        print(f"[{st}] f above: " + ", ".join(f"{k} {rows[st][k]}" for k in ("patch", *VARIANTS)) + f"; y {ay}")

    def fam_files(suffix):
        return {st: FONTS[st + "_patch"]["path"].with_name(f"{FONTS[st + '_patch']['path'].stem}{suffix}.otf").name
                for st in STYLES}

    FAM = {"patch": r"\FPatch", "fapex": r"\FApex", "fcounter": r"\FCounter", "fupright": r"\FUpright", "fdot": r"\FDot"}
    L = [r"""% Generated by run_f_anchor_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{longtable}\usepackage{array}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{3pt}
\setmainfont{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]
\newcommand{\cgj}{\char"034F }
\definecolor{dim}{RGB}{110,110,110}"""]
    for key, fam in FAM.items():
        fs = fam_files("" if key == "patch" else f"-{key}")
        L.append(rf"\newfontfamily{fam}[Path=../fonts/, UprightFont={fs['regular']}, BoldFont={fs['semibold']}, "
                 rf"ItalicFont={fs['italic']}, BoldItalicFont={fs['semibold_italic']}]{{Libertinus {key}}}")
    L.append(r"""\begin{document}
\section*{Test sheet: the above anchor of f}
Decided 2026-12-03: the counter apex, in all four styles (the patch row equals it). The question was: where above f do marks go? Libertinus has no designer anchor for f above; regular's is curated (``apex of f''), the others are stage 6's candidate, which is known to be wrong.
The only evidence in the font is the precomposed \char"1E1F. Columns, each a copy of the patched fonts with only f's above anchor changed (Y unchanged, the ascender reference):
\begin{description}\setlength{\itemsep}{0pt}
\item[patch] the patched font now;
\item[arch apex] the top of the upper arch: the middle of the ink at f's highest point, carried to the anchor's height at the style's slant;
\item[counter apex] the top of the counter under the arch: the X of the highest point of the arch's underside, right of the stem, carried at the style's slant;
\item[counter upright] the anchor straight above the counter apex (the same as counter apex in roman);
\item[implied by \char"1E1F] where the composed f\,+\,U+0307 puts the dot exactly on the dot of \char"1E1F\ (dot centres matched; the mark's axis carried to the anchor's height at the slant).
\end{description}
Semibold italic subtracts K = 150 from each geometric X. Marks composed with CGJ: twelve symmetric, then six asymmetric (grave, acute, double acute, double grave, hook above, comma above).

\section*{Measurements}
{\small\begin{tabular}{@{}l r r r r r r l@{}}
style & patch & arch apex & counter apex & counter upright & implied by \char"1E1F & anchor y & measured on f (x@y) \\ \hline
""")
    for st in STYLES:
        r, m = rows[st], meas[st]
        L.append(rf"{LABEL[st]} & {r['patch']} & {r['fapex']} & {r['fcounter']} & {r['fupright']} & {r['fdot']} & {r['y']} & "
                 rf"{{\scriptsize arch apex {m['apex'][0]:.0f}@{m['apex'][1]:.0f}; counter apex {m['counter'][0]:.0f}@{m['counter'][1]:.0f}; "
                 rf"{FDOT}dot centre {fdot[st][0]:.0f}@{fdot[st][1]:.0f}}} \\")
    L.append(r"\end{tabular}}")

    def sample(fam, st, marks, size=20):
        out = "".join(rf'\makebox[1.25em][c]{{\char"0066\cgj\char"{mk:04X} }}' for mk in marks)
        return rf"{{{fam}{SHAPE[st]}\fontsize{{{size}}}{{{size + 8}}}\selectfont {out}}}"

    cols = ("patch", *VARIANTS)
    names = {"patch": "patch", **VARIANTS}
    names["fdot"] = "implied by " + FDOT
    allmarks = [m for row in MARKS for m in row]
    for st in STYLES:
        L.append(rf"\clearpage\section*{{{LABEL[st]}}}")
        L.append(r"Each row: f with every mark (" + " ".join(f"U+{m:04X}" for m in allmarks)
                 + rf"), then {FDOT}\ from the patched font. The marks are in the same place in every row, so a column compares one mark across the rules.")
        L.append(r"\par\bigskip")
        L.append(r"\begin{tabular}{@{}p{2.6cm} l@{}}")
        for v in cols:
            head = rf"{names[v]}\newline{{\scriptsize ({rows[st][v]}, {rows[st]['y']})}}"
            pre = rf"\makebox[2em][c]{{}}{{\FPatch{SHAPE[st]}\fontsize{{24}}{{30}}\selectfont {FDOT}}}"
            L.append(head + " & " + sample(FAM[v], st, allmarks, 24) + pre + r" \\[22pt]")
        L.append(r"\end{tabular}")
    # all styles side by side, one variant per row, a few marks
    L.append(r"\clearpage\section*{All styles, side by side}")
    few = [0x0307, 0x0308, 0x0303, 0x0302, 0x0301, 0x0300]
    L.append(r"\begin{longtable}{@{}p{2.3cm} p{5.9cm} p{5.9cm} p{5.9cm} p{5.9cm}@{}}")
    L.append(r" & " + " & ".join(LABEL[st] for st in STYLES) + r" \\[4pt] \endhead")
    for v in cols:
        cells = [sample(FAM[v], st, few, 18) + rf"\newline{{\scriptsize ({rows[st][v]}, {rows[st]['y']})}}" for st in STYLES]
        L.append(names[v] + " & " + " & ".join(cells) + r" \\[6pt]")
    L.append(r"precomposed & " + " & ".join(rf"{{\FPatch{SHAPE[st]}\fontsize{{18}}{{26}}\selectfont {FDOT}}}" for st in STYLES) + r" \\")
    L.append(r"\end{longtable}")
    # Below
    brows, bmeas = {}, {}
    for st in STYLES:
        meta = FONTS[st + "_patch"]
        t = SLOPE[st]
        Kb = SHIFT_K.get(st, {}).get("2", 0)
        base = TTFont(str(meta["path"]))
        sub = _subtable(base, meta["lookup_index"])
        a = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index("f")].BaseAnchor[2]
        ax, ay = a.XCoordinate, a.YCoordinate
        m = bmeas[st] = measure_below(base.getGlyphSet(), t)
        stem = m["stem"] + ay * t - Kb
        c = m["counter"]
        xs = {"patch": ax, "fbstem": stem,
              "fbcounter": c[0] + (ay - c[1]) * t - Kb if c else stem,
              "fbupright": c[0] - Kb if c else stem}
        brows[st] = {v: round(x) for v, x in xs.items()}
        brows[st]["y"] = ay
        for v in VARIANTS_BELOW:
            f = TTFont(str(meta["path"]))
            s = _subtable(f, meta["lookup_index"])
            s.BaseArray.BaseRecord[s.BaseCoverage.glyphs.index("f")].BaseAnchor[2].XCoordinate = brows[st][v]
            out = meta["path"].with_name(f"{meta['path'].stem}-{v}.otf")
            save_renamed(f, out)
            print(f"wrote {out}")
        print(f"[{st}] f below: " + ", ".join(f"{k} {brows[st][k]}" for k in ("patch", *VARIANTS_BELOW)) + f"; y {ay}")
    BFAM = {"patch": r"\FPatch", "fbstem": r"\FBStem", "fbcounter": r"\FBCounter", "fbupright": r"\FBUpright"}
    for key, fam in BFAM.items():
        if key == "patch":
            continue
        fs = fam_files(f"-{key}")
        L.append(rf"\newfontfamily{fam}[Path=../fonts/, UprightFont={fs['regular']}, BoldFont={fs['semibold']}, "
                 rf"ItalicFont={fs['italic']}, BoldItalicFont={fs['semibold_italic']}]{{Libertinus {key}}}")
    L.append(r"""\clearpage\section*{f below}
Decided 2026-12-03: the stem midline in roman, the counter apex in the italics (the patch rows equal them). Roman f stands on the baseline; italic f descends to $-$238 and ends in a hook curling left. Each row is a copy of the patched fonts with only f's below anchor changed (Y unchanged: $-$110 in roman, $-$319 in the italics):
\begin{description}\setlength{\itemsep}{0pt}
\item[patch] the patched font now (regular: curated under the stem; italic and semibold italic: curated, ``below anchor''; semibold: stage 6's candidate);
\item[stem midline] the stem's midline on the style's slanted axis (y 40--300, below the crossbar), carried to the anchor's height at the slant;
\item[counter apex] the bottom of the counter over the lower hook: the X of the lowest point of the hook's upper edge, left of the stem, carried at the slant (italics only; in roman the row repeats the stem midline);
\item[counter upright] the anchor straight below the counter apex.
\end{description}
Semibold italic adds 12 (K below = $-$12). Marks composed with CGJ: """ + " ".join(f"U+{m:04X}" for m in MARKS_BELOW) + r""" (twelve symmetric, then grave and acute below, the half rings, comma below, left tack).

{\small\begin{tabular}{@{}l r r r r r l@{}}
style & patch & stem midline & counter apex & counter upright & anchor y & measured on f \\ \hline
""")
    for st in STYLES:
        r, m = brows[st], bmeas[st]
        cm = f"; counter apex {m['counter'][0]:.0f}@{m['counter'][1]:.0f}" if m["counter"] else ""
        L.append(rf"{LABEL[st]} & {r['patch']} & {r['fbstem']} & {r['fbcounter']} & {r['fbupright']} & {r['y']} & "
                 rf"{{\scriptsize stem axis (x at y 0) {m['stem']:.0f}{cm}}} \\")
    L.append(r"\end{tabular}}")
    bnames = {"patch": "patch", **VARIANTS_BELOW}
    for st in STYLES:
        L.append(rf"\clearpage\section*{{f below: {LABEL[st]}}}")
        L.append(r"\begin{tabular}{@{}p{2.6cm} l@{}}")
        for v in ("patch", *VARIANTS_BELOW):
            head = rf"{bnames[v]}\newline{{\scriptsize ({brows[st][v]}, {brows[st]['y']})}}"
            L.append(head + " & " + sample(BFAM[v], st, MARKS_BELOW, 24) + r" \\[30pt]")
        L.append(r"\end{tabular}")
    L.append(r"\clearpage\section*{f below: all styles, side by side}")
    fewb = [0x0323, 0x0324, 0x0331, 0x032D, 0x0330, 0x0326]
    L.append(r"\begin{longtable}{@{}p{2.3cm} p{5.9cm} p{5.9cm} p{5.9cm} p{5.9cm}@{}}")
    L.append(r" & " + " & ".join(LABEL[st] for st in STYLES) + r" \\[4pt] \endhead")
    for v in ("patch", *VARIANTS_BELOW):
        cells = [sample(BFAM[v], st, fewb, 18) + rf"\newline{{\scriptsize ({brows[st][v]}, {brows[st]['y']})}}" for st in STYLES]
        L.append(bnames[v] + " & " + " & ".join(cells) + r" \\[16pt]")
    L.append(r"\end{longtable}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return rows, meas
