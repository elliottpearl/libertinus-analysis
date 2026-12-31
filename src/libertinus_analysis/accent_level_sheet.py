# accent_level_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: one height per accent in each style, for what was 4 to 9 off (proposal of 2026-12-30). Test fonts by accent_proposal.build().

    The height is that of the letters that use the accent most (â ê î ô û), or of the most letters. The drawn accents that are off
    go to it (FOOT, TOP); where all the drawn ones agree and the combining mark is off, the mark goes to them, along the slant.
"""

import unicodedata

from .accent_heights_sheet import Heights, _table
from fontTools.ttLib import TTFont

from .accent_proposal import ABOVE, FONTS, PATCH, REST, Proposal, _comparison_paths, path
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .font_context import FONTS as REGISTRY
from .font_patching_inherit import find_mark_to_base_subtables
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLES, _ink_bounds, _other_form

UNEVEN = "accent at another height than on the other letters"
ITALIC, SEMIBOLD, SEMIBOLD_ITALIC = ("italic",), ("semibold",), ("semibold_italic",)
UPRIGHT_HEIGHT = ("regular", "semibold", "semibold_italic")   # the styles whose capital circumflex is at 690

FOOT = [
    ("ĉĝĵŝŵŷẑậệộ", ITALIC, 510, UNEVEN),
    ("ĈĜĤĴŜŴŶẐẬỆỘẦẨỂ", ITALIC, 696, UNEVEN),
    ("Ŝ", UPRIGHT_HEIGHT, 690, UNEVEN),
    ("áéíóúý", ITALIC, 511, UNEVEN),
    ("áŕṕúśýźẃḉ", SEMIBOLD_ITALIC, 504, UNEVEN),
    ("ÀÁ", ITALIC, 697, UNEVEN),
    ("ÃẼ", ITALIC, 698, UNEVEN),
    ("Ẽ", ("regular",), 692, UNEVEN),
    ("Ẽ", SEMIBOLD, 686, UNEVEN),
    ("Ẽ", SEMIBOLD_ITALIC, 688, UNEVEN),
    ("ã", ITALIC, 526, UNEVEN),
    ("ȁ", ("regular", "italic", "semibold_italic"), 482, UNEVEN),
    ("ȁ", SEMIBOLD, 481, UNEVEN),
    ("ǧǰ", ("regular", "italic"), 502, UNEVEN),
    ("ǧǰ", ("semibold", "semibold_italic"), 498, UNEVEN),
]
TOP = [("ḫḪ", SEMIBOLD, -57, UNEVEN)]
HOOK = "\u0309"
MARKS = {
    "regular": {"\u0303": {ABOVE: (-149, 693)}, HOOK: {ABOVE: (-160, 769)}},
    "italic": {"\u0302": {ABOVE: (1, 689)}, "\u0303": {ABOVE: (-7, 693)}, HOOK: {ABOVE: (-3, 769)}},
    "semibold": {"\u0302": {ABOVE: (-128, 696)}, "\u030b": {ABOVE: (-204, 725)}, HOOK: {ABOVE: (-162, 769)}},
    "semibold_italic": {"\u0301": {ABOVE: (-190, 688)}, "\u0341": {ABOVE: (-190, 688)}, HOOK: {ABOVE: (-141, 769)}},
}
MARKS_BY_NAME = {"italic": {"circumflex.cap": {ABOVE: (23, 678)}}}
PROPOSAL = Proposal("accentlevel", "accent_level_test_sheet", "run_accent_level_sheet", "", [], (),
                    marks=MARKS, marks_by_name=MARKS_BY_NAME, foot=FOOT, top=TOP)

INTRO = r"""\section*{One height per accent (proposal, 2026-12-30)}
\textbf{Recommended:} in each style an accent stands at one height on all lowercase letters and at one on all capitals, drawn and combining, as in the comparison fonts (Junicode within 4). The differences are small, 4 to 9 per 1000; this is the last of them in the Latin letters.
\begin{enumerate}\itemsep0pt
\item \textbf{Circumflex, italic:} the height the designer has on â ê î ô û and Â Ê Î Ô Û. The other letters (ĉ ŝ ŵ ŷ \dots, Ĉ Ŝ Ŵ Ŷ \dots, Ậ Ệ Ộ ậ ệ ộ) rise by 5 to 9, Ŝ is lowered 1, and the combining circumflex U+0302 rises by 8, on capitals by 5. Ầ Ẩ Ể move as a whole, by 5 or 6. \textbf{Ŝ in the other styles} is lowered 7. \textbf{Semibold:} the combining one rises by 4.
\item \textbf{Acute, italic:} í is lowered 9, á é ó ú ý rise by 4 or 5, to the height of the other letters. \textbf{Semibold italic:} the combining acute U+0301 (and U+0341) is lowered 6, to é í ó ć; á ú ý ś \dots{} move by at most 3.
\item \textbf{Tilde:} Ẽ rises by 9 in every style. In italic Ã is lowered 4 and ã rises by 5. The combining tilde U+0303 rises by 4 in regular and italic.
\item \textbf{Others:} ȁ rises by 7 and ǧ ǰ are lowered 6 or 7 in every style; À Á in italic are lowered 4; the combining double acute U+030B rises by 8 in semibold; the combining hook U+0309 is lowered 4 in every style; ḫ Ḫ in semibold have their breve 6 lower.
\end{enumerate}
\textbf{Unchanged:} Ẫ Ễ Ỗ Ẵ (and semibold italic Ẳ), whose lower accent makes room for the upper; differences of 3 or less. The anchors above italic b p q u, and their accents, shift 1 left by rounding, since the circumflex is their gauge. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added.

The number under each sample is the foot of the accent per 1000 (for ḫ its top), with the letters where they differ. After the bar: the combining mark, and its height. Brill in the numbers only.
"""

# (title, letters shown, letters measured, bases with the combining mark, mark, below)
TABLES = (
    ("1. Circumflex on lowercase letters", "âêîôûĉŝŵ", "âêîôûĉĝĵŝŵŷẑậệộ", "aeo", "\u0302"),
    ("2. Circumflex on capitals", "ÂÊÔĈŜŴ", "ÂÊÎÔÛĈĜĴŜŴŶẐẬỆỘ", "AO", "\u0302"),
    ("3. Acute on lowercase letters", "áéíóúýśź", "áéíóúýćńŕśźǵẃḿṕǽǿḉ", "aeo", "\u0301"),
    ("4. Tilde on capitals", "ÃẼĨÑÕŨ", "ÃẼĨÑÕŨṼỸ", "AE", "\u0303"),
    ("5. Tilde on lowercase letters", "ãẽĩñõũ", "ãẽĩñõũṽỹ", "aeo", "\u0303"),
    ("6. Double grave", "ȁȅȉȍȑȕ", "ȁȅȉȍȑȕ", "ae", "\u030f"),
    ("7. Caron", "ǎčěǧǰšž", "ǎěǐǒǔčňřšžǧǰǯ", "ae", "\u030c"),
    ("8. Double acute", "őű", "őű", "ou", "\u030b"),
    ("9. Hook above", "ảẻỉỏủỷ", "ảẻỉỏủỷ", "aeo", "\u0309"),
    ("10. Breve below", "ḫḪ", "ḫḪ", "hH", "\u032e"),
)


def _mark_height(ttfont, style, mark, capital):
    """Where the combining mark's foot (below: its top) stands on a letter whose anchor is on the reference line; on capitals its .cap form."""
    name = ttfont.getBestCmap()[ord(mark)]
    if capital and _other_form(name) in ttfont.getGlyphOrder():
        name = _other_form(name)
    glyphset = ttfont.getGlyphSet()
    for sub in find_mark_to_base_subtables(ttfont, REGISTRY[f"{style}_patch"]["lookup_index"]):
        if name in sub.MarkCoverage.glyphs:
            y = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(name)].MarkAnchor.YCoordinate
            _, low, _, high = _ink_bounds(glyphset, name)
            return round(high - y - 110) if unicodedata.combining(mark) == 220 else round(low - y + (850 if capital else 645))
    raise ValueError(f"{style}: {name} has no anchor")


def write_level_sheet():
    p = PROPOSAL
    fonts = {style: {"Now": Heights(patched(style), SLOPE[style]), r"\textbf{Proposed}": Heights(path(p, style), SLOPE[style]),
                     **{name: Heights(f"fonts/{_comparison_paths(name)[i]}", SLOPE[style]) for name, _ in FONTS}} for i, style in enumerate(STYLES)}

    ours = {id(fonts[style][label]): (TTFont(file(style)), style) for style in STYLES
            for label, file in (("Now", patched), (r"\textbf{Proposed}", lambda s: path(p, s)))}

    def numbers(letters, mark, capital):
        below, above = unicodedata.combining(mark) == 220, 610 if capital else 440

        def number(m):
            found = {}
            for c in letters:
                boxes = m.contours(c) or []
                values = [b[3] for b in boxes if b[3] < -10] if below else [b[1] for b in boxes if b[1] > above]
                if values:
                    found.setdefault(round(max(values) if below else min(values)), []).append(c)
            text = ", ".join(f"{y} {''.join(cs) if len(found) > 1 else ''}".strip() for y, cs in sorted(found.items())) or "--"
            if id(m) in ours:
                text += rf" \textbar\ {_mark_height(*ours[id(m)], mark, capital)}"
            return text.replace("-", "$-$") if text != "--" else text
        return number

    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script), INTRO]
    for title, shown, measured, bases, mark in TABLES:
        composed = r"\,\textbar\," + r"\,".join(rf'{b}\cgj \char"{ord(mark):04X}\relax' for b in bases)
        body += [rf"\newpage\section*{{{title}}}" "\n\n", _table(fonts, shown, numbers(measured, mark, shown.isupper()), composed)]
    body.append("\\end{document}\n")
    (TEX_DIR / f"{p.tex}.tex").write_text(unicodedata.normalize("NFC", "".join(body)), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
