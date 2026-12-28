"""
Test sheet for U+031A (left angle above; IPA "no audible release") on the
stops and m n ŋ: the patched fonts (stages 7d and 9c, decided 2026-12-27: after
the letter, like the release marks ʰ ⁿ ˡ), against the original fonts, Gentium
Plus and TIPA; in transcriptions from LangSci's books; after every letter; and
patched the other release marks before a closing bracket.

Writes tex/corner_test_sheet.tex (no fonts). Run after run_patch_font.py.
"""

import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from data.tipa_t3 import T3

from .font_context import FONTS
from .font_patching_corneranchors import ASPIRATION, BRACKET, NASALS, STOPS, STRESS
from .font_patching_inherit import glyph_points

STYLES = ["regular", "italic", "semibold", "semibold_italic"]
LABEL = {"regular": "regular", "italic": "italic", "semibold": "semibold", "semibold_italic": "semibold italic"}
SWITCH = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries", "semibold_italic": r"\bfseries\itshape"}
GENTIUM = {"regular": "GentiumPlus-Regular.ttf", "italic": "GentiumPlus-Italic.ttf",
           "semibold": "GentiumPlus-Bold.ttf", "semibold_italic": "GentiumPlus-BoldItalic.ttf"}
TIPA = {"regular": "tipa10", "italic": "tipasl10", "semibold": "tipabx10", "semibold_italic": "tipabs10"}
OUT = Path("tex/corner_test_sheet.tex")

CORNER = 0x031A
# The letters U+031A follows in ../raw_texfiles, by frequency (2026-12-27).
ATTESTED = [ord(c) for c in "tkpɓbcg"]
BASES = ATTESTED + NASALS + [cp for cp in STOPS if cp not in ATTESTED]


def ink(a, b):
    return min(math.dist(p, q) for p in a for q in b)


# --- measuring ---------------------------------------------------------------

class Font:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self.scale = 1000 / self.tt["head"].unitsPerEm

    def gaps(self, cps):
        """(ink distance first-second glyph, second-third), in 1000 units."""
        buf = hb.Buffer()
        buf.add_codepoints(cps)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {})
        x, inks = 0, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            inks.append([(px + x + pos.x_offset, py + pos.y_offset)
                         for px, py in glyph_points(self.gs, self.order[info.codepoint])[::2]])
            x += pos.x_advance
        if len(inks) != 3:
            raise ValueError(f"{cps}: {len(inks)} glyphs")
        return tuple(round(ink(a, b) * self.scale) for a, b in zip(inks, inks[1:]))


# --- the sheet ---------------------------------------------------------------

PATCHED, ORIGINAL = ("patched", ""), ("original", r"\FOrig")
GENT = ("Gentium Plus", r"\FGentium")

# (transcription, meaning, source: volume). U+02FA in the source is given as U+031A.
WORDS = [
    ("[ˈɐŋ.kɐt̚]", "lift", "78"),
    ("[ˈa.dʊk̚]", "beat", "78"),
    ("[ˈba.lɐp̚]", "race", "78"),
    ("[ˈskrɪp̚.sɪ]", "minithesis", "78"),
    ("[ˈhu.kat̚]", "fishing net", "344"),
    ("[ˈka.cok̚]", "to be angry", "344"),
    ("[ko.ˈkɔt̚]", "common mynah", "445"),
    ("[ɣa.ˈkɔːp̚]", "wild", "445"),
    ("[xɨz.ˈmæt̚]", "service", "517"),
    ("[t͡ʃæp̚]", "left", "517"),
    ("[muxkʰ]", "navel", "563"),
    ("[pɔt̚.tɔ]", "while", "17"),
    ("[ʧaːjp̚.matʰ]", "to laugh", "17"),
    ("[at̚na-m]", "", "17"),
    ("[tʰɹənsˈkɹɪp̚ʃn̩]", "transcription", "420"),
    ("[ˈtã.naɓ̚ˈnaχ]", "his sister", "563"),
    ("[ĩɴ.ˈq’aɓ̥̚]", "my hand", "563"),
    ("[hit̪̚ ˈmɔːnlɛa]", "our husband", "228"),
    ("[jòp̚tìŋ]", "smoke from a stick", "563"),
    ("[dɛ́b̚]", "man", "491"),
    ("[pɔ́g̚]", "woman", "491"),
]
MADE_UP = [("[ˈsʌn̚ˌdeɪ]", ""), ("[ˈlɒŋ̚ˌbəʊ]", ""), ("[ˈkæm̚p̚t]", "")]
# Patterns, not words: X is each letter of BASES.
FRAMES = ["[laX̚]", "[ˈlɒX̚ˌbəʊ]", "[ˈtã.naX̚ˈnaχ]"]
FINALS = "tkpɓdcgn"
STRING = "[ˈa.dʊk̚] [ˈɐŋ.kɐt̚] [ˈba.lɐp̚] [naɓ̥̚] [naɓ̚ˈnaχ] [pɔt̚.tɔ] [p̚, t̚, k̚] /tɛp̚/ (sap̚) <ik̚>"


def esc(text):
    return text.replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def combos(second, sep=r"\hspace{0.62em}"):
    return sep.join(f'\\char"{cp:04X}\\char"{second:04X}' for cp in BASES)


T3_CODES = {uni: code for code, _, uni in T3.values() if uni}


def tipa(text):
    """Text as T3 codes, U+031A as TIPA's corner; None if a character is not in tipa10."""
    out = []
    for ch in text:
        if ch == "\u031a":
            out.append(r"\char94 ")
        elif ch == " ":
            out.append(r"\ ")
        elif ch in T3_CODES:
            out.append(rf"\char{T3_CODES[ch]} ")
        elif ch in "[].,()/-":
            out.append(rf"\char{ord(ch)} ")
        elif ch == "ɡ":
            out.append(r"\char103 ")
        else:
            return None
    return "".join(out)


def rows(style, lines, size=r"\Large"):
    L = [r"\begin{tabular}{@{}>{\footnotesize}p{2.4cm} l@{}}"]
    L += [rf"{name} & {{{fam}{size}{SWITCH[style]} {body}}} \\[4pt]" for (name, fam), body in lines]
    return "\n".join(L + [r"\end{tabular}\par\medskip"])


def tipa_row(style):
    cells = [tipa(chr(cp) + "\u031a") or r"\hspace{0.6em}" for cp in BASES]
    return ("TIPA", ""), rf"\upshape\mdseries\Tipa{TIPA[style][:-2]} " + r"\hspace{8pt}".join(cells)


def _style(style):
    """The table cells per base."""
    patch, orig = Font(FONTS[f"{style}_patch"]["path"]), Font(FONTS[style]["path"])
    gentium = Font(Path("fonts") / GENTIUM[style])
    return {cp: ["{} / {} / {}".format(*font.gaps([cp, second, BRACKET]), font.gaps([cp, second, STRESS])[1])
                  for font, second in ((patch, CORNER), (patch, ASPIRATION), (orig, CORNER), (gentium, CORNER))]
             for cp in BASES}


def write_corner_sheet():
    with ProcessPoolExecutor(4) as pool:
        results = dict(zip(STYLES, pool.map(_style, STYLES)))

    L = [r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{array}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\FOrig[Path=../fonts/, UprightFont=LibertinusSerif-Regular.otf, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]{Libertinus original}
\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{Gentium Plus}"""]
    L += [rf"\font\Tipa{t[:-2]}={t} at 14pt" for t in TIPA.values()]
    L.append(r"""\begin{document}
\section*{No audible release U+031A, placed like the other releases}
Decided 2026-12-27. The mark stands after the letter, like the release marks ʰ ⁿ ˡ, and as in Gentium Plus and TIPA, with its foot on the x-height.
It starts at ʰ's side space, farther only for a hook, and has a width of its own: ˡ's distance to a following ], more before ˈ.

\subsection*{The stops and m n ŋ}
First the letters attested in LangSci's books, by frequency (t k p ɓ b c g), then the nasals, then the other stops. TIPA's italic is its slanted font; letters missing from it are left blank.
""")
    for s in STYLES:
        L += [rf"\textbf{{{LABEL[s]}}}\par",
              rows(s, [(PATCHED, combos(CORNER)), (("ʰ, for comparison", ""), combos(ASPIRATION)),
                       (ORIGINAL, combos(CORNER)), (GENT, combos(CORNER)), tipa_row(s)], r"\large")]

    L.append(r"""\newpage\subsection*{In transcriptions}
Words from the books (volume number at the right; spacing ˺ given as U+031A). TIPA is shown where the word needs no accent.

\begin{tabular}{@{}l@{\hspace{1.6em}}l@{\hspace{1.6em}}l@{\hspace{1.6em}}l@{\hspace{1.6em}}l@{\hspace{1em}}>{\footnotesize}r@{}}
\footnotesize patched & \footnotesize original & \footnotesize Gentium Plus & \footnotesize TIPA & & \\[2pt]""")
    for word, gloss, source in WORDS + [(w, g, "made up") for w, g in MADE_UP]:
        t = tipa(word)
        L.append(rf"{{\Large {word}}} & {{\Large {word}}} & {{\FGentium\large {word}}} & "
                 + (rf"{{\Tipatipa {t}}}" if t else "")
                 + f" & {'‘' + gloss + '’' if gloss else ''} & {source} " + r"\\[1.5pt]")
    L.append(r"\end{tabular}")

    L.append(r"""\newpage\subsection*{After every letter: before ], before ˌ and before ˈ}
Patterns, not words: [ˈlɒŋ̚ˌbəʊ] and [ˈtã.naɓ̚ˈnaχ] with each letter in turn.

{\setlength{\tabcolsep}{5pt}\begin{tabular}{@{}""" + "lll@{\\hspace{0.9cm}}" * 3 + r"""@{}}
""" + " & ".join(rf"\multicolumn{{3}}{{l}}{{\footnotesize {n}}}" for n in ("patched", "original", "Gentium Plus")) + r" \\[2pt]")
    for cp in BASES:
        L.append(" & ".join(f"{{{fam}{size} {fr.replace('X', chr(cp))}}}" for fam, size in
                            (("", r"\large"), ("", r"\large"), (r"\FGentium", r"\normalsize")) for fr in FRAMES) + r" \\[-0.6pt]")
    L.append(r"\end{tabular}}")

    L.append(r"""\newpage\subsection*{Release marks before a closing bracket}
No mark, ̚, aspirated ʰ, nasal ⁿ, lateral ˡ and ejective ʼ in final position. The rows without a font name are the patched fonts.
""")
    for s in STYLES:
        def finals(mark):
            return r"\hspace{0.7em}".join(f"[la{c}{mark}]" for c in FINALS)
        lines = [(("no mark", ""), finals("")), (PATCHED, finals("\u031a"))]
        lines += [((m, ""), finals(m)) for m in "ʰⁿˡʼ"]
        lines += [(ORIGINAL, finals("\u031a")), (("Gentium Plus ̚", r"\FGentium"), finals("\u031a")), (("Gentium Plus ʰ", r"\FGentium"), finals("ʰ"))]
        half = "\\begin{minipage}[t]{0.5\\linewidth}" + rf"\textbf{{{LABEL[s]}}}\par" + rows(s, lines, r"\large") + r"\end{minipage}"
        L.append(half + ("%" if s in ("regular", "semibold") else r"\par\bigskip"))

    L.append(r"\newpage\subsection*{In the four styles, and in running text}")
    for s in STYLES:
        L += [rf"\textbf{{{LABEL[s]}}}\par", rows(s, [(f, esc(STRING)) for f in (PATCHED, ORIGINAL, GENT)])]
    text = ("In final position the stops are unreleased: \\textit{aduk} [ˈa.dʊk̚] ‘beat’, \\textit{angkat} [ˈɐŋ.kɐt̚] ‘lift’ and "
            "\\textit{balap} [ˈba.lɐp̚] ‘race’. The same holds before another consonant, as in \\textit{skripsi} [ˈskrɪp̚.sɪ] ‘minithesis’, "
            "so [p̚], [t̚] and [k̚] never contrast with [pʰ], [tʰ] and [kʰ]. An implosive can be unreleased before a stressed syllable, [naɓ̚ˈnaχ], "
            "and so can a nasal: [m̚], [n̚], [ŋ̚].")
    L.append(r"\textbf{Running text} (invented; the words are Papuan Malay, volume 78, and one from volume 563)\par\smallskip")
    L.append(r"\begin{tabular}{@{}p{8.6cm}@{\hspace{0.8cm}}p{8.6cm}@{\hspace{0.8cm}}p{8.6cm}@{}}")
    L.append(r"\footnotesize patched & \footnotesize original & \footnotesize Gentium Plus \\")
    L.append(rf"{{ {text}}} & {{{text}}} & {{\FGentium\small {text}}} \\ \end{{tabular}}")

    L.append(r"""\newpage\subsection*{Measured}
Nearest ink distance from the letter to the mark / from the mark to a following ] / to a following ˈ, in 1000 units; ʰ is Libertinus's own ʰ in the same place.

{\scriptsize\setlength{\tabcolsep}{4pt}\begin{tabular}{@{}l""" + " rrrr" * 4 + r"""@{}}
 & """ + " & ".join(rf"\multicolumn{{4}}{{c}}{{{LABEL[s]}}}" for s in STYLES) + r""" \\
""" + " & patched & ʰ & original & Gentium" * 4 + r""" \\ \hline""")
    for cp in BASES:
        cells = [c for s in STYLES for c in results[s][cp]]
        L.append(f"{chr(cp)} & " + " & ".join(cells) + r" \\")
    L += [r"\end{tabular}}", r"\end{document}"]
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
