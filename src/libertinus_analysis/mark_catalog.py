"""
The mark catalog: every combining mark of Libertinus Serif (Latin, Greek,
Cyrillic; not Hebrew, which has its own lookups), grouped by the anchor class
of the mark-to-base lookup that attaches it, for the report's "Marks" section.

An anchor class is named three ways: a plain English name (above, below, ...),
its index in the lookup (what FontForge shows, and what the rest of this repo
uses), and the designer's name in the SFDs (above, komb_OR, ...). The names
are stable across styles, the indices are not: semibold has no above-right,
corner or overlay class (the patch adds a corner class, 5, and an overlay class, 6), so its attached-below and cedilla classes are 3 and
4, and its class 1 was the designer's second above class, top_punkt, which
stage 1 of the patch merges into class 0.

The index-to-name map is read from the fonts and the SFDs (each mark glyph's
mark anchor in the SFD names its class), never written by hand; a class index
whose marks carry more than one SFD name raises.

The catalog follows the patched fonts, since they are the ones to use; a
style cell says where the original font differs.
"""

import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from fontTools.ttLib import TTFont

from libertinus_analysis.font_context import FONTS

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
STYLE_LABEL = {"regular": "regular", "italic": "italic",
               "semibold": "semibold", "semibold_italic": "semibold italic"}
SFD = {"regular": "Regular", "italic": "Italic",
       "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}
FONTS_DIR = Path("fonts")
CCMP = Path("data/fea")

# (key, plain English name, designer's SFD name), in report order
CLASSES = [
    ("above", "above", "above"),
    ("top_punkt", "above (dots)", "top_punkt"),
    ("above_right", "above-right", "komb_OR"),
    ("below", "below", "below"),
    ("corner", "top-right corner", "right"),
    ("attached_below", "attached below", "ogonek"),
    ("cedilla", "cedilla", "cedilla"),
    ("overlay", "overlay", "middle"),
    ("none", "no anchor", None),
]
BY_SFD = {sfd: key for key, _, sfd in CLASSES if sfd}
# the SFDs give the marks with a mark-to-mark anchor a second mark anchor
# ("aboveMark"); it is not a class of the mark-to-base lookup
MKMK = {"aboveMark"}


def is_mark(cp):
    if 0x0590 <= cp <= 0x05FF or 0xFB1D <= cp <= 0xFB4F:  # Hebrew
        return False
    return unicodedata.category(chr(cp)) in ("Mn", "Me")


def mark_name(cp):
    name = unicodedata.name(chr(cp), f"U+{cp:04X}").lower()
    # "grave accent" -> "grave", "acute accent below" -> "acute below"
    return name.removeprefix("combining ").replace(" accent", "")


def sfd_mark_classes(style):
    """Glyph name -> the SFD anchor class names of its mark anchors."""
    text = (FONTS_DIR / f"LibertinusSerif-{SFD[style]}.sfd").read_text(encoding="latin-1")
    out = {}
    for glyph, body in re.findall(r"StartChar: (\S+)\n(.*?)EndChar", text, re.S):
        names = [a for a, kind in re.findall(r'AnchorPoint: "([^"]+)" \S+ \S+ (\w+)', body)
                 if kind == "mark" and a not in MKMK]
        if names:
            out[glyph] = names
    return out


def lookup_records(font, index):
    """(mark glyph -> class index, class index -> number of bases with an anchor)."""
    lookup = font["GPOS"].table.LookupList.Lookup[index]
    marks, bases = {}, Counter()
    for st in lookup.SubTable:
        st = getattr(st, "ExtSubTable", st)
        for g, rec in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
            marks[g] = rec.Class
        for rec in st.BaseArray.BaseRecord:
            for c, a in enumerate(rec.BaseAnchor):
                if a is not None:
                    bases[c] += 1
    return marks, bases


def index_names(style, marks):
    """Class index -> class key, from the original font and the SFD."""
    sfd = sfd_mark_classes(style)
    seen = defaultdict(set)
    for g, c in marks.items():
        for name in sfd.get(g, ()):
            seen[c].add(name)
    out = {}
    for c, names in seen.items():
        if len(names) != 1:
            raise ValueError(f"{style}: class {c} has SFD names {sorted(names)}")
        out[c] = BY_SFD[names.pop()]
    return out


def cap_forms(style):
    """Base mark glyph -> its .cap form, from the style's ccmp.fea."""
    text = (CCMP / style / "ccmp.fea").read_text(encoding="utf-8")
    m = re.search(r"lookup ccmp_cap_accents \{(.*?)\}", text, re.S)
    return dict(re.findall(r"sub\s+(\S+)\s+by\s+(\S+);", m.group(1))) if m else {}


def load():
    """
    Per style: {'orig': ..., 'patch': ...}, each with cmap, mark classes by
    glyph, class index -> key, bases per class index.
    """
    data = {}
    for style in STYLES:
        entry = {}
        for which, key in (("orig", style), ("patch", f"{style}_patch")):
            font = TTFont(FONTS[key]["path"])
            marks, bases = lookup_records(font, FONTS[key]["lookup_index"])
            entry[which] = {"cmap": font.getBestCmap(), "marks": marks, "bases": bases}
        names = index_names(style, entry["orig"]["marks"])
        entry["orig"]["names"] = names
        patched = dict(names)
        if style == "semibold":
            # stage 1 merges top_punkt into class 0 and keeps U+0315 in class 1,
            # which is then the above-right class of the other styles;
            # stage 7e adds U+0358 and the bases (font_patching_aboveright.py)
            patched[1] = "above_right"
            # stage 7d adds a corner class for U+031A (font_patching_corneranchors.py)
            patched[5] = "corner"
            # stage 9a2 adds an overlay class for U+0334-U+0338 (font_patching_attached.py)
            patched[6] = "overlay"
        entry["patch"]["names"] = patched
        entry["cap"] = cap_forms(style)
        data[style] = entry
    return data


def class_of(side, cp):
    """The class key of codepoint cp in one font, None if the font lacks it."""
    g = side["cmap"].get(cp)
    if g is None:
        return None
    c = side["marks"].get(g)
    return "none" if c is None else side["names"][c]


def catalog(data):
    """Class key -> sorted list of codepoints, by the patched fonts' class."""
    cps = sorted({cp for s in STYLES for w in ("orig", "patch")
                  for cp in data[s][w]["cmap"] if is_mark(cp)})
    groups = defaultdict(list)
    for cp in cps:
        keys = Counter(k for s in STYLES
                       if (k := class_of(data[s]["patch"], cp)) is not None)
        if not keys:
            keys = Counter(k for s in STYLES
                           if (k := class_of(data[s]["orig"], cp)) is not None)
        groups[keys.most_common(1)[0][0]].append(cp)
    return groups


PLAIN = {key: plain for key, plain, _ in CLASSES}
SFDNAME = {key: sfd for key, _, sfd in CLASSES}


def cell(data, style, cp, key):
    """What one style does with a mark of the class `key` (patched font first)."""
    orig = class_of(data[style]["orig"], cp)
    patch = class_of(data[style]["patch"], cp)
    if patch is None:
        return "--"
    if patch == key:
        if orig == key:
            return r"$\bullet$"
        if orig is None:
            return "added"
        return "anchor added" if orig == "none" else f"was {PLAIN[orig]}"
    text = PLAIN[patch] if patch != "none" else "no anchor"
    if orig != patch:
        text += r"; " + ("added" if orig is None else
                         "anchor added" if orig == "none" else f"was {PLAIN[orig]}")
    return text


def tex_escape(s):
    return s.replace("_", r"\_")


def table(data, key, cps):
    """A longtable: one row per mark."""
    caps = {cp: sorted({data[s]["cap"][g] for s in STYLES
                        if (g := data[s]["patch"]["cmap"].get(cp)) in data[s]["cap"]})
            for cp in cps}
    with_cap = any(caps.values())
    rows = []
    for cp in cps:
        sample = ("{\\LibertinusSerifPatch\\Large\\makebox[1.6em][l]{\\kern0.8em\\char\"" + f"{cp:04X}" + "}}"
                  if any(cp in data[s]["patch"]["cmap"] for s in STYLES) else "")
        cells = " & ".join(cell(data, s, cp, key) for s in STYLES)
        last = f" & {tex_escape(', '.join(caps[cp]))}" if with_cap else ""
        rows.append(f"U+{cp:04X} & {sample} & {mark_name(cp)} & {cells}{last} \\\\")
    name_w, style_w = ("36mm", "20mm") if with_cap else ("50mm", "24mm")
    style_col = rf">{{\footnotesize\raggedright\arraybackslash}}p{{{style_w}}}"
    cols = f"@{{}}l c p{{{name_w}}} " + " ".join([style_col] * 4)
    if with_cap:
        cols += r" >{\footnotesize\ttfamily}l"
    head = (f"\\begin{{longtable}}[l]{{{cols}@{{}}}}\n"
            r"code & & name & regular & italic & semibold & semibold italic"
            + (" & capital form" if with_cap else "") + r" \\[2pt] \hline"
            # room between the rule and the marks of the first row
            "\n\\noalign{\\vskip 4pt}\n\\endhead\n")
    return head + "\n".join(rows) + "\n\\end{longtable}\n"


def class_label(data, key):
    """Index per style, e.g. 'class 4; semibold 3', from the patched fonts."""
    idx = {}
    for s in STYLES:
        for c, k in data[s]["patch"]["names"].items():
            if k == key:
                idx[s] = c
    for s in STYLES:  # top_punkt is in the original semibold only
        if key == "top_punkt":
            for c, k in data[s]["orig"]["names"].items():
                if k == key:
                    idx[s] = c
    if not idx:
        return "no class"
    common = Counter(idx.values()).most_common(1)[0][0]
    other = [f"{STYLE_LABEL[s]} {c}" for s, c in idx.items() if c != common]
    absent = [STYLE_LABEL[s] for s in STYLES if s not in idx]
    text = f"class {common}"
    if len(idx) < len(STYLES) and key != "top_punkt":
        text += f" (not in {', '.join(absent)})"
    elif key == "top_punkt":
        text += " (original semibold only)"
    if other:
        text += "; " + ", ".join(other)
    return text


def heading(data, key):
    sfd = SFDNAME[key]
    plain = PLAIN[key][0].upper() + PLAIN[key][1:]
    if sfd is None:
        return f"\\subsection*{{{plain}}}\n"
    return (f"\\subsection*{{{plain} -- {class_label(data, key)} -- "
            f"\\texttt{{{tex_escape(sfd)}}}}}\n")


def summary(data):
    """Overview: each class's index and number of bases, original -> patched."""
    rows = []
    for key, plain, sfd in CLASSES:
        if sfd is None:
            continue
        cells = []
        for s in STYLES:
            parts = []
            for w in ("orig", "patch"):
                side = data[s][w]
                idx = [c for c, k in side["names"].items() if k == key]
                if key == "above_right" and s == "semibold" and w == "orig":
                    idx = []  # semibold's class 1 is top_punkt there
                parts.append(f"{idx[0]} ({side['bases'][idx[0]]})" if idx else "--")
            cells.append(parts[0] if parts[0] == parts[1] else f"{parts[0]} $\\to$ {parts[1]}")
        rows.append(f"{plain} & \\texttt{{{tex_escape(sfd)}}} & " + " & ".join(cells) + r" \\")
    return (r"\begin{tabular}{@{}l l l l l l@{}}" "\n"
            r"name & SFD name & regular & italic & semibold & semibold italic \\ \hline" "\n"
            + "\n".join(rows) + "\n\\end{tabular}\n")
