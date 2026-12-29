"""
Test sheet for two marks below a letter (2026-12-28): mark-to-mark (d̪̥, stage 9d) and a below anchor
on letters that already have a mark below, a cedilla or an ogonek (ḏ̣ ç̣ ǫ̱, stage 9a).
"""

from pathlib import Path

from .kerning_sheet import STYLES, family, original, patched, words

PAIRS = "d̪̥ l̩̥ d̩̥ ʟ̥͓ a̰̣ ð̞̞ ɖ̪̥"  # no precomposed letter: the shaper keeps both marks
LETTERS = "ḍ̠ ḏ̣ ṯ̣ ṣ̱ ạ̱ ç̣ ç̟ ǫ̱ ę̱ ę̱́ ą̱ į̱ ị̱ ș̱ Ḍ̱ Ǫ̱"
WORDS = "ʔaḏ̣əllan ɕid̪̥ ˈbɛç̣ɐ nọ̄ɡl̩̥̄ agékdǫ̱hneˀ gatgwę̱́ˀdaˀ"


def write_sheet():
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    fonts = (("released", r"\Orig"), ("patch", ""), ("Gentium Plus", r"\Gentium"), ("Noto Serif", r"\Noto"))
    Path("tex/below_stacks_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        family(r"\Orig", "Released", [original(s) for s in STYLES]),
        family(r"\Gentium", "Gentium", [f"GentiumPlus-{x}.ttf" for x in ("Regular", "Italic", "Bold", "BoldItalic")]),
        family(r"\Noto", "Noto", [f"NotoSerif-{x}.ttf" for x in ("Regular", "Italic", "Bold", "BoldItalic")]),
        r"\begin{document}",
        r"\section*{1. Mark-to-mark: the second mark hangs from the first mark}",
        r"No precomposed letter exists, so both marks stay glyphs (stage 9d). "
        r"\textbf{In the patch, approved 2026-12-28:} the second mark is on the first one's axis, its anchor 100 units under the first mark's lowest point. The gap is 38 to 77 units "
        r"(x below: 21), always 10 less than the same mark has under a letter; Brill has 40 to 61, Noto Serif 39 to 72, Gentium Plus 54 to 125 (regular styles). "
        r"The low line U+0332 takes no part.\par\bigskip",
        words(PAIRS, 25, fonts, ("regular", "italic"), "0.7em"),
        r"\newpage",
        words(PAIRS, 25, fonts, ("semibold", "semibold_italic"), "0.7em"),
        r"\newpage",
        r"\section*{2. Mark-to-base: a below anchor on a precomposed letter}",
        r"The letter and its first mark are one glyph, which gets its own below anchor, 100 units under its lowest point (stage 9a). X is the axis of the mark drawn on it; "
        r"under a cedilla or ogonek it is the plain letter's below anchor (ǫ as o), not the middle of the hook. "
        r"ǫ̱ ę̱ (book 398) are the only frequent cases, about 1050 times.\par\medskip",
        words(LETTERS, 22, fonts, ("regular", "italic"), "0.45em"),
        r"\newpage",
        words(LETTERS, 22, fonts, ("semibold", "semibold_italic"), "0.45em"),
        r"\newpage",
        r"\section*{Words from the books}",
        words(WORDS, 22, fonts[:2], tuple(STYLES), "0.9em"),
        r"\end{document}", ""]), encoding="utf-8")
