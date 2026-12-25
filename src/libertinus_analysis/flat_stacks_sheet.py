"""
Test sheet (2026-12-24): the second above mark on lowercase letters, ordinary (the
patch) against flat (the capital form, as after capitals); then the designer's own
double-accented letters against the same letters composed from marks.

fonts/*-flatstack.otf, the test fonts: the patch with the capital forms also at
unused code points (FLAT), so that a flat mark can be typed after a lowercase
letter, and lowercase accented letters' above anchors raised to CAPITAL_CLEARANCE,
which is what a flat second mark gets elsewhere. Only the flat rows use them.
"""

import unicodedata as ud
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_inherit import find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph, set_anchor_in_baserec
from .font_patching_stacking import ABOVE, CAP_FORMS, CAPITAL_CLEARANCE, CLEARANCE, SLOPE, _contour_bounds, lowercase_letters

FILES = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}
SWITCH = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
# combining marks (class 230) that the fonts lack, standing for the capital forms
FLAT = {"\u0301": 0x1DC0, "\u0300": 0x1DC1, "\u0302": 0x1DC3, "\u030C": 0x1DC4, "\u0306": 0x1DC5}
CGJ = "\u034F"
GROUPS = [("acute", "á ã́ ā́ ɔ́ ɔ̃́ ɔ̄́ ɛ̃́"), ("grave", "à ã̀ ā̀ ɔ̀ ɔ̃̀ ɛ̃̀"), ("circumflex", "â ã̂ ɔ̂ ɔ̃̂"), ("caron", "ǎ ã̌ ɔ̌ ɔ̃̌")]
WORDS = ["àɲɔ̃́", "àbɔ́nɪ̃́ɛ̃́nɪ́", "àmɪ̃̀ɛ̃̀", "kùòsánã́ɔ̃̀", "báɲʊ̃̀ã̀lúró", "bʊ̃́ʊ̃́ná"]
DESIGNER = "ḗ ṓ ṑ ṍ ǘ ế ố Ḗ Ṓ Ṑ Ṍ Ǘ Ế Ố"
FIXED = "Ā́ Ɔ̄́ Ɛ̄̀ Ã́ Ɔ̃́ Ɔ̊́ Ã̉ Ɔ̃̉"


def split(text):
    """[(letter, [above marks], [other marks])] of an NFC string."""
    out = []
    for c in ud.normalize("NFD", text):
        if ud.combining(c):
            out[-1][1 if ud.combining(c) == 230 else 2].append(c)
        else:
            out.append((c, [], []))
    return out


def flat(text):
    """The text with the second above mark of each letter as its capital form."""
    out = []
    for c, above, other in split(text):
        first = ud.normalize("NFC", c + "".join(other) + "".join(above[:1]))
        out.append(first + "".join(chr(FLAT[m]) if m in FLAT else m for m in above[1:]))
    return "".join(out)


def composed(letter):
    """A double-accented letter from the letter with its first accent and the second as a mark."""
    c, above, _ = split(letter)[0]
    return ud.normalize("NFC", c + above[0]) + CGJ + "".join(above[1:])


def build(style):
    patch = FONTS[f"{style}_patch"]
    font = TTFont(patch["path"])
    cmap = font.getBestCmap()
    sub = next(s for s in find_mark_to_base_subtables(font, patch["lookup_index"]) if cmap[0x0301] in s.MarkCoverage.glyphs)
    rise = CAPITAL_CLEARANCE - CLEARANCE
    for letter, _ in lowercase_letters(cmap):
        record, _ = get_base_record_for_glyph(sub, cmap[ord(letter)])
        xy = record is not None and get_anchor_from_baserec(record, ABOVE)
        if xy:
            set_anchor_in_baserec(record, ABOVE, round(xy[0] + rise * SLOPE[style]), xy[1] + rise)
    if any(cp in cmap for cp in FLAT.values()):
        raise ValueError("a code point of FLAT is in the font")
    for table in font["cmap"].tables:       # tables may share one dict
        if table.isUnicode():
            for mark, cp in FLAT.items():
                table.cmap[cp] = CAP_FORMS[ord(mark)]
    path = Path(f"fonts/LibertinusSerif-{FILES[style]}-flatstack.otf")
    save_renamed(font, path)
    return path


class Shaper:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def stack(self, text):
        """(gap to the first mark, top) of the last mark of a letter with two."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {})
        run = [(self.font.glyph_to_string(i.codepoint), p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

        def bounds(glyph):
            pen = BoundsPen(self.glyphs)
            self.glyphs[glyph].draw(pen)
            return pen.bounds
        (first, y1), (last, y2) = run[-2], run[-1]
        return round(bounds(last)[1] + y2 - bounds(first)[3] - y1), round(bounds(last)[3] + y2)


def tex(s):
    return "".join(f'\\char"{ord(c):04X} ' if ord(c) > 126 else c for c in s) + "{}"


def groups(style):
    out = [r"\begin{tabular}{@{}>{\footnotesize}p{2.6cm}" + "l@{\\hspace{24pt}}" * len(GROUPS) + "@{}}",
           rf"\textbf{{{style.replace('_', ' ')}}} & " + " & ".join(rf"\footnotesize {n}" for n, _ in GROUPS) + r" \\"]
    for label, fam, f in (("ordinary (patch)", "", lambda t: t), ("flat", r"\Flat", flat)):
        cells = []
        for _, samples in GROUPS:
            cells.append(rf"{{{fam}\Sample{SWITCH[style]} " + r"\hspace{5pt}".join(
                (r"\textcolor{gray}{%s}" if len(split(t)[0][1]) == 1 else "%s") % tex(f(ud.normalize("NFC", t))) for t in samples.split()) + "}")
        out.append(f"{label} & " + " & ".join(cells) + r" \\[5pt]")
    return "\n".join([*out, r"\end{tabular}\par\vspace{3pt}"])


def rows(samples, variants, size, gap):
    out = [r"\begin{tabular}{@{}>{\footnotesize}p{4.6cm} l@{}}"]
    for style in FILES:
        for k, (label, fam, f) in enumerate(variants):
            text = rf"\hspace{{{gap}}}".join(tex(f(ud.normalize("NFC", t))) for t in samples)
            out.append(rf"{style.replace('_', ' ')}{label} & {{{fam}{size}{SWITCH[style]} {text}}} \\[{7 if k == len(variants) - 1 else 2}pt]")
    return "\n".join([*out, r"\end{tabular}\par"])


def gap_table(patch, test):
    pairs = ["ã́", "ã̀", "ã̂", "ã̌", "ɔ̃́", "ɔ̃̀", "ɔ̃̂", "ɔ̃̌"][4:]
    out = [r"\begin{tabular}{@{}l" + "r@{\\hspace{5pt}}r@{\\hspace{20pt}}" * len(pairs) + "}",
           " & " + " & ".join(rf"\multicolumn{{2}}{{l}}{{{tex(p)}}}" for p in pairs) + r" \\ \hline"]
    for style in FILES:
        cells = []
        for p in pairs:
            (g0, t0), (g1, t1) = patch[style].stack(ud.normalize("NFC", p)), test[style].stack(flat(p))
            cells.append(rf"{g0}, {t0} & \textit{{{g1}, {t1}}}")
        out.append(style.replace("_", " ") + " & " + " & ".join(cells) + r" \\")
    return "\n".join([*out, r"\end{tabular}\par"])


def size_table():
    """Width x height of the acute: ordinary, flat, and as drawn on the designer's double-accented letters."""
    out = [r"\begin{tabular}{@{}lllll}", r" & ordinary & flat & on ḗ & on Ṓ \\ \hline"]
    for style in FILES:
        font = TTFont(FONTS[f"{style}_patch"]["path"])
        cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
        size = lambda b: rf"{b[2] - b[0]:.0f} $\times$ {b[3] - b[1]:.0f}"
        # on both letters the acute is the contour with the highest top among those narrower than the macron
        drawn = lambda c, low: max((b for b in _contour_bounds(glyphs, cmap[ord(c)]) if b[1] > low and b[3] - b[1] > 80), key=lambda b: b[3])
        out.append(" & ".join([style.replace("_", " "), size(_contour_bounds(glyphs, cmap[0x0301])[0]), size(_contour_bounds(glyphs, "acute.cap")[0]),
                               size(drawn("ḗ", 480)), size(drawn("Ṓ", 660))]) + r" \\")
    return "\n".join([*out, r"\end{tabular}\par"])


def write_sheet():
    test = {style: Shaper(build(style)) for style in FILES}
    patch = {style: Shaper(FONTS[f"{style}_patch"]["path"]) for style in FILES}
    options = lambda tag: (f"Path=../fonts/, UprightFont=LibertinusSerif-Regular-{tag}.otf, BoldFont=LibertinusSerif-Semibold-{tag}.otf, "
                           f"ItalicFont=LibertinusSerif-Italic-{tag}.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-{tag}.otf")
    same = lambda t: t
    Path("tex/flat_stacks_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[{options('patch')}]{{LibertinusSerifPatch}}",
        rf"\newfontfamily\Flat[{options('flatstack')}]{{Flatstack}}",
        r"\newcommand\Sample{\fontsize{29}{35}\selectfont}",
        r"\begin{document}",
        r"\section*{Two above marks on lowercase letters: ordinary or flat second mark}",
        r"\textbf{Decided 2026-12-24: ordinary, as in the patch.} The tone mark then has the same shape on ã as on a. "
        r"\textcolor{gray}{Gray}: the letter with the tone mark alone, always ordinary. Flat: the capital form, 190 above the first mark's top, as after capitals.\par\medskip",
        *(groups(s) for s in FILES),
        r"\newpage",
        r"\section*{In words (LangSci 74)}",
        rows(WORDS, [(", ordinary", "", same), (", flat", r"\Flat", flat)], r"\LARGE", "1.1em"),
        r"\section*{Gap to the first mark, and top of the second}",
        r"Font units; ordinary, then \textit{flat}. The ascender is at 698, the line height at 894.\par\medskip",
        gap_table(patch, test),
        r"\newpage",
        r"\section*{The designer's double-accented letters}",
        r"Designer: the glyphs that text gets now. Composed: the first accent as drawn, the second mark by the patch's rule (ordinary on lowercase, flat on capitals).\par\medskip",
        rows(DESIGNER.split(), [(", designer", "", same), (", composed", "", composed)], r"\Sample", "0.45em"),
        r"\newpage",
        r"\section*{The acute, width $\times$ height}",
        r"On double accents the designer drew a third acute, narrower than both others.\par\medskip",
        size_table(),
        r"\section*{Fixed 2026-12-24: capitals with two marks}",
        r"The second mark is now flat after a mark that has no flat form (macron, ring), and a second hook above is ordinary on every capital.\par\medskip",
        rows(FIXED.split(), [("", "", same)], r"\Sample", "0.6em"),
        r"\end{document}", ""]), encoding="utf-8")
