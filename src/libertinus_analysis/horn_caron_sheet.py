# horn_caron_sheet.py
"""
Approved 2026-12-30 and in the patch (stages 2b, 7, 9- and 9e; font_patching_horns.py); a record. Run again, or its PDF built again,
it would compare the patch with itself.

Test sheet (2026-12-30): the apostrophe carons ď ľ ť Ľ and the horned letters, which data/precomposed_fine.py leaves
as the designer drew them. Two sets of test fonts, made from the patched fonts (the patch itself is not changed):

    hornfix     1. WIDTHS, 2. kerning after ď ľ ť, 3. the accents of FIX
    hornmore    the same, and 4. every accent of a horned letter where the plain letter has it (as in the comparison
                fonts), and the hook above of the capitals at HOOK_FOOT

The target of an accent is its place on the plain letter, plus what the letter's own drawing is shifted by (the italic
horned letters are wider than the plain ones). It stops at MIN_GAP from the horn.
Brill is measured in memory, never drawn.
"""

from concurrent.futures import ProcessPoolExecutor

from fontTools.ttLib import TTFont

from .cap_anchors_sheet import COMPARISON, _comparison_paths, _head
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_naming import save_renamed
from .font_patching_horns import ACCENTED, CARONS, MIN_MOVE, Shapes, _foot, _middle, _move_accent, _plain, _step, _top, caron_kerning
from .font_patching_kerning import MIN_GAP
from .font_patching_redraw import _recording, _replace_outline
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, STYLES

TEX = "horn_caron_test_sheet"
O_LOWER, U_LOWER, U_UPPER = "ơớờởỡợ", "ưứừửữự", "ƯỨỪỬỮỰ"
# {style: {letters: (new width, why)}}
WIDTHS = {
    "regular": {"ť": (335, "t + 19, as semibold; was t + 58")},
    "semibold": {O_LOWER: (519, "o's width; the o is the same drawing"), U_LOWER: (550, "u's width; the u is the same drawing"),
                 U_UPPER: (726, "Ư before N as far as U before N, as in regular")},
    "semibold_italic": {"Ľ": (575, "L's width; the L is the same drawing"), "ơ": (532, "as its accented forms"),
                        "ư": (566, "as its accented forms"), "Ư": (728, "as its accented forms")},
}
FIX = {"italic": "ỨỮ", "semibold_italic": "Ừ"}
HOOKS = "ẢẺỈỎỦỶỞỬ"
HOOK_FOOT = 690   # now 666; 690 is the designer's own Ỏ, before 2026-12-27


# ------------------------------------------------------------
# The test fonts
# ------------------------------------------------------------
def path(style, kind):
    return f"fonts/LibertinusSerif-{FILES[style]}-{kind}.otf"


def _set_width(font, char, width):
    name = font.getBestCmap()[ord(char)]
    _replace_outline(font, name, _recording(font.getGlyphSet(), name), width)


def _build(style):
    """Write both test fonts; (style, kerns, moves of 3, moves of 4)."""
    slope = SLOPE[style]
    now = Shapes(patched(style))
    font = TTFont(patched(style))
    for letters, (width, _) in WIDTHS.get(style, {}).items():
        for char in letters:
            _set_width(font, char, width)
    kerns = caron_kerning(font)
    fix = {c: _step(now, c, slope) for c in FIX.get(style, "")}
    for char, dx in fix.items():
        _move_accent(font, char, dx)
    save_renamed(font, path(style, "hornfix"))

    font, more = TTFont(path(style, "hornfix")), {}
    for char in HOOKS:
        rise = HOOK_FOOT - round(_foot(now.accent(char)[0]))
        _move_accent(font, char, round(rise * slope), rise)
    raised = Shapes(font)   # the raised hook clears the horn differently
    for char in ACCENTED:
        if char not in fix and (dx := _step(raised, char, slope)):
            more[char] = dx
            _move_accent(font, char, dx)
    save_renamed(font, path(style, "hornmore"))
    return style, kerns, fix, more


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
NOW, FIXED, MORE = r"\Patch", r"\Fix", r"\More"
OUR_FONTS = ((r"\textbf{Proposed}", FIXED), ("Now", NOW))


def _sample(family, style, text, size):
    return rf"{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size + 4}}}\selectfont {text}}}"


def _signed(value):
    value = round(value)
    return "0" if not value else f"{value:+d}".replace("-", "$-$")


def _words(size, *texts, rows=OUR_FONTS):
    """The texts in every style, one row per font."""
    out = [r"\begin{tabular}{@{}ll@{\hspace{10pt}}l@{}}\toprule"]
    text = r"\quad ".join(texts)
    for style in STYLES:
        for i, (label, family) in enumerate(rows):
            out.append(rf"{'' if i else STYLE_LABEL[style]} & {label} & {_sample(family, style, text, size)}\\")
        out.append(r"\midrule" if style != STYLES[-1] else r"\bottomrule")
    return "\n".join([*out, r"\end{tabular}\par"])


def _width_table(fonts):
    context = {"ť": "ťatiť", "Ľ": "ĽaLa", O_LOWER: "ơnon", U_LOWER: "ưhuh", U_UPPER: "ƯNUN", "ơ": "ơnờn", "ư": "ưnừn", "Ư": "ƯNỪN"}
    out = [r"\begin{tabular}{@{}llrrlll@{}}\toprule & letters & now & new & why & now & \textbf{proposed}\\\midrule"]
    for style, groups in WIDTHS.items():
        for i, (letters, (width, why)) in enumerate(groups.items()):
            old = round(fonts[style]["now"].width(letters[0]))
            out.append(rf"{'' if i else STYLE_LABEL[style]} & {_sample(NOW, style, letters, 14)} & {old} & \textbf{{{width}}} & {why} & "
                       rf"{_sample(NOW, style, context[letters], 28)} & {_sample(FIXED, style, context[letters], 28)}\\[3pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"])


def _gap_table(fonts, others):
    pairs = [a + b for a in CARONS for b in "kbhl"]
    out = [r"\begin{tabular}{@{}ll" + "r" * len(pairs) + r"@{}}\toprule & & " + " & ".join(pairs) + r"\\\midrule"]
    for style in STYLES:
        for i, (label, kind) in enumerate(((r"\textbf{proposed}", "hornfix"), ("now", "now"))):
            out.append(rf"{'' if i else STYLE_LABEL[style]} & {label} & " + " & ".join(str(round(fonts[style][kind].gap(p))) for p in pairs) + r"\\")
        for name in ("Gentium", "STIX", "Brill"):
            m = next(v for k, v in others[style].items() if k.startswith(name))
            out.append(rf" & {name} & " + " & ".join(rf"\color{{gray}}{round(m.gap(p))}" for p in pairs) + r"\\")
        out.append(r"\midrule" if style != STYLES[-1] else r"\bottomrule")
    return "\n".join([*out, r"\end{tabular}\par"])


def _other_accents(others, char, measure):
    return [round(measure(m, char)) for m in others.values() if all(ord(c) in m.cmap for c in (char, *_plain(char)))]


def _fix_table(fonts, others):
    names = [(name, family) for name, family in COMPARISON]
    out = [r"\begin{tabular}{@{}lrrrrl" + "l" * (2 + len(names)) + r"@{}}\toprule & \multicolumn{2}{c}{lean} & \multicolumn{2}{c}{gap} & other fonts, lean & now & \textbf{proposed} & "
           + " & ".join(n for n, _ in names) + r"\\ & now & new & now & new & (range) \\\midrule"]
    for style, chars in FIX.items():
        for char in chars:
            now, new = fonts[style]["now"], fonts[style]["hornfix"]
            text = _plain(char)[0] + char
            theirs = _other_accents(others[style], char, lambda m, c: _lean_other(m, c, style))
            cells = [_sample(family, style, text, 26) if ord(char) in others[style][name].cmap else "--" for name, family in names]
            out.append(rf"{char} {STYLE_LABEL[style].lower()} & {_signed(now.lean(char, SLOPE[style]))} & \textbf{{{_signed(new.lean(char, SLOPE[style]))}}} & "
                       rf"{round(now.clearance(char))} & {round(new.clearance(char))} & {_signed(min(theirs))} to {_signed(max(theirs))} & "
                       rf"{_sample(NOW, style, text, 26)} & {_sample(FIXED, style, text, 26)} & " + " & ".join(cells) + r"\\[4pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"])


def _lean_other(m, char, style):
    """The comparison fonts: from the plain letter's accent only, their horned letters being the plain ones."""
    return _middle(m.accent(char)[0]) - _middle(m.accent(_plain(char)[0])[0])


def _more_table(fonts, moves):
    out = [r"\begin{tabular}{@{}ll" + "c" * len(ACCENTED) + r"@{}}\toprule"]
    for style in STYLES:
        now, new = fonts[style]["now"], fonts[style]["hornmore"]
        for i, (label, family) in enumerate(((r"\textbf{proposed}", MORE), ("now", NOW))):
            out.append(rf"{'' if i else STYLE_LABEL[style]} & {label} & " + " & ".join(_sample(family, style, c, 25) for c in ACCENTED) + r"\\")
        slope = SLOPE[style]
        out.append(r" & {\footnotesize lean now} & " + " & ".join(rf"{{\footnotesize {_signed(now.lean(c, slope))}}}" for c in ACCENTED) + r"\\")
        out.append(r" & {\footnotesize lean new} & " + " & ".join(rf"{{\footnotesize {_signed(new.lean(c, slope))}}}" for c in ACCENTED) + r"\\")
        out.append(r" & {\footnotesize gap new} & " + " & ".join(rf"{{\footnotesize {round(new.clearance(c))}}}" for c in ACCENTED) + r"\\")
        out.append(r"\midrule" if style != STYLES[-1] else r"\bottomrule")
    return "\n".join([*out, r"\end{tabular}\par"])


def _hook_table(fonts, others):
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l@{\hspace{5pt}}r" * 4 + r"@{}}\toprule & " + " & ".join(rf"\multicolumn{{2}}{{l}}{{{STYLE_LABEL[s]}}}" for s in STYLES) + r"\\\midrule"]
    rows = [(r"\textbf{Proposed}", MORE, "hornmore"), ("Now", NOW, "now"), *((n, f, n) for n, f in (("Brill", None), *COMPARISON))]
    for label, family, key in rows:
        cells = []
        for style in STYLES:
            m = fonts[style].get(key) or others[style][key]
            text = "ỎỞỬẢ"
            if any(ord(c) not in m.cmap for c in text):
                cells.append(" & --")
                continue
            try:
                foot = round(_foot(m.accent("Ở")[0]) - _top(m.points("H")))
            except ValueError:
                cells.append((_sample(family, style, text, 25) if family else "") + r" & \footnotesize joined")
                continue
            cells.append((_sample(family, style, text, 25) if family else "") + rf" & \footnotesize {round(m.clearance('Ở'))} / {foot}")
        out.append(f"{label} & " + " & ".join(cells) + r"\\[3pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"])


INTRO = r"""\section*{Apostrophe carons and horned letters: widths, kerning, accents (proposal, 2026-12-30)}
\textbf{Recommended,} sections 1 to 3:\begin{enumerate}\itemsep0pt
\item \textbf{Widths:} semibold ơ ư Ư and their accented forms; semibold italic Ľ ơ ư Ư; regular ť.
\item \textbf{Kerning:} ď ľ ť from b h k l and from closing punctuation, so that the nearest distance is at least @GAP@.
\item \textbf{Three accents} to where the plain letter has them: italic Ứ Ữ, semibold italic Ừ.
\end{enumerate}
\textbf{Also recommended, but to be decided apart,} section 4, since it reopens the horned letters: the other accents by the same rule, and the hook above of the capitals raised 24.

\textbf{Not in the patch.} All numbers are per 1000. Gap: the nearest distance between two outlines.\par\medskip
"""


def _punctuation(kerns):
    out = []
    for style in STYLES:
        found = " ".join(f"{p}\\,{v}" for p, v in kerns[style].items())
        out.append(rf"\textbf{{{STYLE_LABEL[style]}:}} " + (found.replace("}", r"\}") if found else "none") + r"\par")
    return "\n".join(out)


def _measure_style(style):
    index = STYLES.index(style)
    fonts = {"now": Shapes(patched(style)), "hornfix": Shapes(path(style, "hornfix")), "hornmore": Shapes(path(style, "hornmore"))}
    others = {name: Shapes(f"fonts/{_comparison_paths(name)[index]}") for name, _ in (("Brill", None), *COMPARISON)}
    return fonts, others


def run():
    with ProcessPoolExecutor(4) as pool:
        built = list(pool.map(_build, STYLES))
    kerns = {s: k for s, k, _, _ in built}
    for style, k, fix, more in built:
        print(style, "kerns", k, "| 3:", fix, "| 4:", more)
    measured = {style: _measure_style(style) for style in STYLES}
    fonts, others = {s: m[0] for s, m in measured.items()}, {s: m[1] for s, m in measured.items()}
    body = [
        _head((FIXED, "hornfix"), (MORE, "hornmore")).replace("run_cap_anchors_sheet", "run_horn_caron_sheet"),
        INTRO.replace("@GAP@", str(MIN_GAP)),
        _words(21, "veľký loďka teďka ťahať ťuk Ľubľana „ľud“ (loď)"), r"\medskip", _words(21, "người nước mười thơ hương NƯỚC NGƯỜI TRƯỚC"),
        r"\newpage\section*{1. Widths}" "\n",
        "The outlines do not change, only the space at the right. In semibold ơ ư have regular's widths, though o and u are wider there.\n\n",
        _width_table(fonts),
        r"\newpage\section*{2. Kerning after ď ľ ť}" "\n", _words(25, "veľký guľka loďka ľbľľ ďhďl ťkťb", "ľ) ď] ť? ľ! ď“"),
        r"\subsection*{Gaps}" "\n", _gap_table(fonts, others),
        r"\medskip\textbf{All the kerns:}\par{\small" "\n", _punctuation(kerns), "}\n",
        r"\newpage\section*{3. Three accents}" "\n",
        "Lean: how far the accent is from its place on the plain letter (Ứ from Ú), the shift of the letter's own drawing taken off; minus is left. "
        "Gap: to the horn or the letter. Brill is in the range only.\n\n", _fix_table(fonts, others),
        r"\newpage\section*{4. The horned letters reopened (decided apart)}" "\n",
        r"\textbf{Accents.} The comparison fonts have the accent on a horned letter where the plain letter has it; mostly ỡ gives way to the horn. "
        rf"Here the same: every accent goes to lean 0, but no nearer than {MIN_GAP} to the horn or the letter. An accent already nearer is not moved towards the horn, "
        rf"and moves under {MIN_MOVE} are left out.\par\medskip" "\n", _more_table(fonts, built),
        r"\newpage\subsection*{The hook above of the capitals}" "\n",
        r"\textbf{Recommended: foot at 690, 24 higher,} on Ả Ẻ Ỉ Ỏ Ủ Ỷ Ở Ử alike. It is where the designer had Ỏ (semibold italic: 8 higher) until 2026-12-27, when Ỏ was lowered to be level with Ở. "
        "Every comparison font has these hooks level too, but higher. If it is approved, the combining capital hook has to rise with them; it has not in these test fonts. "
        r"The numbers: gap on Ở / foot of the hook above the height of H.\par\medskip" "\n", _hook_table(fonts, others),
        "\\end{document}\n",
    ]
    (TEX_DIR / f"{TEX}.tex").write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX}.tex")
