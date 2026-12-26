"""
Test sheet (2026-12-26): g before j, and the other pairs in which g is followed, or j preceded, by a letter it runs into.
All approved and in the patch (G_J and APART in font_patching_kerning.py); released fonts against the patch.

The pairs come from a scan of g before, and of j after, every Latin and phonetic letter and punctuation mark of the four
fonts, by the nearest distance of the ink; BOOKS counts the books of LangSci's sources (../raw_texfiles, 335) that
contain the pair. Writes no fonts.
"""

from pathlib import Path

import pathops
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from .bowl_outlines_sheet import _name
from .flat_stacks_sheet import SWITCH
from .font_patching_dotanchors import _gap, _path as _ink
from .font_patching_inherit import glyph_points, glyph_segments
from .font_patching_kerning import APART, G_J, MIN_GAP
from .kerning_sheet import COMPARISON, family, original, patched

CGJ = "\u034F"
# (title, pairs, words, note)
GROUPS = [
    ("g f", ["gf"], "meaningful Jungfrau sorgfältig wegfallen", "The italic f descends and runs into g. Common in English and German. Regular and semibold need nothing."),
    ("Ogonek before j", ["ąj", "ęj", "įj", "ǫj", "ųj", "Įj"], "tąja įjungti jųjų nąąju dęjogęnhǫ́ Įjungti", "Lithuanian, Navajo, Winnebago, Cayuga."),
    ("Spanish marks before j", ["¿j", "¡j"], "¿juega? ¡jajaja!", "Only before a lowercase j."),
]
BOOKS = {"gf": 303, "gj": 101, "ąj": 5, "ęj": 3, "įj": 5, "ǫj": 1, "ųj": 0, "Įj": 0, "¿j": 2, "¡j": 1}
LEFT_ALONE = "ʈj ɖj ɳj ɭj ɻj ʐj ɽj qj ǥj ɠj Qj"


class Shaped:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.glyphs, self.order, self.cmap = self.tt.getGlyphSet(), self.tt.getGlyphOrder(), self.tt.getBestCmap()
        self.scale = 1000 / self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def distance(self, text, extra=0):
        """Nearest distance of the ink of the two glyphs of `text`, in thousandths; None if they overlap or are missing."""
        if any(ord(c) not in self.cmap for c in text if c != CGJ):
            return "–"
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(self.hb, b)
        found = [(self.order[i.codepoint], p) for i, p in zip(b.glyph_infos, b.glyph_positions)]
        found = [(n, p) for n, p in found if n not in ("uni034F", "space")]
        (a, p), (m, q) = found
        dx, dy = round(p.x_advance + q.x_offset + extra / self.scale), q.y_offset
        ink = _ink(self.glyphs, m, dx, dy)
        if abs(pathops.op(ink, _ink(self.glyphs, a), pathops.PathOp.INTERSECTION).area) > 1:
            return None
        return round(_gap([(x + dx, y + dy) for x, y in glyph_points(self.glyphs, m)], glyph_segments(self.glyphs, a)) * self.scale)


def _show(distance):
    return r"\textbf{overlap}" if distance is None else rf"\textbf{{{distance}}}" if isinstance(distance, int) and distance < MIN_GAP - 5 else str(distance)


def write_sheet():
    fonts, released = ({s: Shaped(path(s)) for s in SWITCH} for path in (patched, original))
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), SWITCH))
    names = ["Gentium", "Noto", "STIX", "Junicode", "Pagella", "Brill"]
    others = {s: [Shaped(f"fonts/{c}") for c in COMPARISON[s]] for s in SWITCH}
    kerns = {s: {p: k[i] for p, k in APART.items()} for i, s in enumerate(SWITCH)}
    set_in = lambda s, size, text, command="": rf"{{\fontsize{{{size}}}{{{size * 1.2:.0f}}}\selectfont{command}{SWITCH[s]} {text}}}"
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}",
           r"\geometry{a4paper,landscape,left=1.1cm,right=0.9cm,top=0.9cm,bottom=0.7cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
           rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
           family(r"\Orig", "Released", [original(s) for s in SWITCH]), r"\begin{document}",
           r"\section*{1. g before j: approved 2026-12-26, in the patch}",
           r"The tail of j runs left into the lower bowl of g. The kern leaves at least 30 (thousandths of the type size) between them. The accented forms of g and j have it too.\par",
           r"\begin{tabular}{@{}lrrr@{\qquad}" + "r" * 6 + r"@{}}& \multicolumn{3}{l}{Libertinus} & \multicolumn{6}{l}{Distance in the comparison fonts}\\",
           "& released & kern & patch & " + " & ".join(names) + r"\\\hline\rule{0pt}{2.6ex}"]
    for s in SWITCH:
        out.append(f"{_name(s)} & {_show(released[s].distance('gj'))} & +{G_J[s]} & {_show(fonts[s].distance('gj'))} & " + " & ".join(_show(o.distance("gj")) for o in others[s]) + r"\\")
    out += [r"\end{tabular}\par\medskip", r"\begin{tabular}{@{}l*{4}{p{5.7cm}}@{}}", " & " + " & ".join(_name(s) for s in SWITCH) + r"\\"]
    for label, command in (("released", r"\Orig"), ("patch", "")):
        out.append(f"{label} & " + " & ".join(set_in(s, 88, "gj", command) for s in SWITCH) + r"\\")
        out.append(" & " + " & ".join(set_in(s, 19, "igjen gjuhë ğj ģj", command) for s in SWITCH) + r"\\[1ex]")
    out += [r"\end{tabular}", r"\newpage", r"\section*{2. Other pairs: approved 2026-12-26, in the patch}",
            r"g before, and j after, every Latin and phonetic letter and punctuation mark were tested. Many pairs collide, but most never occur. These occur in books of Language Science Press or in the spelling of a language. "
            r"Each entry gives the distance in the released fonts, the kern in brackets, and the distance in the patch. Entries without a kern were clear already.\par\medskip",
            r"\begin{tabular}{@{}llr" + "l" * 4 + r"l@{}}& & books & " + " & ".join(_name(s) for s in SWITCH) + r" & comparison fonts that overlap, of 24\\\hline\rule{0pt}{2.6ex}"]
    for title, pairs, _, _ in GROUPS:
        for i, p in enumerate(pairs):
            cells = [_show(released[s].distance(p)) + (f" (+{kerns[s][p]}) → {_show(fonts[s].distance(p))}" if kerns[s][p] else "") for s in SWITCH]
            ds = [o.distance(p) for s in SWITCH for o in others[s]]
            missing = sum(d == "–" for d in ds)
            out.append(f"{title if i == 0 else ''} & {p[0]} {p[1]} & {BOOKS[p]} & " + " & ".join(cells) + f" & {sum(d is None for d in ds)}" + (f" ({missing} lack a letter)" if missing else "") + r"\\" + (r"[0.8ex]" if p == pairs[-1] else ""))
    left = " ".join(LEFT_ALONE.split())
    out += [r"\end{tabular}\par\medskip", r"Books: of the 335 in the sources, those whose files contain the pair; the count for g f includes file and package names.\par",
            rf"\textbf{{Left alone:}} {left}, among others. The hook or tail under the first letter reaches the j; the phonetic ones would need kerns of up to 190, which would tear words apart, and they overlap in most of the comparison fonts too. Each is in one book or none, except q j, in 7, mostly codes. Also left: g before ʃ ɟ ɲ ʝ, and ʒ before j, which collide in some styles but are rare.\par"]
    for title, pairs, words, note in GROUPS:
        out += [r"\newpage", rf"\section*{{{title}: released, and patch}}", note + r"\par\medskip", r"\begin{tabular}{@{}ll@{}}"]
        for s in SWITCH:
            if any(kerns[s][p] for p in pairs):
                out += [f"{_name(s)}, {label} & " + set_in(s, 30, words, command) + r"\\" for label, command in (("released", r"\Orig"), ("patch", ""))]
                out.append(" & " + set_in(s, 11, words, r"\Orig") + r"\quad released\\ & " + set_in(s, 11, words) + r"\quad patch\\[2ex]")
        out.append(r"\end{tabular}")
    out.append(r"\end{document}")
    Path("tex/gj_kerning_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
