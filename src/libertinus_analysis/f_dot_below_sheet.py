# f_dot_below_sheet.py
"""
Test sheet for the marks below the letters whose descender curls left into a hook:
the f family (f ſ ẜ ẝ, descending in the italics only; ƒ in every style) and the j family
(j ȷ ɉ ɟ ʄ ʝ, in every style). tex/f_dot_below_test_sheet.tex, run by
run_f_dot_below_sheet.py after run_patch_font.py.

Decided 2026-12-22: every below mark, the dot included, goes under the hook (not the dot alone
at the baseline beside the stem); ſ ẜ ẝ take f's anchor in the italics. Open: one rule for X
on every letter of both families.

Libertinus rows, each a copy of the patched fonts with only these letters' below anchor X
changed (Y is the patch's):
    original        the release (fonts/LibertinusSerif-*.otf);
    patch           the patched font now;
    counter apex    f's rule (2026-12-03): the X of the lowest point of the hook's upper edge,
                    carried at the slant to the anchor's height, plus 12 in semibold italic
                    (K below = -12); fonts/*-patch-fdcounter.otf;
    halfway         halfway between the counter apex and the stem's axis (both carried to the
                    anchor's height at the slant), where the designer's roman j sits;
                    fonts/*-patch-fdhalf.otf.
Comparison fonts are drawn in the matching style (Gentium Plus, Noto Serif, Junicode Two Beta,
STIX Two Text, TeX Gyre Pagella); Brill is measured in memory and never drawn.
"""

from pathlib import Path

import math

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_naming import save_renamed
from .fontmetrics_helpers import SHIFT_K, SLOPE
from .f_anchor_sheet import measure_below
from .font_patching_inherit import find_mark_to_base_subtables, glyph_segments

STYLES = ["italic", "semibold_italic", "regular", "semibold"]
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "Semibold italic"}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
F_FAMILY = [0x0066, 0x017F, 0x1E9C, 0x1E9D, 0x0192]
J_FAMILY = [0x006A, 0x0237, 0x0249, 0x025F, 0x0284, 0x029D]
FAMILIES = [("f family", F_FAMILY), ("j family", J_FAMILY)]
CPS = F_FAMILY + J_FAMILY
MARKS = [0x0323, 0x0331, 0x0330, 0x0325]   # dot, macron, tilde, ring below
OUT = Path("tex/f_dot_below_test_sheet.tex")
VARIANTS = {"fdcounter": "counter apex", "fdhalf": "halfway"}

# comparison fonts: file per style; Brill is measured only
COMP = {
    "Gentium Plus": ("GentiumPlus-{}.ttf", {"regular": "Regular", "italic": "Italic", "semibold": "Bold", "semibold_italic": "BoldItalic"}),
    "Noto Serif": ("NotoSerif-{}.ttf", {"regular": "Regular", "italic": "Italic", "semibold": "Bold", "semibold_italic": "BoldItalic"}),
    "Junicode": ("JunicodeTwoBeta-{}.otf", {"regular": "Regular", "italic": "Italic", "semibold": "Bold", "semibold_italic": "BoldItalic"}),
    "STIX Two": ("STIXTwoText-{}.ttf", {"regular": "Regular", "italic": "Italic", "semibold": "Bold", "semibold_italic": "BoldItalic"}),
    "Pagella": ("texgyrepagella-{}.otf", {"regular": "regular", "italic": "italic", "semibold": "bold", "semibold_italic": "bolditalic"}),
    "Brill": ("Brill-{}.ttf", {"regular": "Roman", "italic": "Italic", "semibold": "Bold", "semibold_italic": "BoldItalic"}),
}
DRAWN = ["Gentium Plus", "Noto Serif", "Junicode", "STIX Two", "Pagella"]
FAMCMD = {"Gentium Plus": r"\CGentium", "Noto Serif": r"\CNoto", "Junicode": r"\CJunicode", "STIX Two": r"\CStix", "Pagella": r"\CPagella"}


# ------------------------------------------------------------
# Measuring a font: where the dot below goes on each letter
# ------------------------------------------------------------

def survey(path, cps=CPS, mark=0x0323):
    """{cp: dict(where, dx, anchored)} in units per 1000. Under the hook, dx = dot centre minus the counter apex,
    carried at the slant to the dot's centre; elsewhere, dot centre minus the stem's middle just above the baseline."""
    tt = TTFont(str(path))
    scale = 1000 / tt["head"].unitsPerEm
    gs, order, cmap = tt.getGlyphSet(), tt.getGlyphOrder(), tt.getBestCmap()
    slope = math.tan(math.radians(-tt["post"].italicAngle))
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    out = {}
    for cp in cps:
        if cp not in cmap:
            out[cp] = None
            continue
        g = cmap[cp]
        bp = BoundsPen(gs)
        gs[g].draw(bp)
        ymin = bp.bounds[1]
        yc = 5 / scale   # just above the baseline (a crossing exactly at 0 may be an on-curve point)
        xs = sorted(x0 + (x1 - x0) * (yc - y0) / (y1 - y0)
                    for (x0, y0), (x1, y1) in glyph_segments(gs, g) if (y0 < yc) != (y1 < yc))
        stem = (xs[0] + xs[-1]) / 2 if xs else (bp.bounds[0] + bp.bounds[2]) / 2
        buf = hb.Buffer()
        buf.add_str(chr(cp) + chr(mark))
        buf.guess_segment_properties()
        hb.shape(font, buf)
        infos = list(zip(buf.glyph_infos, buf.glyph_positions))
        if len(infos) < 2:
            out[cp] = None
            continue
        (i0, p0), (i, p) = infos[:2]
        mb = BoundsPen(gs)
        gs[order[i.codepoint]].draw(mb)
        x0, y0, x1, y1 = mb.bounds
        cx = (x0 + x1) / 2 + p0.x_advance + p.x_offset
        top = y1 + p.y_offset
        descends = ymin < -100
        where = ("hook" if top < ymin + 30 else "stem") if descends else "under"
        dx = cx - stem
        if where == "hook":
            apex = measure_below(gs, slope, g)["counter"]
            if apex is not None:
                dx = cx - (apex[0] + ((y0 + y1) / 2 + p.y_offset - apex[1]) * slope)
        out[cp] = dict(where=where, dx=round(dx * scale), anchored=bool(p.x_offset or p.y_offset))
    return out


# ------------------------------------------------------------
# Variant fonts
# ------------------------------------------------------------

def _subtable(font, lookup_index):
    return find_mark_to_base_subtables(font, lookup_index)[0]


def _below(font, lookup_index, glyph):
    sub = _subtable(font, lookup_index)
    bc = sub.BaseCoverage.glyphs
    if glyph not in bc:
        return None
    a = sub.BaseArray.BaseRecord[bc.index(glyph)].BaseAnchor
    a = a[2] if len(a) > 2 else None
    return (a.XCoordinate, a.YCoordinate) if a is not None else None


def rule_x(font, style, lookup_index):
    """{cp: {'patch': (x, y), 'fdcounter': x, 'fdhalf': x}} for each letter with a hook in this style."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    slope, k = SLOPE[style], SHIFT_K.get(style, {}).get("2", 0)
    out = {}
    for cp in CPS:
        g = cmap.get(cp)
        cur = _below(font, lookup_index, g) if g else None
        if cur is None:
            continue
        m = measure_below(gs, slope, g)
        out[cp] = {"patch": cur}
        if m["counter"] is None:
            continue
        cx, cy = m["counter"]
        y = cur[1]
        apex = cx + (y - cy) * slope
        stem = m["stem"] + y * slope
        out[cp]["fdcounter"] = round(apex - k)
        out[cp]["fdhalf"] = round((apex + stem) / 2 - k)
    return out


def write_variants(style):
    meta = FONTS[style + "_patch"]
    path, main = meta["path"], meta["lookup_index"]
    rules = rule_x(TTFont(str(path)), style, main)
    for v in VARIANTS:
        f = TTFont(str(path))
        cmap = f.getBestCmap()
        sub = _subtable(f, main)
        for cp, r in rules.items():
            if v in r:
                sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(cmap[cp])].BaseAnchor[2].XCoordinate = r[v]
        save_renamed(f, path.with_name(f"{path.stem}-{v}.otf"))
    return rules


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------

def _c(cp):
    return f'\\char"{cp:04X}'


def _sample(fam, style, cp, size=24):
    s = r"\,".join(f"{_c(cp)}{_c(m)}" for m in MARKS)
    return rf"{{{fam}{SHAPE[style]}\fontsize{{{size}}}{{{size + 6}}}\selectfont {s}}}"


def write_f_dot_below_sheet():
    root = Path("fonts")
    rules = {st: write_variants(st) for st in STYLES}
    surveys = {}
    for st in STYLES:
        surveys[st] = {"Libertinus original": survey(FONTS[st]["path"]),
                       "Libertinus patch": survey(FONTS[st + "_patch"]["path"])}
        for name, (pat, files) in COMP.items():
            surveys[st][name] = survey(root / pat.format(files[st]))

    def fam_files(suffix):
        return {st: FONTS[st + "_patch"]["path"].with_name(f"{FONTS[st + '_patch']['path'].stem}{suffix}.otf").name
                for st in STYLES}

    L = [r"""% Generated by run_f_dot_below_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{longtable}\usepackage{array}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{3pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\definecolor{dim}{RGB}{110,110,110}
\newfontfamily\FOrig[Path=../fonts/, UprightFont=LibertinusSerif-Regular.otf, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]{Libertinus original}"""]
    fams = {"patch": r"\FPatch", "fdcounter": r"\FCounter", "fdhalf": r"\FHalf"}
    for v, cmd in fams.items():
        fs = fam_files("" if v == "patch" else f"-{v}")
        L.append(rf"\newfontfamily{cmd}[Path=../fonts/, UprightFont={fs['regular']}, BoldFont={fs['semibold']}, "
                 rf"ItalicFont={fs['italic']}, BoldItalicFont={fs['semibold_italic']}]{{Libertinus {v}}}")
    for name in DRAWN:
        pat, files = COMP[name]
        L.append(rf"\newfontfamily{FAMCMD[name]}[Path=../fonts/, UprightFont={pat.format(files['regular'])}, "
                 rf"BoldFont={pat.format(files['semibold'])}, ItalicFont={pat.format(files['italic'])}, "
                 rf"BoldItalicFont={pat.format(files['semibold_italic'])}]{{{name}}}")

    L.append(r"""\begin{document}
\section*{Test sheet: marks below the letters whose descender curls left}
The f family (f ſ ẜ ẝ descend into a hook in the italic styles only; ƒ in every style) and the j family (j ȷ ɉ ɟ ʄ ʝ, every style).

\subsection*{Decided (2026-12-22): every below mark under the hook, at the counter apex}
\begin{itemize}
\item \textbf{Under the hook, the dot included}, not the dot alone at the baseline beside the stem (the designer's italic f, Gentium Plus for f ſ, Junicode for f ƒ).
Most fonts put marks under the hook, and none places the dot apart from the other below marks.
At the baseline the dot would also find no clear position on ſ ẜ ẝ.
\item \textbf{X at the counter apex on every letter of both families}: the X of the lowest point of the hook's upper edge (the bottom of the cup the hook forms), carried at the slant to the anchor's height (plus 12 in semibold italic).
It is 2--25 units right of the hook's lowest point of ink, about 80--130 left of the stem's axis and about 90 right of the hook's tip, so the mark is centred under the lowest part of the letter, as under the bottom of o.
Brill puts the dot within 9 units of it on every letter here.
Curated: f ſ j ȷ ɟ ʄ ʝ ƒ (ſ in the italics only; ɟ not inherited from ȷ, whose stem-midline shift does not follow the hook); ẜ ẝ inherit from ſ, ɉ from j, ǰ from ȷ.
Y is the descender reference, $-319$, except where the hook ends higher: ƒ in the styles other than regular ($-255$, $-257$) and ʝ ($-252$ to $-262$).
\end{itemize}
The rows show what was compared: the original (7.051), the patch (now the counter apex), the counter apex, and halfway between the counter apex and the stem's axis (the designer's roman j).
Only X changes; Y is the patch's (also not uniform: ƒ $-$255 or $-$257 where its hook is shallow, italic ȷ $-$281, ʝ $-$252 to $-$262).
Each sample: the letter with """ + ", ".join(f"U+{m:04X}" for m in MARKS)
             + r""" (dot, macron, tilde and ring below); no CGJ is needed (none has a precomposed form).

\subsection*{What other fonts do with the dot below}
\emph{hook}: under the hook (the dot's top below the letter's lowest point $+30$), and the number is the dot's centre minus the counter apex, carried at the slant to the dot's height;
\emph{stem}: beside the stem, near the baseline, and \emph{under}: under a letter that does not descend, and the number is the dot's centre minus the middle of the stem just above the baseline
(units per 1000; negative is left, toward the hook's tip).
In the italic styles, under the hook, the fonts split: Brill at the counter apex on every letter (0--9), as Junicode on ſ; STIX Two between the counter apex and the stem's axis (10--58); Noto Serif at the hook's lowest point of ink on f ſ j (63 right of the counter apex: its hook bottoms out further right), on the stem's axis on ȷ ɟ ʄ, beside the stem on ƒ; Gentium Plus and Pagella on the stem's axis (140--256). No font goes left of the counter apex except on ʝ, whose crossed tail is drawn differently. In Libertinus the hook's lowest point of ink is 2--25 left of the counter apex, so the two are nearly the same place here.
\textcolor{dim}{n.a.}: not anchored. Brill is measured, not drawn. Every font that anchors these letters puts the macron below where it puts the dot.
""")
    for st in STYLES:
        L.append(rf"\paragraph{{{LABEL[st]}}}" + "\n" + r"{\small\begin{tabular}{@{}l" + " l" * len(CPS) + r"@{}}")
        L.append(" & " + " & ".join(rf"{{\FPatch{SHAPE[st]} {_c(cp)}}}" for cp in CPS) + r" \\ \hline")
        for name, sv in surveys[st].items():
            cells = []
            for cp in CPS:
                d = sv.get(cp)
                if d is None:
                    cells.append("--")
                    continue
                txt = f"{d['where']} {d['dx']:+d}"
                if not d["anchored"]:
                    txt += r" \textcolor{dim}{n.a.}"
                cells.append(txt)
            L.append(name + " & " + " & ".join(cells) + r" \\")
        L.append(r"\end{tabular}}")

    rows = [("original", r"\FOrig", None), ("patch", r"\FPatch", "patch"),
            ("counter apex", r"\FCounter", "fdcounter"), ("halfway", r"\FHalf", "fdhalf")]
    for st in STYLES:
        r = rules[st]
        for fname, cps in FAMILIES:
            width = 25.0 / len(cps)
            L.append(rf"\clearpage\section*{{{LABEL[st]}: {fname}}}")
            L.append(r"\begin{longtable}{@{}p{2.2cm}" + f" p{{{width:.1f}cm}}" * len(cps) + r"@{}}")
            L.append(" & " + " & ".join(rf"{{\FPatch{SHAPE[st]}\large {_c(cp)}}} {{\scriptsize\color{{dim}}U+{cp:04X}}}" for cp in cps)
                     + r" \\ \hline \endhead")
            for label, fam, key in rows:
                cells = []
                for cp in cps:
                    note = ""
                    if key == "patch" and cp in r:
                        note = f"({r[cp]['patch'][0]}, {r[cp]['patch'][1]})"
                    elif key and cp in r:
                        note = str(r[cp][key]) if key in r[cp] else "no hook"
                    cells.append(_sample(fam, st, cp) + (rf"\newline{{\scriptsize {note}}}" if note else ""))
                L.append(label + " & " + " & ".join(cells) + r" \\[16pt]")
            L.append(r"\hline")
            for name in DRAWN:
                cells = [_sample(FAMCMD[name], st, cp) for cp in cps]
                L.append(rf"{{\small {name}}} & " + " & ".join(cells) + r" \\[16pt]")
            L.append(r"\end{longtable}")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
