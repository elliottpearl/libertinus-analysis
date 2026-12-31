# nested_k_caron_sheet.py
"""
Approved 2026-12-30 (ordinary caron) and in the patch as cv01 (stage 9h, font_patching_nestedcaron.py); a record.

Test sheet: an alternate ǩ (U+01E9) with the caron nested beside the ascender, for Skolt Sami.
The default ǩ of the patch keeps the caron above the ascender.

The test fonts are the patched fonts with ǩ itself redrawn, so that the sheet needs no feature. They have only ǩ's kerning; the patch also moves
V W Y, and in italic most capitals, apart from the nested caron.

Height: the caron's foot is level with č's. Sideways: its distance from the k's stem is the style's MIN_GAP of the dot lookup
(the designer's closest dot among ḃ ḋ ḣ).
"""

from concurrent.futures import ProcessPoolExecutor

from fontTools.ttLib import TTFont

from .accent_proposal import FONTS, PATCH, _sample
from .cap_anchors_sheet import _head
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_hinting import fix_bowl_hints, hint_new_glyphs
from .font_naming import save_renamed
from .font_patching_accents import _contour_bounds
from .font_patching_nestedcaron import distance, nested, points
from .font_patching_dotoutlines import _contours, _replay, _write
from .precomposed_redraw_report import STYLE_LABEL, STYLES, Style

TEX = "nested_k_caron_test_sheet"
CARON_K = "ǩ"
NESTED, FLAT, RELEASED = r"\Nested", r"\NestedFlat", r"\Released"
KINDS = {"knested": "uni030C", "knestedflat": "caron.cap"}
WORDS = r"tuʹǩǩeed, tuʹǩǩääm, tuʹǩǩed, tuʹǩǩad"   # Skolt Sami, from LangSci book 173
PAIRS = r"ǩǩ ǩk ǩl ǩb ǩh ǩʹ ǩ’ ǩ” ǩ) ǩ? čǩš ǧǩ"
FOLLOWING = "ǩklbhfʹ’”)?"


def path(style, kind):
    return f"fonts/LibertinusSerif-{FILES[style]}-{kind}.otf"


def _build(job):
    key, kind = job
    style = Style(key)
    letter, caron = nested(style.ttfont, key, KINDS[kind])
    _write(style.ttfont, style.cmap[ord(CARON_K)], lambda pen: [_replay(c)(pen) for c in letter + caron])
    done, _ = hint_new_glyphs(style.ttfont, lambda f: fix_bowl_hints(f, key))
    save_renamed(done, path(key, kind))
    return path(key, kind)


def build():
    with ProcessPoolExecutor(max_workers=len(STYLES)) as pool:
        for written in pool.map(_build, [(key, kind) for key in STYLES for kind in KINDS]):
            print("wrote", written)


def measure(key, kind):
    """[left, foot, right, top of the caron], the advance, its distance to the k's arm, and {following character: distance caron to it}, kerned."""
    style = Style(key, TTFont(path(key, kind)))
    name = style.cmap[ord(CARON_K)]
    caron = max(_contours(style.glyphset, name), key=lambda c: _contour_bounds([c])[1])
    points, gaps = points([caron]), {}
    for char in FOLLOWING:
        first, *rest = style.shape(CARON_K + char)
        other = [(px + x, py + y) for glyph, x, y in rest for px, py in points(list(_contours(style.glyphset, glyph)))]
        gaps[char] = distance([(px + first[1], py + first[2]) for px, py in points], other)
    foot = _contour_bounds([caron])[1]
    arm = distance(points, [p for p in points(list(_contours(style.glyphset, style.cmap[ord("k")]))) if p[1] < foot - 50])
    return [round(v) for v in _contour_bounds([caron])], style.ttfont["hmtx"][name][0], arm, gaps


INTRO = r"""\section*{A nested ǩ (U+01E9) for Skolt Sami, as an alternate (proposal, 2026-12-30)}
\textbf{Recommended:} if there is to be an alternate, the first row: the ordinary caron beside the ascender, its foot level with that of č š, and as far from the stem as the designer's closest dot of ḃ ḋ ḣ. The default ǩ stays as in the patch, with the caron above the ascender, as in the comparison fonts.

\textbf{To decide:} whether to add it at all, and the ordinary or the flat caron. The released ǩ is not a nested form: its caron stands half above the ascender.

\textbf{Not in the patch.} The test fonts have ǩ itself redrawn. In the patch it would be an unencoded glyph reached by a character variant feature (\texttt{cv01}), so that the text stays U+01E9.
"""


def _rows(style, text, size, rows):
    lines = [f"{label} & {_sample(family, style, text, size)}" + r"\\[7pt]" for label, family in rows]
    return "\n".join([r"\begin{tabular}{@{}l@{\hspace{14pt}}l@{}}", *lines, r"\end{tabular}\par"]) + "\n"


def _grid(text, size, rows):
    """One row per form, one column per style."""
    lines = [f"{label} & " + " & ".join(_sample(family, s, text, size) for s in STYLES) + r"\\[9pt]" for label, family in rows]
    head = " & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\[5pt]"
    return "\n".join([r"\begin{tabular}{@{}l*{4}{@{\hspace{22pt}}l}@{}}", head, *lines, r"\end{tabular}\par"]) + "\n"


def _measures():
    chars = " & ".join(FOLLOWING)
    lines = []
    for key in STYLES:
        for label, kind in (("ordinary", "knested"), ("flat", "knestedflat")):
            (left, foot, right, top), advance, arm, gaps = measure(key, kind)
            lines.append(f"{STYLE_LABEL[key]}, {label} & {foot} to {top} & {right - advance:+d} & {arm:.0f} & "
                         + " & ".join(f"{gaps[c]:.0f}" for c in FOLLOWING) + r"\\")
            print(lines[-1])
    return "\n".join([rf"\begin{{tabular}}{{@{{}}lrrr*{{{len(FOLLOWING)}}}{{r}}@{{}}}}\toprule",
                      rf"caron & height & past the width & k's arm & {chars}\\\midrule", *lines, r"\bottomrule\end{tabular}\par"]) + "\n"


def write_nested_k_caron_sheet():
    forms = ((r"\textbf{Nested, ordinary caron}", NESTED), ("Nested, flat caron", FLAT), ("Patch (the default)", PATCH), ("Released", RELEASED))
    head = _head((NESTED, "knested"), (FLAT, "knestedflat")).replace("run_cap_anchors_sheet", "run_nested_k_caron_sheet")
    released = (r"\newfontfamily\Released{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, "
                r"ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]" + "\n")
    body = [head.replace(r"\begin{document}", released + r"\begin{document}"), INTRO, "\\par\\bigskip\n", _grid("ǩ\\,čǩš", 46, forms),
            "\\newpage\\section*{In words}\nSkolt Sami, from LangSci book 173.\\par\\medskip\n",
            *(rf"\textbf{{{STYLE_LABEL[s]}}}\par\smallskip" + "\n" + _rows(s, WORDS, 19, forms) for s in STYLES),
            "\\newpage\\section*{Before other letters and punctuation}\n",
            *(rf"\textbf{{{STYLE_LABEL[s]}}}\par\smallskip" + "\n" + _rows(s, PAIRS, 28, forms[:2]) for s in STYLES),
            "\\newpage\\section*{Measurements of the nested caron}\n",
            "Foot and top of the caron (the ascender's top is 698), how far it reaches past the letter's width, and its distance to the arm of its own k and to the next character, "
            "with ǩ's present kerning.\\par\\medskip\n", _measures(),
            "\\section*{Comparison fonts}\nThose that have ǩ; all put the caron above the ascender, and so does Brill, which is not shown.\\par\\medskip\n",
            _grid("ǩ\\,čǩš", 30, [(n, f) for n, f in FONTS if n in ("Gentium Plus", "Noto Serif", "Junicode")]), "\\end{document}\n"]
    (TEX_DIR / f"{TEX}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX}.tex")
