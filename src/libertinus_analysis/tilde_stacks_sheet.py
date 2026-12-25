"""
Test sheet for a tone mark over a tilde on letters with no precomposed tilde
form (ɔ̃́ ɛ̃̀): the mark-to-mark rule (stage 9d, font_patching_marktomark.py; approved
2026-12-24), against the finished ã́ (stage 9a) and Gentium Plus.
"""

import csv
import unicodedata as ud
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_patching_stacking import SLOPE, _contour_bounds

FILES = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}
SWITCH = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
TILDE = "\u0303"
TONES = {"\u0301": "acute", "\u0300": "grave", "\u0304": "macron", "\u0302": "circumflex", "\u030C": "caron"}
LETTERS = "ɔɛɪʊɨ"
OTHER = ["ə̃́", "æ̃́", "ɑ̃́", "ɔ̄́", "ɛ̄́", "ə̄́", "ɪ̆̀", "ə̆́", "ɛ́̀", "ɛ̂̃", "ə̂̃", "ŋ̈̀", "ɔ̃̏", "ɔ̊́", "ɔ̰̃́", "Ɔ̃́", "Ɛ̃̀", "Ɔ̄́", "Ɛ̂̃"]
WORDS = ["àɲɔ̃́", "àbɔ́nɪ̃́ɛ̃́nɪ́", "àmɪ̃̀ɛ̃̀", "kùòsánã́ɔ̃̀", "báɲʊ̃̀ã̀lúró", "bʊ̃́ʊ̃́ná", "hɔ̃̄sɪ̄", "ɨ̃ʔɨ̃́"]


class Shaper:
    def __init__(self, style):
        self.slope = SLOPE[style]
        path = str(FONTS[f"{style}_patch"]["path"])
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {})
        out, pen = [], 0
        for i, p in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((self.hb.glyph_to_string(i.codepoint), pen + p.x_offset, p.y_offset))
            pen += p.x_advance
        return out

    def bounds(self, glyph, dx, dy):
        pen = BoundsPen(self.glyphs)
        self.glyphs[glyph].draw(pen)
        x0, y0, x1, y1 = pen.bounds
        return x0 + dx, y0 + dy, x1 + dx, y1 + dy

    def stack(self, text):
        """(gap, offset) of the last mark over the tilde: ink to ink, and centre to centre along the slant."""
        run = self.shape(text)
        mark = self.bounds(*run[-1])
        if len(run) == 3:
            tilde = self.bounds(*run[1])
        else:       # ã: the tilde is its topmost contour
            tilde = max(_contour_bounds(self.glyphs, run[0][0]), key=lambda b: b[3])
        rise = (mark[1] + mark[3] - tilde[1] - tilde[3]) / 2
        return round(mark[1] - tilde[3]), round((mark[0] + mark[2] - tilde[0] - tilde[2]) / 2 - rise * self.slope)


def tex(s):
    return "".join(f'\\char"{ord(c):04X} ' if ord(c) > 126 else c for c in ud.normalize("NFC", s))


def main_table(style):
    groups = len(TONES)
    out = [r"\begin{tabular}{@{}>{\footnotesize}p{2.1cm}" + r"*{%d}{c@{\hspace{5pt}}c@{\hspace{3pt}}c@{\hspace{3pt}}c@{\hspace{3pt}}c@{\hspace{3pt}}c@{\hspace{14pt}}}@{}}" % groups]
    out.append(rf"\textbf{{{style.replace('_', ' ')}}} & " + " & ".join(rf"\multicolumn{{6}}{{l}}{{\footnotesize {n}}}" for n in TONES.values()) + r" \\")
    for label, font in (("patch", ""), ("Gentium Plus", r"\FGentium")):
        cells = []
        for tone in TONES:
            cells.append(rf"{{{font}\Sample{SWITCH[style]} \textcolor{{blue}}{{{tex('a' + TILDE + tone)}}}}}")
            cells += [rf"{{{font}\Sample{SWITCH[style]} {tex(b + TILDE + tone)}}}" for b in LETTERS]
        out.append(rf"{label} & " + " & ".join(cells) + r" \\[7pt]")
    return "\n".join([*out, r"\end{tabular}\par\vspace{5pt}"])


def numbers(shapers):
    out = [r"\begin{tabular}{@{}l" + "rr@{\\hspace{18pt}}" * len(TONES) + "}",
           " & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{n}}}" for n in TONES.values()) + r" \\",
           " & " + " & ".join(["ã & ɔ̃"] * len(TONES)) + r" \\ \hline"]
    for style, s in shapers.items():
        cells = []
        for tone in TONES:
            for b in "aɔ":
                gap, off = s.stack(b + TILDE + tone)
                cells.append(rf"{gap}, ${off:+d}$" if off else f"{gap}, 0")
        out.append(style.replace("_", " ") + " & " + " & ".join(cells) + r" \\")
    return "\n".join([*out, r"\end{tabular}\par"])


def lines(samples, rows, sep):
    out = [r"\begin{tabular}{@{}>{\footnotesize}p{3.6cm} l@{}}"]
    for style in FILES:
        for label, font in rows:
            text = sep.join(tex(t) + "{}" for t in samples)
            out.append(rf"{style.replace('_', ' ')}{label} & {{{font}\LARGE{SWITCH[style]} {text}}} \\[4pt]")
    return "\n".join([*out, r"\end{tabular}\par"])


def books():
    """{tone: (books, occurrences)} of the most widespread letter with tilde + tone, from run_count_combos.py."""
    out = {}
    with open("data/combo_counts.tsv", encoding="utf8") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            c = r["combo"]
            if len(c) == 3 and c[1] == TILDE and c[2] in TONES and r["script"] == "latin":
                b, n = out.get(c[2], (0, 0))
                out[c[2]] = (max(b, int(r["books"])), n + int(r["n"]))
    return out


def write_sheet():
    shapers = {style: Shaper(style) for style in FILES}
    used = "; ".join(f"{TONES[t]} {n:,} times, up to {b} books per letter" for t, (b, n) in sorted(books().items(), key=lambda x: -x[1][1]))
    Path("tex/tilde_stacks_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        r"\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]",
        r"\newfontfamily\Orig[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf]{LibertinusSerif-Regular.otf}",
        r"\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{Gentium Plus}",
        r"\newcommand\Sample{\fontsize{30}{36}\selectfont}",
        r"\begin{document}",
        r"\section*{A tone mark over a tilde: ɔ̃́ like ã́}",
        r"\textbf{Approved 2026-12-24, in the patch (stage 9d):} the second mark goes where it goes on ã, by the rule already in the patch for precomposed letters: anchor 170 above the tilde's top "
        r"(190 for capital forms), on the tilde's axis. \textcolor{blue}{Blue}: ã, already in the patch, the model to match. "
        r"The original fonts: {\Orig\Large " + " ".join(tex(t) + "{}" for t in ("ɔ̃́", "ɛ̃̀", "ɔ̃̄")) + r" \bfseries " + " ".join(tex(t) + "{}" for t in ("ɔ̃́", "ɛ̃̀", "ɔ̃̄")) + "}.\\par\\bigskip",
        *(main_table(s) for s in FILES),
        r"\newpage",
        r"\section*{Measurements}",
        r"Gap between the tilde and the second mark (ink, vertical), and the second mark's centre right ($+$) or left ($-$) of the tilde's, along the slant. Font units.\par\medskip",
        numbers(shapers),
        r"\medskip In LangSci's TeX sources, on letters without a precomposed tilde form: " + used + ".",
        r"\section*{Words from the books (LangSci 74 and 495)}",
        lines(WORDS, [("", "")], r"\hspace{1.1em}"),
        r"\newpage",
        r"\section*{The same rule on other pairs of above marks}",
        r"The lookup covers every above mark, so these change too. Those with a below mark keep it.\par\medskip",
        lines(OTHER, [("", ""), (", Gentium", r"\FGentium")], r"\hspace{0.55em}"),
        r"\end{document}", ""]), encoding="utf-8")
