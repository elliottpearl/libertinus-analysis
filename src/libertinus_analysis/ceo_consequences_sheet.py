# ceo_consequences_sheet.py
"""
Test sheet for the consequences of the round (o-like) rule, decided for c, e, o on 2026-12-04
(ceo_anchor_sheet.py): tex/ceo_consequences_test_sheet.tex, run by run_ceo_consequences_sheet.py
after run_patch_font.py.

The rule: o above and below at its bbox middle; c, e at o's centre carried to their left edge, less
SHIFT_CE; in the italics the same across the slant, and above marks LEAN further left. The test fonts
(fonts/*-patch-ceoall.otf) also apply it, mirrored, to the turned letters ɔ ə ǝ ɘ (o's centre carried
to their right edge, plus SHIFT_CE). Letters with a stem (p q þ ɡ, the a-like letters) are not
round letters and are left to their own rules. A letter that lacks the anchor gets one (Y from ə's).
Targets are where a symmetric mark's ink lands, measured as the mark-axis rule measures marks
(the middle of the de-slanted ink bounds, at y = x-height / 2): the circumflex U+0302 above,
the macron below U+0331 below. Each anchor moves by (target - where the mark lands now); Y is
unchanged. A move under MIN_CHANGE is not made. Each patch row says why the patch's anchor is
where it is (_why).
"""

import statistics
import unicodedata as ud
from pathlib import Path

from fontTools.ttLib import TTFont

from fontTools.ttLib.tables import otTables
from .ceo_anchor_sheet import (LEAN, LETTERS as CEO, PROBE, SHIFT_CE, _accent, _attachment, _landing,
                               _mark_base, _path)
from .font_context import FONTS
from .font_naming import save_renamed
from .fontmetrics_helpers import SLOPE

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
ITALIC = ("italic", "semibold_italic")
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "Semibold italic"}
SHAPE = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
MIRRORS = {"ɔ": "c", "ə": "e", "ǝ": "e", "ɘ": "e"}             # letter -> the letter it mirrors
MIN_CHANGE = 10                             # smaller moves are left out of the fonts and the sheet
APOSTROPHE = set("ďľťĽ")                    # caron drawn as an apostrophe: not evidence for a mark above
MARKS = {0: [0x0302, 0x0304, 0x0306, 0x0308, 0x030C, 0x0303], 2: [0x0331, 0x032D, 0x0325, 0x0330, 0x0324, 0x032E]}
OUT = Path("tex/ceo_consequences_test_sheet.tex")


def _targets(font, st):
    """{(char, cls): (target X, rule name)}, de-slanted at y = x-height / 2."""
    gs, cmap, t = font.getGlyphSet(), font.getBestCmap(), SLOPE[st]
    ym = font["OS/2"].sxHeight / 2
    shear = (1, 0, -t, 1, t * ym, 0)
    ob = _path(gs, "o", shear).bounds
    oh = (ob[2] - ob[0]) / 2
    lean = LEAN if st in ITALIC else 0
    out = {}
    for ch, cp in CEO.items():
        b = _path(gs, cmap[cp], shear).bounds
        for cls in (0, 2):
            out[(ch, cls)] = (b[0] + oh - (SHIFT_CE if ch in "ce" else 0) - (lean if cls == 0 else 0), "round rule")
    for ch in MIRRORS:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        b = _path(gs, g, shear).bounds
        for cls in (0, 2):
            out[(ch, cls)] = (b[2] - oh + SHIFT_CE - (lean if cls == 0 else 0), "round rule, mirrored")
    return out


def _build(st):
    font = TTFont(str(FONTS[st + "_patch"]["path"]))
    cmap, t = font.getBestCmap(), SLOPE[st]
    ym = font["OS/2"].sxHeight / 2
    moves = {}
    for (ch, cls), (target, rule) in _targets(font, st).items():
        g, m = cmap[ord(ch)], cmap[PROBE[cls]]
        att = _attachment(_mark_base(font), g, m)
        if att is None:
            ref = _attachment(_mark_base(font), cmap[0x0259], m)
            _add_anchor(font, g, m, ref[0].YCoordinate if ref else (645 if cls == 0 else -110))
            att = _attachment(_mark_base(font), g, m)
            ba, _ = att
            old = (None, ba.YCoordinate)
        else:
            ba, _ = att
            old = (ba.XCoordinate, ba.YCoordinate)
        now = _landing(font, g, m, t, ym)
        new = round(ba.XCoordinate + target - now)
        if old[0] is None or abs(new - old[0]) >= MIN_CHANGE:
            ba.XCoordinate = new
        moves[(ch, cls)] = (old, new, rule)
    return font, moves


def _add_anchor(font, glyph, mark, y):
    """Give glyph an anchor (X 0, Y y) in mark's class, in the first mark-to-base subtable that has mark."""
    sub = next(st for st in _mark_base(font) if mark in st.MarkCoverage.glyphs)
    cls = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(mark)].Class
    a = otTables.Anchor()
    a.Format, a.XCoordinate, a.YCoordinate = 1, 0, y
    bc = sub.BaseCoverage.glyphs
    if glyph not in bc:
        rec = otTables.BaseRecord()
        rec.BaseAnchor = [None] * sub.ClassCount
        order = font.getReverseGlyphMap()
        pairs = sorted(zip(bc + [glyph], sub.BaseArray.BaseRecord + [rec]), key=lambda r: order[r[0]])
        sub.BaseCoverage.glyphs = [g for g, _ in pairs]
        sub.BaseArray.BaseRecord = [r for _, r in pairs]
        sub.BaseArray.BaseCount = len(pairs)
        bc = sub.BaseCoverage.glyphs
    sub.BaseArray.BaseRecord[bc.index(glyph)].BaseAnchor[cls] = a


def uname(ch):
    """U+0259 schwa: the codepoint and the Unicode name, without LATIN SMALL LETTER."""
    n = ud.name(ch).lower()
    for pre in ("latin small letter ", "latin letter "):
        n = n.removeprefix(pre)
    return f"U+{ord(ch):04X} {n}"


def _curated_comment(st, cp, cls):
    """The comments of the curated entry for codepoint cp, class cls, in data/fontanchors_human/{st}.py."""
    import re
    lines = Path(f"data/fontanchors_human/{st}.py").read_text(encoding="utf-8").splitlines()
    key = re.compile(rf"^\s*0x{cp:04X}\s*:", re.I)
    for i, line in enumerate(lines):
        if not key.match(line):
            continue
        texts = []
        for line2 in lines[i:i + 12]:
            if line2 is not line and re.match(r"^\s*0x[0-9A-F]+\s*:", line2, re.I):
                break
            if "#" in line2:
                texts.append(line2.split("#", 1)[1].strip())
            if re.match(rf"^\s*{cls}\s*:", line2):
                break
        return " ".join(texts)
    return ""


def _why(st, glyph, ch, cls, owner):
    """Why the patch's anchor is where it is: the decision on record, else what set it."""
    from .font_patching_deleteanchors import load_deletions, load_keeps
    keep = load_keeps(st).get((glyph, cls))
    dele = load_deletions(st).get((glyph, cls))
    if owner == "curated":
        c = _curated_comment(st, ord(ch), cls)
        return "curated: " + (c[:150] + "…" if len(c) > 150 else c)
    if keep:
        return f"designer, kept: {keep[1]}"
    if dele:
        return f"designer deleted ({dele[1]}), so {owner}"
    if not owner:
        return r"no anchor: not in BASE\_LATIN or BASE\_IPA, so stage 6 does not fill the gap"
    return {"designer": "designer, not reviewed", "normalized": "designer, Y snapped, not reviewed",
            "heuristic": "candidate (no designer anchor)"}.get(owner, owner)


def _owners(st):
    import json
    return json.load(open(f"data/anchor_provenance/{st}.json"))


def _pre_offset(font, st, ch, cls):
    """Median over the symmetric marks with a precomposed glyph of (composed - precomposed), de-slanted; (value, n)."""
    gs, cmap, t = font.getGlyphSet(), font.getBestCmap(), SLOPE[st]
    ym = font["OS/2"].sxHeight / 2
    cp = ord(ch)
    raw = _path(gs, cmap[cp]).bounds
    ds = []
    for m in (0x0302, 0x0303, 0x0304, 0x0306, 0x0308, 0x030C, 0x0311) if cls == 0 else (0x0324, 0x0325, 0x0331, 0x032D, 0x0330, 0x032E):
        n = ud.normalize("NFC", ch + chr(m))
        if len(n) != 1 or n in APOSTROPHE or ord(n) not in cmap or m not in cmap:
            continue
        a = _accent(gs, cmap[ord(n)], raw, cls == 0, t, ym)
        c = _landing(font, cmap[cp], cmap[m], t, ym)
        if a is not None and c is not None:
            ds.append(c - a)
    return (statistics.median(ds), len(ds)) if ds else (None, 0)


def write_ceo_consequences_sheet():
    moves, fonts = {}, {}
    for st in STYLES:
        p = FONTS[st + "_patch"]["path"]
        font, mv = _build(st)
        out = p.with_name(f"{p.stem}-ceoall.otf")
        save_renamed(font, out)
        print(f"wrote {out}")
        moves[(st, "ceoall")] = mv
        fonts[(st, "ceoall")] = TTFont(str(out))
        p.with_name(f"{p.stem}-ceoallnow.otf").unlink(missing_ok=True)
        fonts[(st, "patch")] = TTFont(str(p))

    def fam_file(st, v):
        p = FONTS[st + "_patch"]["path"]
        return f"{p.stem}-{v}.otf"

    L = [r"""% Generated by run_ceo_consequences_sheet.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]
\newcommand{\cgj}{\char"034F }
\definecolor{rec}{RGB}{0,90,160}\definecolor{dim}{RGB}{120,120,120}"""]
    for v, fam in (("ceoall", r"\FRec"),):
        L.append(rf"\newfontfamily{fam}[Path=../fonts/, UprightFont={fam_file('regular', v)}, BoldFont={fam_file('semibold', v)}, "
                 rf"ItalicFont={fam_file('italic', v)}, BoldItalicFont={fam_file('semibold_italic', v)}]{{Libertinus {v}}}")
    L.append(r"\newfontfamily\FPatch[Path=../fonts/, UprightFont=LibertinusSerif-Regular-patch.otf, BoldFont=LibertinusSerif-Semibold-patch.otf, "
             r"ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]{Libertinus patch}")
    L.append(rf"""\begin{{document}}
\section*{{Consequences of the round (o-like) rule}}
\textbf{{\color{{rec}}Decided}} (2026-12-04, tex/ceo\_anchor\_test\_sheet.pdf) for c, e, o: o above and below at its bbox middle; c, e at o's centre carried to their left edge, less {SHIFT_CE}; in the italics the same across the slant, above marks {LEAN} further left.

\textbf{{\color{{rec}}Tested here}}: the same rule, mirrored, on the turned round letters \char"0254\ \char"0259\ \char"01DD\ \char"0258\ (o's bowl on the right, open or flattened on the left): above and below at o's centre carried to their right edge, plus {SHIFT_CE}; in the italics above marks {LEAN} further left. One block per letter and side where the rule moves the anchor by {MIN_CHANGE} or more, or where the patch has no anchor: the patch as it is now, with why it is there (the decision on record, else the stage that set it), the rule, and the precomposed glyphs where they exist. Letters with a stem (p q \char"00FE\ \char"0261, the a-like letters) are not round letters and are left to their own rules. Letters built on c, e, o follow them by inheritance (stages 8 and 9: \char"00F8\ \char"0275\ from o, \char"0188\ \char"0255\ from c, \char"0247\ from e) and are not shown. Marks are composed with CGJ.
""")
    # anchors table: only what changes
    L.append(r"\section*{Anchors that change}")
    L.append(r"{\small\begin{longtable}{@{}l l l l l r r l@{}}")
    L.append(r"style & letter & name & side & rule & now & recommended & now set by \\ \hline \endhead")
    for st in STYLES:
        own = _owners(st)
        cmap = fonts[(st, "patch")].getBestCmap()
        first = True
        for (ch, cls), (old, new, rule) in moves[(st, "ceoall")].items():
            if ch in CEO or old[0] == new:
                continue
            o = own.get(cmap[ord(ch)], {}).get(str(cls), "")
            L.append(rf"{LABEL[st] if first else ''} & {{\FPatch {ch}}} & {uname(ch)} & {'above' if cls == 0 else 'below'} & {rule} & {'none' if old[0] is None else old[0]} & "
                     + (rf"\textbf{{\color{{rec}}{new}}}" if old[0] is None or abs(new - old[0]) >= MIN_CHANGE else rf"{{\color{{dim}}{new} (under {MIN_CHANGE}: left)}}") + rf" & {o} \\")
            first = False
        L.append(r"[3pt]")
    L.append(r"\end{longtable}}")

    W = "1.25em"
    SIZE = 19

    def cells(fam, st, ch, classes, precomposed=False):
        out = []
        for cls in (0, 2):
            for m in MARKS[cls]:
                if cls not in classes:
                    continue
                if precomposed:
                    n = ud.normalize("NFC", ch + chr(m))
                    txt = rf'\char"{ord(n):04X}' if len(n) == 1 and n not in APOSTROPHE else ""
                else:
                    txt = rf'\char"{ord(ch):04X}\cgj\char"{m:04X} '
                out.append(rf"\makebox[{W}][c]{{{txt}}}")
            if cls == 0 and len(classes) == 2:
                out.append(r"\hspace{1.2em}")
        return rf"{{{fam}{SHAPE[st]}\fontsize{{{SIZE}}}{{{SIZE + 13}}}\selectfont " + "".join(out) + "}"

    def has_pre(ch, classes):
        return any(len(n := ud.normalize("NFC", ch + chr(m))) == 1 and n not in APOSTROPHE
                   for cls in classes for m in MARKS[cls])

    def anchor_x(font, ch, cls):
        cmap = font.getBestCmap()
        att = _attachment(_mark_base(font), cmap[ord(ch)], cmap[PROBE[cls]])
        return att[0].XCoordinate if att else None

    def present(st, ch):
        return ord(ch) in fonts[(st, "patch")].getBestCmap()

    def block(st, ch, cls, rec_label):
        """Patch row (with why) and rule row for one side of a letter; [] if the rule moves it less than MIN_CHANGE."""
        mv = moves[(st, "ceoall")].get((ch, cls))
        if mv is None or (mv[0][0] is not None and abs(mv[1] - mv[0][0]) < MIN_CHANGE):
            return []
        glyph = fonts[(st, "patch")].getBestCmap()[ord(ch)]
        owner = _owners(st).get(glyph, {}).get(str(cls), "")
        why = _why(st, glyph, ch, cls, owner)
        side = "above" if cls == 0 else "below"
        pre_p, n = _pre_offset(fonts[(st, "patch")], st, ch, cls)
        pre_r, _ = _pre_offset(fonts[(st, "ceoall")], st, ch, cls)
        ev_p = rf", vs precomposed {pre_p:+.0f}" if n else ""
        ev_r = rf", vs precomposed {pre_r:+.0f}" if n else ""
        name = rf"{{\FPatch{SHAPE[st]}\Large {ch}}} {side}\newline{{\scriptsize {uname(ch)}}}"
        rows = [rf"{name} & {{\color{{dim}}patch now}} {'no anchor' if mv[0][0] is None else mv[0][0]}{ev_p}\newline{{\scriptsize {why}}} & "
                + cells(r"\FPatch", st, ch, (cls,)) + r" \\",
                rf" & {{\color{{rec}}\textbf{{{rec_label}}}}} {mv[1]}{'' if mv[0][0] is None else f' ({mv[1] - mv[0][0]:+d})'}{ev_r} & "
                + cells(r"\FRec", st, ch, (cls,)) + r" \\"]
        if has_pre(ch, (cls,)):
            rows.append(r" & precomposed & " + cells(r"\FPatch", st, ch, (cls,), precomposed=True) + r" \\")
        rows.append(r"[2pt]\hline\noalign{\vskip 3pt}")
        return rows

    TAB = r"\begin{longtable}{@{}p{3.4cm} p{8.2cm} l@{}}"
    for st in STYLES:
        L.append(rf"\clearpage\section*{{{LABEL[st]}}}")
        groups = [("Turned round letters", "round rule, mirrored", [(ch, c) for ch in MIRRORS for c in (0, 2)])]
        for title, rec_label, items in groups:
            rows = [r for ch, c in items if present(st, ch) for r in block(st, ch, c, rec_label)]
            L.append(rf"\subsection*{{{title}}}")
            if rows:
                L += [TAB] + rows + [r"\end{longtable}"]
            else:
                L.append(rf"No move of {MIN_CHANGE} or more.")
    L.append(r"\end{document}")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
