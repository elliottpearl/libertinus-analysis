# bd_anchor_sheet.py
"""
Status: overridden 2026-12-17 by the rounded letter rule (rounded_letter_rule_test_sheet.pdf, stage 7c); the PDF
keeps the patch of 2026-12-03, with a status page in front (added 2026-12-17). Resolved 2026-12-03, kept as the
record of the decisions.

Test sheet for the above and below anchors of b and d: tex/bd_anchor_test_sheet.tex,
run by run_bd_anchor_sheet.py after run_patch_font.py.

Two rules are compared with the patched fonts' anchors, in all four styles:
    counter axis  midway between the centre of the stem and the centre of the bowl's
               far stroke, on each horizontal cut at y 120, 140, ... 320, median over the
               cuts (the counter's middle and the outer edges' middle agree with it within
               4 units); measured and carried at the style's slant, not the counter's own
               lean (italic 17-18°, semibold italic 14-15°);
    extremum   above: the top of the bowl's arch (the middle of the bowl's ink at the
               first height below the x-height where the bowl appears beside the stem);
               below: the lowest point of the bowl (the same, from the bottom up).
Positions are taken on the slanted axis (x - y tan) and carried to the anchor's own Y
(unchanged), less K in semibold italic. Each rule is written to its own fonts,
fonts/*-patch-bdmid.otf and fonts/*-patch-bdext.otf, copies of the patched fonts with only
the anchors of b and d changed; the bdmid fonts also put the letters built on b and d that
italic does not inherit from them (DERIVED) on their own counter axis, for part 2 of the sheet.
"""

import statistics
import unicodedata as ud
from pathlib import Path

from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op

from .font_context import FONTS
from .font_naming import save_renamed
from .fontmetrics_helpers import SHIFT_K, SLOPE

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "Semibold italic"}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
# Dots are left out: the dot lookup (stage 9b) places U+0307 and U+0323 on b and d.
MARKS = {0: [0x0304, 0x0302, 0x030C, 0x0308, 0x0303],
         2: [0x0331, 0x032D, 0x0325, 0x0330, 0x0324]}
VARIANTS = {"bdmid": "counter axis", "bdext": "extremum"}
OUT = Path("tex/bd_anchor_test_sheet.tex")


def _slice(glyphset, glyph, y, slope):
    """Ink intervals of glyph at height y, in sheared coordinates, left to right."""
    p = SkPath()
    glyphset[glyph].draw(p.getPen(glyphSet=glyphset))
    r = SkPath()
    pen = r.getPen()
    pen.moveTo((-1000, y)); pen.lineTo((2000, y)); pen.lineTo((2000, y + 1)); pen.lineTo((-1000, y + 1)); pen.closePath()
    cut = op(p, r, PathOp.INTERSECTION)
    return sorted((c.bounds[0] - y * slope, c.bounds[2] - y * slope) for c in cut.contours)


def measure(glyphset, letter, slope, stem_left=None):
    """
    {rule: axis position} for b or d, or a letter built on one (glyph name; stem_left says which):
    counter axis; arch top; lowest point of the bowl (None where not found).
    """
    if stem_left is None:
        stem_left = letter == "b"
    pairs = [s for s in (_slice(glyphset, letter, y, slope) for y in range(120, 340, 20)) if len(s) == 2]
    mid = statistics.median((a0 + a1 + b0 + b1) / 4 for (a0, a1), (b0, b1) in pairs)
    stem = 0 if stem_left else 1              # b: stem left of the bowl; d: right
    stem_lo = statistics.median(s[stem][0] for s in pairs)
    stem_hi = statistics.median(s[stem][1] for s in pairs)

    def bowl(y):
        segs = [s for s in _slice(glyphset, letter, y, slope)
                if not (s[0] <= stem_hi + 1 and s[1] >= stem_lo - 1)]   # not the stem
        segs = [s for s in segs if (s[0] > stem_hi if stem_left else s[1] < stem_lo)]
        return (segs[0][0] + segs[0][1]) / 2 if segs else None

    top = next((x for x in (bowl(y) for y in range(470, 380, -2)) if x is not None), None)
    low = next((x for x in (bowl(y) for y in range(-20, 60, 2)) if x is not None), None)
    return {"mid": mid, "top": top, "low": low}


# Letters built on b and d (data/derived_letters.py) that italic does not inherit from them
# (2026-12-01): code point -> (base letter, glyph name)
DERIVED = {0x0180: ("b", "uni0180"), 0x0183: ("b", "uni0183"), 0x018C: ("d", "uni018C"),
           0x0221: ("d", "uni0221"), 0x0256: ("d", "uni0256")}


def _record(font, lookup_index, glyph):
    sub = font["GPOS"].table.LookupList.Lookup[lookup_index].SubTable[0]
    return sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(glyph)].BaseAnchor


def write_bd_anchor_sheet():
    rows = {}   # (style, letter, cls) -> {variant: (x, y)}
    meas = {}
    for st in STYLES:
        meta = FONTS[st + "_patch"]
        t = SLOPE[st]
        K = {c: SHIFT_K.get(st, {}).get(str(c), 0) for c in (0, 2)}
        fonts = {v: TTFont(str(meta["path"])) for v in VARIANTS}
        base = TTFont(str(meta["path"]))
        gs = base.getGlyphSet()
        for letter in "bd":
            m = meas[(st, letter)] = measure(gs, letter, t)
            for c in (0, 2):
                a = _record(base, meta["lookup_index"], letter)[c]
                x, y = a.XCoordinate, a.YCoordinate
                axis = {"patch": x + K[c] - y * t,
                        "bdmid": m["mid"],
                        "bdext": m["top"] if c == 0 else m["low"]}
                rows[(st, letter, c)] = {v: (round(axis[v] + y * t - K[c]), y, round(axis[v])) for v in axis}
                for v, f in fonts.items():
                    _record(f, meta["lookup_index"], letter)[c].XCoordinate = rows[(st, letter, c)][v][0]
        # The letters built on b and d: their own counter axis in the bdmid fonts (the bdext fonts keep the patch's)
        import json
        prov = json.loads(Path(f"data/anchor_provenance/{st}.json").read_text(encoding="utf-8"))
        for cp, (bl, g) in DERIVED.items():
            m = meas[(st, g)] = measure(gs, g, t, stem_left=(bl == "b"))
            for c in (0, 2):
                a = _record(base, meta["lookup_index"], g)[c]
                x, y = a.XCoordinate, a.YCoordinate
                axis = {"patch": x + K[c] - y * t, "bdmid": m["mid"]}
                rows[(st, g, c)] = {v: (round(axis[v] + y * t - K[c]), y, round(axis[v])) for v in axis}
                rows[(st, g, c)]["owner"] = prov.get(g, {}).get(str(c), "?")
                _record(fonts["bdmid"], meta["lookup_index"], g)[c].XCoordinate = rows[(st, g, c)]["bdmid"][0]
        for v, f in fonts.items():
            out = meta["path"].with_name(f"{meta['path'].stem}-{v}.otf")
            save_renamed(f, out)
            print(f"wrote {out}")

    def fam_files(suffix):
        return {st: FONTS[st + "_patch"]["path"].with_name(f"{FONTS[st + '_patch']['path'].stem}{suffix}.otf").name
                for st in STYLES}

    L = [r"""% Generated by run_bd_anchor_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{longtable}\usepackage{array}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{3pt}
\setmainfont{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]
\newcommand{\cgj}{\char"034F }
\definecolor{dim}{RGB}{110,110,110}"""]
    for key, suffix in (("FPatch", ""), ("FMid", "-bdmid"), ("FExt", "-bdext")):
        fs = fam_files(suffix)
        L.append(rf"\newfontfamily\{key}[Path=../fonts/, UprightFont={fs['regular']}, BoldFont={fs['semibold']}, "
                 rf"ItalicFont={fs['italic']}, BoldItalicFont={fs['semibold_italic']}]{{Libertinus {key}}}")
    L.append(r"""\begin{document}
\section*{Test sheet: the above and below anchors of b and d}
\textbf{Status: resolved, no open issues (2026-12-03).} Part 1 was decided on 2026-12-01 (b and d on the counter axis, above and below, in all four styles); part 2 on 2026-12-03 (italic \char"0180\ \char"0183\ \char"018C\ \char"0221\ \char"0256\ curated on their own counter axis, except \char"0183\ \char"018C\ above, which keep stage 6's candidate). The sheet is kept as the record of those decisions.

Decided 2026-12-01: the counter axis, above and below, in all four styles (now in the patch, so its column equals ``counter axis''; called ``bowl mid'' until 2026-12-03). Part 2 (last pages): the letters built on b and d that italic does not inherit from them.

Part 1. The two questions were: (1) above b and d, the counter axis or the top of the bowl's arch; (2) below b, the counter axis or the bowl's lowest point
(where the designer's \char"1E05\ \char"1E07\ put the dot and macron in three styles). Below d is shown too: the designer's \char"1E0D\ \char"1E0F\ in regular put the marks on the counter axis.
One table per letter and side, one row per style; the marks are composed with CGJ (U+0307 and U+0323 are left out: the dot lookup places them):
\begin{description}\setlength{\itemsep}{0pt}
\item[patch] the patched font now;
\item[counter axis] the anchor X on the counter's axis, above and below: on each horizontal cut at y 120, 140, \dots\ 320, the point midway between the centre of the stem and the centre of the bowl's far stroke; the median over the cuts, measured on the style's slanted axis and carried at that slant to the anchor's height (the centre of the x-height body, as on o; serifs, ascender and sidebearings do not count);
\item[extremum] above: the top of the bowl's arch; below: the lowest point of the bowl;
\item[precomposed] below only: the designer's precomposed letters, each in the position of the composed mark it matches, then the dot below, \char"1E05\ \char"1E0D, last (\char"1E07\ \char"1E0F: macron below; \char"1E13: circumflex below, which the designer places differently and is weak evidence). Above there are none: \char"1E03\ \char"1E0B\ have the dot at the x-height beside the ascender.
\end{description}
Under each sample: the anchor's (x, y) and its position on the slanted axis (with K added back in semibold italic), which is what the three rows compare.
In the variant fonts only b and d change in part 1; in part 2 the counter-axis fonts also put \char"0180\ \char"0183\ \char"018C\ \char"0221\ \char"0256\ on their own counter axis.
""")
    def sample(fam, st, letter, marks, precomposed=False):
        out = ""
        for mk in marks:
            if precomposed:
                pc = ud.normalize("NFC", letter + chr(mk))
                s = rf'\char"{ord(pc):04X} ' if len(pc) == 1 else ""
            else:
                s = rf'\char"{ord(letter):04X}\cgj\char"{mk:04X} '
            out += rf"\makebox[1.2em][c]{{{s}}}"
        return rf"{{{fam}{SHAPE[st]}\fontsize{{20}}{{26}}\selectfont {out}}}"

    COLS = (("patch", r"\FPatch", "patch"), ("bdmid", r"\FMid", "counter axis"), ("bdext", r"\FExt", "extremum"))
    for letter in "bd":
        for c in (0, 2):
            side = "above" if c == 0 else "below"
            ext = "arch top" if c == 0 else "lowest point"
            L.append(rf"\section*{{{letter} {side}}}")
            spec = (r"@{}p{2.4cm} p{6.3cm} p{6.3cm} p{6.3cm}@{}" if c == 0 else r"@{}p{2.2cm} p{5.8cm} p{5.8cm} p{5.8cm} p{5.3cm}@{}")
            L.append(r"\begin{longtable}{" + spec + "}")
            L.append(rf" & patch & counter axis & {ext}" + (r" & precomposed" if c == 2 else "") + r" \\ \hline \endhead")
            for st in STYLES:
                r = rows[(st, letter, c)]
                mm = meas[(st, letter)]
                cells = []
                for key, fam, _ in COLS:
                    x, y, ax = r[key]
                    cells.append(sample(fam, st, letter, MARKS[c]) + rf"\newline{{\scriptsize ({x}, {y}) \textcolor{{dim}}{{axis {ax}}}}}")
                if c == 2:
                    cells.append(sample(r"\FPatch", st, letter, MARKS[c] + [0x0323], precomposed=True))
                head = (rf"{LABEL[st]}\newline{{\tiny\color{{dim}} axis: counter axis {mm['mid']:.0f}, "
                        rf"arch top {mm['top']:.0f}, lowest point {mm['low']:.0f}}}")
                L.append(head + " & " + " & ".join(cells) + r" \\[6pt]")
            L.append(r"\end{longtable}")
    # Part 2: the letters built on b and d
    L.append(r"""\clearpage\section*{Part 2: letters built on b and d}
In regular, semibold and semibold italic these letters inherit b's or d's anchor (stage 8: derived), moved by the fit of b or d inside them, so they now follow its counter axis.
In italic, which draws them apart from b and d, the fit falls short (under 80\%; \char"0221\ \char"0256\ below: a stem match, whose tail rule took the candidate), so since 2026-12-03 each is curated on its own counter axis, except \char"0183\ \char"018C\ above, which keep stage 6's candidate (the lane middle, which takes in the top bar).
Columns: the patch now, with the anchor's owner; the letter's own counter axis (y 120--320, on the slanted axis), as for b and d; and the base letter in the patch, for comparison.
All four styles are shown, so that italic can be compared with the styles that inherit.""")
    for cp, (bl, g) in DERIVED.items():
        for c in (0, 2):
            side = "above" if c == 0 else "below"
            L.append(rf'\subsection*{{\char"{cp:04X}\ {side} (on {bl})}}')
            L.append(r"\begin{longtable}{@{}p{2.4cm} p{6.3cm} p{6.3cm} p{6.3cm}@{}}")
            L.append(rf" & patch & counter axis & {bl} (patch) \\ \hline \endhead")
            for st in STYLES:
                rr = rows[(st, g, c)]
                cells = []
                for key, fam in (("patch", r"\FPatch"), ("bdmid", r"\FMid")):
                    x, y, ax = rr[key]
                    own = rf" {rr['owner']}" if key == "patch" else ""
                    cells.append(sample(fam, st, chr(cp), MARKS[c]) + rf"\newline{{\scriptsize ({x}, {y}) \textcolor{{dim}}{{axis {ax}{own}}}}}")
                bx, by, bax = rows[(st, bl, c)]["patch"]
                cells.append(sample(r"\FPatch", st, bl, MARKS[c]) + rf"\newline{{\scriptsize ({bx}, {by}) \textcolor{{dim}}{{axis {bax}}}}}")
                head = rf"{LABEL[st]}\newline{{\tiny\color{{dim}} axis: counter axis {meas[(st, g)]['mid']:.0f}}}"
                L.append(head + " & " + " & ".join(cells) + r" \\[6pt]")
            L.append(r"\end{longtable}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return rows, meas
