"""
Sheet for stage 9a2 (font_patching_attached.py, 2026-12-29): the ogonek and hooks U+0328 U+0322 U+0321 and the
overlays U+0334-U+0338, patch and before, on the letters of LangSci's books and beside the precomposed letters.

build() writes fonts/*-attachedbefore.otf, the patched fonts with the designer's anchors of the three classes (seconds);
write_sheet() writes tex/attached_test_sheet.tex.
"""

from pathlib import Path

from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_attached import ATTACHED_CLASS, CEDILLA_CLASS, NEW_CLASS, OGONEK, OVERLAY_CLASS
from .font_patching_inherit import find_mark_to_base_subtables, get_base_record_for_glyph
from .font_source import open_original

OUT = Path("tex/attached_test_sheet.tex")
FILES = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}


def _subtable(font, style):
    glyph, lookup = font.getBestCmap()[OGONEK], FONTS[style]["lookup_index"]
    return next(s for s in find_mark_to_base_subtables(font, lookup) if glyph in s.MarkCoverage.glyphs)


def build():
    """The patched fonts with the three classes as the designer left them (without the dotless forms' copies)."""
    for style, name in FILES.items():
        font, original = TTFont(f"fonts/LibertinusSerif-{name}-patch.otf"), open_original(style)
        new, old = _subtable(font, style), _subtable(original, style)
        for cls in (ATTACHED_CLASS[style], CEDILLA_CLASS[style], OVERLAY_CLASS[style]):
            has = not (style in NEW_CLASS and cls == OVERLAY_CLASS[style])
            for glyph, rec in zip(new.BaseCoverage.glyphs, new.BaseArray.BaseRecord):
                source, _ = get_base_record_for_glyph(old, glyph)
                rec.BaseAnchor[cls] = source.BaseAnchor[cls] if has and source else None
            for glyph, rec in zip(new.MarkCoverage.glyphs, new.MarkArray.MarkRecord):
                if has and rec.Class == cls and glyph in old.MarkCoverage.glyphs:
                    rec.MarkAnchor = old.MarkArray.MarkRecord[old.MarkCoverage.glyphs.index(glyph)].MarkAnchor
        save_renamed(font, Path(f"fonts/LibertinusSerif-{name}-attachedbefore.otf"))


def _on(mark, letters):
    return [c + mark for c in letters]


SECTIONS = [
    ("1. Ogonek U+0328, the letters in LangSci's books",
     "The last five are the designer's precomposed letters. The ogonek stands on the new letters as it is drawn there: "
     "ı n ɪ as į, ɔ s as ǫ, ʌ as Ą, ž as Ę, V on its point.",
     [*_on("\u0328", "Vnıɔʌɪsž"), "ɔ\u0328\u0301", "ı\u0328\u0301", *"įǫųĄĘ"]),
    ("2. Ogonek U+0328, other vowels",
     "Not in the books, but nasal vowels are written this way. They follow the same rules, except ʉ ɯ ɑ (last three): their stem ends in a spur, not in a serif or a curl, so the ogonek joins the stem itself.",
     _on("\u0328", "ɛəʊɐæœøɨʉɯɑ")),
    ("3. Retroflex hook U+0322",
     "The first six are in the books; ɺ is the one clear retroflex. The last five are the precomposed retroflex letters.",
     [*_on("\u0322", "ɺuaiáítdnlr"), *"ʈɖɳɭɽ"]),
    ("4. Palatalized hook U+0321",
     "In the books once, on n. The stroke is on the same axis as the retroflex hook's.",
     _on("\u0321", "ntdlrsz")),
    ("5. Tilde overlay U+0334",
     "The first six are in the books. On ɐ a g it goes into the counter of the bowl. ɫ, last, is precomposed.",
     [*_on("\u0334", "dnlbtɐ"), *_on("\u0334", "agmprsz"), "ɫ"]),
    ("6. Bars U+0335 (short) and U+0336 (long)",
     "Short on q o í ı, long on i b ɡ u λ: all in the books. ɨ ʉ ɵ, last, are precomposed.",
     [*_on("\u0335", "qoíı"), *_on("\u0336", "ibɡuλ"), *"ɨʉɵ"]),
    ("7. Solidus U+0337 (short) and U+0338 (long)",
     "Short on o t (each once in the books) and c e u; long on capitals, not in the books. ø Ø are precomposed.",
     [*_on("\u0337", "otceu"), "ø", *_on("\u0338", "OTVN"), "Ø"]),
    ("8. Cedilla U+0327",
     "The first nine are in the books. Its upper end is on the middle of the foot, under the bowl of a and the middle stem of m. ç ȩ ţ Ȩ, last, are precomposed.",
     [*_on("\u0327", "iíauoɛvzOəɔ"), *_on("\u0327", "mM"), *"çȩţȨ"]),
]


def _tex(text):
    return "".join(c if not 0x300 <= ord(c) <= 0x36F else f'\\char"{ord(c):04X} ' for c in text)


def write_sheet():
    blocks = []
    for title, note, items in SECTIONS:
        lines = [r"\begin{minipage}{\textwidth}", rf"\subsection*{{{title}}}", note + r"\par\smallskip"]
        for label, font, shape in (("regular", "", ""), ("italic", "", r"\itshape"), ("semibold", r"\bfseries", ""),
                                   ("semibold italic", r"\bfseries", r"\itshape")):
            for state, family in (("patch", ""), ("before", r"\Before")):
                cells = "".join(rf"\makebox[0.92cm][l]{{{_tex(x)}}}" for x in items)
                lines.append(rf"\makebox[2.85cm][l]{{\footnotesize {label}, {state}}}{{{family}{font}{shape}\fontsize{{25}}{{31}}\selectfont {cells}}}\par")
            lines.append(r"\vspace{3pt}")
        blocks.append("\n".join([*lines, r"\end{minipage}\par\bigskip"]))
    fonts = ("BoldFont=LibertinusSerif-Semibold-{0}.otf, ItalicFont=LibertinusSerif-Italic-{0}.otf, "
             "BoldItalicFont=LibertinusSerif-SemiboldItalic-{0}.otf")
    OUT.write_text(r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}
\geometry{a4paper,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{2pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, """ + fonts.format("patch") + r"""]
\newfontfamily\Before{LibertinusSerif-Regular-attachedbefore.otf}[Path=../fonts/, """ + fonts.format("attachedbefore") + r"""]
\begin{document}
\section*{Ogonek, hooks, cedilla and overlays}
In the patch: the designer's anchors of these marks are deleted, and a chosen set of letters gets new ones. Which part of a letter the mark hangs from (the stem, the foot of the bowl, the point of V) was chosen by hand for each shape; the place itself is measured on each style's outline. The ogonek follows the precomposed į ǫ Ą Ę, the hooks continue the stem, the cedilla goes under the middle of the foot, and an overlay crosses the middle of the letter, or goes where ɨ ʉ ŧ ɫ have their bar or tilde. Approved 2026-12-29. ``Before'' has the designer's anchors.\par\medskip
""" + "\n".join(blocks) + "\n\\end{document}\n", encoding="utf-8")
    print(f"wrote {OUT}")
