# curated_check_sheet.py
"""
Part 1 approved 2026-12-31, except 13 (ʐ), and in the patch; a record. Run again, it would compare the patch with itself.

Test sheet: the curated anchors that disagree between styles or with a later rule, and a review of all the others.

After the letter rules (stage 7b2, 2026-12-31) 136 base anchors are curated. Part 1 proposes a change for the letters where
the styles disagree, the stated reason is out of date, or the mark stands outside the comparison fonts' range; some of these
anchors are not curated but set by an earlier stage. Part 2 lists every other curated anchor with a verdict.

Measure: the middle of a macron (above or below) from the middle of the letter's ink, across the slant, per 1000; minus is left.

fonts/*-curatedcheck.otf, test fonts: copies of the patched fonts with the anchors of part 1 changed (the letters' own anchors
only; the letters that inherit from them follow when the patch does it). Brill is measured in memory, never drawn.
"""

from concurrent.futures import ProcessPoolExecutor
from functools import cache

from fontTools.ttLib import TTFont

from .cap_anchors_sheet import COMPARISON, Letters, _comparison_paths, _head
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_anchors import load_human_anchors
from .font_patching_inherit import find_mark_to_base_subtables, fit_base, get_anchor_from_baserec, get_base_record_for_glyph, set_anchor_in_baserec
from .font_patching_letterrules import _bounds, _upright_box, glyph_segments
from .font_patching_roundedletters import CAP_O, _frame, _path, peak, stem_middle
from .fontmetrics_helpers import SHIFT_K, get_anchor_candidate
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, STYLES

NAME = "curatedcheck"
TEX_PATH = TEX_DIR / "curated_check_test_sheet.tex"
MACRON, MACRON_BELOW, CGJ = "\u0304", "\u0331", "\u034f"
SIDE = {0: "above", 2: "below"}
R, I, B, BI = STYLES
ROMAN, ITALICS, ALL = (R, B), (I, BI), tuple(STYLES)
SIZE = 34


def path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-{NAME}.otf"


# ------------------------------------------------------------
# The proposals: X rules, on the patched font
# ------------------------------------------------------------
class Rules:
    def __init__(self, font, style):
        self.font, self.style, self.slope = font, style, SLOPE[style]
        self.sub = find_mark_to_base_subtables(font, FONTS[style + "_patch"]["lookup_index"])[0]
        self.cmap, self.glyphs = font.getBestCmap(), font.getGlyphSet()

    def anchor(self, char, cls):
        record, _ = get_base_record_for_glyph(self.sub, self.cmap[ord(char)])
        return record and get_anchor_from_baserec(record, cls)

    def _carried(self, x, cls, y):
        """An x sheared to the baseline, as an anchor X at height y."""
        return round(x + y * self.slope - SHIFT_K.get(self.style, {}).get(str(cls), 0))

    def _deslanted(self, glyph):
        """(left, right) of the ink across the slant, sheared about half the x-height as in stage 7c."""
        box = _path(self.glyphs, glyph, _frame(self.font, self.style)[2]).bounds
        return box[0], box[2]

    def _from_7c(self, x, cls, y):
        return self._carried(x - self.slope * _frame(self.font, self.style)[1], cls, y)

    def ink(self, char, cls, y):
        glyph = self.cmap[ord(char)]
        _, low, _, high = _bounds(self.glyphs, glyph)
        return self._carried(sum(_upright_box(glyph_segments(self.glyphs, glyph), self.slope, low, high - 1)) / 2, cls, y)

    def candidate(self, char, cls, y):
        glyph = self.cmap[ord(char)]
        entry = {"bbox": list(_bounds(self.glyphs, glyph)), "width": self.font["hmtx"][glyph][0]}
        return round(get_anchor_candidate(self.style, {"codepoint": {ord(char): entry}}, ord(char), str(cls))[0])

    def stems(self, char, cls, y):
        return self._from_7c(stem_middle(self.font, self.style, self.cmap[ord(char)]), cls, y)

    def c_mirrored(self, char, cls, y):
        """C's peak rule for a letter open to the left: O set against its right edge."""
        glyph = self.cmap[ord(char)]
        left, right = self._deslanted(self.cmap[CAP_O])
        middle = self._deslanted(glyph)[1] - (right - left) / 2
        return self._from_7c((middle + peak(self.font, self.style, glyph, cls)) / 2, cls, y)

    def halfway_o(self, char, cls, y):
        """The halfway rule with O for o: O set against the letter's right edge."""
        left, right = self._deslanted(self.cmap[CAP_O])
        a, b = self._deslanted(self.cmap[ord(char)])
        return self._from_7c((b - (right - left) / 2 + (a + b) / 2) / 2, cls, y)

    def inherited(self, base):
        def rule(char, cls, y):
            xy = self.anchor(base, cls)
            shift, _, _ = fit_base(self.font, self.style, self.cmap[ord(char)], self.cmap[ord(base)], cls, xy)
            return round(xy[0] + shift + (y - xy[1]) * self.slope)
        return rule

    def moved(self, by):
        return lambda char, cls, y: self.anchor(char, cls)[0] + by


# (letter, class, styles, rule name or (name, argument), new Y or None, heading, why)
PROPOSALS = [
    ("Ʋ", 0, ALL, "ink", None, "on the middle of the letter",
     "It stands further right than in any comparison font. Regular and semibold have the same coordinates on different outlines."),
    ("Ʋ", 2, ALL, "ink", None, "on the middle of the letter", "As above."),
    ("ɠ", 2, (B, BI), ("inherited", "ɡ"), None, "where ɡ has it, as in regular and italic",
     "Semibold's is centred on the letter with its hook, beside the tail; no comparison font does that."),
    ("Ƶ", 2, (R, I, BI), ("inherited", "Z"), None, "where Z has it, as in semibold", "The hand values are older than Z's."),
    ("Ƶ", 0, ITALICS, ("inherited", "Z"), None, "where Z has it, as in the upright styles", "As below."),
    ("Ɔ", 0, ALL, "c_mirrored", None, "C's peak rule, mirrored",
     "Four different places now. The rule is within 3 of regular's curated values. The comparison fonts do not agree: two stand about this far left, two near the middle."),
    ("Ɔ", 2, ALL, "c_mirrored", None, "C's peak rule, mirrored", "As above. Semibold is on the middle now and semibold italic right of it."),
    ("Ə", 0, ALL, "halfway_o", None, "ə's halfway rule, with O", "It stands left of the comparison fonts' range in the upright styles."),
    ("ɚ", 2, ALL, ("inherited", "ə"), None, "where ə has it",
     "It was set as ə's when ə's mark was under the lowest point of the bowl; ə has the rounded letter rule since 2026-12-17."),
    ("ɜ", 2, ALL, "candidate", None, "the metric candidate, as ɛ",
     "The same old reason as ɚ. ɛ, which it mirrors, has the metric candidate, and most comparison fonts stand near the middle."),
    ("ʌ", 2, ROMAN, "stems", None, "halfway between the arms, as v above",
     "ʌ is v turned, and v has this rule since 2026-12-30. The italics stay: the comparison fonts are further left there."),
    ("ʍ", 2, (R, I, BI), "ink", None, "on the middle of the letter, as in semibold",
     "It was centred on the middle foot, which puts it right of every comparison font."),
    ("ʐ", 0, (BI,), ("moved", -29), None, "as far left as in italic", "Semibold italic is alone near the middle; the comparison fonts stand 66 to 124 left."),
    ("ʀ", 0, (B,), ("moved", -13), None, "as far left as in regular", "Semibold is alone on the middle."),
    ("ʙ", 0, (R, I), "candidate", None, "the metric candidate, as in the semibold styles", "Scaled from B; italic is right of the comparison fonts' range."),
    ("D", 0, (BI,), ("moved", 15), None, "as far left as in semibold", "Open in TODO.md. The other three styles are 23 to 30 left."),
    ("D", 2, (BI,), ("moved", 25), None, "as far left as in italic", "Open in TODO.md."),
    ("E", 2, ITALICS, "candidate", None, "the metric candidate, as in semibold",
     "Italic's was averaged from accents that have since been snapped to the anchors; semibold italic's is right of the comparison fonts' range."),
    ("ɰ", 2, (R, I, B), ("moved", 0), -110, "at the baseline reference, 11 to 15 higher",
     "Its height was copied from ɯ, which has been at the reference since 2026-12-27. Sideways it does not move."),
]

# Part 2: (letter, class): (verdict, note)
LOOK, KEEP, RULE = "look", "keep", "rule?"
REVIEW = {
    ("ȴ", 2): (LOOK, "Under the stem, by decision (2026-12-27); the comparison fonts are near or right of the middle."),
    ("ɭ", 2): (LOOK, "As ȴ."),
    ("y", 2): (LOOK, "Italic is about 20 right of three fonts and of semibold italic."),
    ("β", 2): (LOOK, "The italics are right of the comparison fonts' range."),
    ("t", 0): (LOOK, "Over the point of the stem in regular only; the other styles are on the middle."),
    ("ƈ", 0): (LOOK, "The upright styles are right of the comparison fonts' range. Decided 2026-12-28."),
    ("ɽ", 0): (LOOK, "The italics are a little right of the range; the upright styles are left of the middle."),
    ("ʗ", 0): (LOOK, "Regular is on c's place, the other styles on the metric candidate."),
    ("ɶ", 0): (LOOK, "Semibold has had the metric candidate since the trim of 2026-12-31; regular is 21 right."),
    ("ɶ", 2): (LOOK, "As above."),
    ("Æ", 0): (KEEP, "Between the macron of Ǣ and the acute of Ǽ."),
    ("Æ", 2): (RULE, "The stem shared by A and E, within 2. A rule needs a way to pick the stem."),
    ("Œ", 0): (RULE, "The stem shared by O and E, within 3."),
    ("Œ", 2): (RULE, "The same stem, within 4."),
    ("œ", 0): (KEEP, "The shared stroke is curved, and no stem is found."),
    ("œ", 2): (KEEP, "As above."),
    ("æ", 0): (RULE, "The middle of the top quarter, within 1."),
    ("S", 0): (RULE, "The middle of the top quarter, exactly; the other styles are not on it."),
    ("z", 0): (KEEP, "The middle of the top stroke, within 4."),
    ("V", 2): (RULE, "The lowest point, within 1."),
    ("W", 2): (RULE, "The lowest points, within 1."),
    ("W", 0): (RULE, "The highest points, exactly."),
    ("A", 2): (RULE, "The middle of the lowest points, within 2."),
    ("A", 0): (KEEP, "Regular's apex is cut at an angle."),
    ("a", 2): (KEEP, "20 left in both, as the comparison fonts."),
    ("g", 0): (KEEP, "14 left in both, as the comparison fonts."),
    ("t", 2): (KEEP, "12 right in both, as the comparison fonts."),
    ("R", 0): (KEEP, "32 left, as regular."),
    ("R", 2): (KEEP, "In the comparison fonts' range."),
    ("B", 0): (KEEP, "In the comparison fonts' range."),
    ("P", 0): (KEEP, "14 right, as the other styles."),
    ("D", 0): (KEEP, "Italic's was averaged from accents since moved, but it is in the range and agrees with the upright styles; the reason needs rewriting."),
    ("D", 2): (KEEP, "26 left, as regular."),
    ("H", 0): (KEEP, "Between the stems within 9; in the range."),
    ("U", 0): (KEEP, "8 left of the rule that semibold follows (between the stems)."),
    ("Ʊ", 0): (KEEP, "Right of the middle, as the italics; regular is on it."),
    ("Ʊ", 2): (KEEP, "Within 8 of the middle."),
    ("Ƣ", 2): (KEEP, "The same rule in every style (2026-11-18)."),
    ("ƣ", 2): (KEEP, "As Ƣ."),
    ("ƈ", 2): (KEEP, "The same rule as above ƈ; only italic needs it."),
    ("ƴ", 0): (KEEP, "Over the letter without its hook, as ɚ."),
    ("ɚ", 0): (KEEP, "As above; decided 2026-12-28."),
    ("ɝ", 0): (KEEP, "As above; decided 2026-12-28."),
    ("Ʒ", 2): (KEEP, "Only the height is by hand."),
    ("ȿ", 2): (KEEP, "In the range. Only regular has an anchor."),
    ("ɖ", 0): (KEEP, "Only the height is by hand; X is the rounded letter rule's."),
    ("ɮ", 2): (KEEP, "Under the ezh; in the range."),
    ("ɠ", 2): (KEEP, "In the range; see part 1 for the semibold styles."),
    ("ʀ", 0): (KEEP, "11 to 15 left; see part 1 for semibold."),
    ("ʌ", 2): (KEEP, "The italics; see part 1 for the upright styles."),
    ("ʐ", 0): (KEEP, "Italic; see part 1 for semibold italic."),
    ("ʔ", 0): (KEEP, "Only the height is by hand (the bowl's overshoot)."),
    ("ʕ", 0): (KEEP, "As ʔ."),
}


def _build(style):
    font = TTFont(patched(style))
    rules, new = Rules(font, style), []
    for char, cls, styles, rule, y, *_ in PROPOSALS:
        if style not in styles:
            continue
        old = rules.anchor(char, cls)
        name, *arg = rule if isinstance(rule, tuple) else (rule,)
        method = getattr(rules, name)
        height = old[1] if y is None else y
        new.append((char, cls, old, ((method(*arg) if arg else method)(char, cls, height), height)))
    for char, cls, _, (x, y) in new:    # set together, so that no rule reads a changed anchor
        set_anchor_in_baserec(get_base_record_for_glyph(rules.sub, rules.cmap[ord(char)])[0], cls, x, y)
    save_renamed(font, path(style))
    return style, new


def build_fonts():
    with ProcessPoolExecutor(4) as pool:
        for style, new in pool.map(_build, STYLES):
            print(style, "  ".join(f"{c} {SIDE[k]} {a}->{b}" for c, k, a, b in new))


# ------------------------------------------------------------
# Measuring
# ------------------------------------------------------------
@cache
def _read(file, slope=None):
    return Letters(file, slope)


def _ours(style, new=False):
    return _read(path(style) if new else patched(style), SLOPE[style])


def _off(m, char, cls):
    """The macron's middle from the middle of the ink, per 1000; None if the font cannot place it."""
    mark = MACRON if cls == 0 else MACRON_BELOW
    if ord(char) not in m.cmap or ord(mark) not in m.cmap:
        return None
    found = m.composed(char, mark, CGJ if ord(CGJ) in m.cmap else "")
    return None if found is None else round(found[0] + (m.middle(char) - m.ink(char)) * m.scale)


def _range(style, char, cls):
    """The comparison fonts' places, sorted, without those over 100 off all the others (another construction, or no anchor)."""
    found = sorted(v for n in NAMES if (v := _off(_read(f"fonts/{_comparison_paths(n)[STYLES.index(style)]}"), char, cls)) is not None)
    if len(found) > 2:
        found = [v for i, v in enumerate(found) if min(abs(v - w) for j, w in enumerate(found) if j != i) <= 100]
    return found


NAMES = ("Brill", *(name for name, _ in COMPARISON))


def _signed(value):
    return "--" if value is None else "0" if not value else f"{value:+d}".replace("-", "$-$")


def _fonts(values):
    if not values:
        return "none"
    return _signed(values[0]) + (f" to {_signed(values[-1])}" if len(values) > 1 else "")


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _set(family, style, text, size=SIZE):
    return rf"{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}"


def _lined(m, family, style, char, cls, size=SIZE):
    """The letter with the macron, and a red line through the middle of its ink, along the slant."""
    mark = "\\cgj " + (MACRON if cls == 0 else MACRON_BELOW)
    if ord(CGJ) not in m.cmap:
        mark = mark[-1]
    if _off(m, char, cls) is None:
        return "--"
    k, x, boxes = size * m.scale / 1000, m.ink(char), m._boxes(char)
    top, foot = max(b[3] for b in boxes), min(b[1] for b in boxes)
    y0, y1 = (top + 20 / m.scale, top + 260 / m.scale) if cls == 0 else (foot - 20 / m.scale, foot - 240 / m.scale)
    line = rf"\draw[red,line width=.3pt] ({(x + y0 * m.slope) * k:.2f}pt,{y0 * k:.2f}pt) -- ({(x + y1 * m.slope) * k:.2f}pt,{y1 * k:.2f}pt);"
    return (rf"\mbox{{\rlap{{{_set(family, style, char + mark, size)}}}\begin{{tikzpicture}}[overlay]{line}\end{{tikzpicture}}"
            rf"\phantom{{{_set(family, style, char, size)}}}}}")


STRUT = r"\rule[-%.0fpt]{0pt}{%.0fpt}" % (SIZE * .45, SIZE * 1.45)


def _block(number, proposal):
    char, cls, styles, _, y, heading, why = proposal
    out = [r"\begin{minipage}[t]{.485\textwidth}" + rf"\subsection*{{{number}. {char} {SIDE[cls]}: {heading}}}{why}\par\smallskip",
           r"\begin{tabular}{@{}l" + r"@{\hspace{16pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    now, new, numbers, theirs = [], [], [], []
    for style in STYLES:
        a, b = _ours(style), _ours(style, True)
        now.append(_lined(a, r"\Patch", style, char, cls))
        new.append(_lined(b, r"\Check", style, char, cls) if style in styles else r"\textcolor{gray}{unchanged}")
        x, z = _off(a, char, cls), _off(b, char, cls)
        numbers.append(rf"{_signed(x)} $\to$ \textbf{{{_signed(z)}}}" if style in styles else _signed(x))
        theirs.append(_fonts(_range(style, char, cls)))
    out += [rf"{STRUT}now & " + " & ".join(now) + r"\\", rf"{STRUT}\textbf{{proposed}} & " + " & ".join(new) + r"\\",
            "from the middle & " + " & ".join(numbers) + r"\\", r"comparison fonts & " + " & ".join(rf"{{\footnotesize {t}}}" for t in theirs) + r"\\"]
    for name, family in COMPARISON:
        cells = [_lined(_read(f"fonts/{_comparison_paths(name)[i]}"), family, s, char, cls, 24) for i, s in enumerate(STYLES)]
        if any(c != "--" for c in cells):
            out.append(rf"\rule[-12pt]{{0pt}}{{36pt}}{name} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}\end{minipage}"])


def _pairs(blocks):
    """Two blocks beside each other."""
    rows = [r"\hfill".join(blocks[i:i + 2]) for i in range(0, len(blocks), 2)]
    return "\n\\par\\bigskip\n".join(rows)


def _remaining():
    """{(letter, class): styles where it is curated and part 1 leaves it}."""
    left = {}
    changed = {(c, k, s) for c, k, styles, *_ in PROPOSALS for s in styles}
    for style in STYLES:
        for cp, classes in load_human_anchors(style)["bases"].items():
            for cls in classes:
                if (chr(cp), cls, style) not in changed or (chr(cp), cls) == ("ɰ", 2):
                    left.setdefault((chr(cp), cls), []).append(style)
    return left


def _review(verdict, left):
    rows = [r"\begin{longtable}{@{}l@{\hspace{8pt}}*{4}{l@{\hspace{8pt}}}p{5.9cm}@{}}\toprule & "
            + " & ".join(STYLE_LABEL[s] for s in STYLES) + r" & \\\midrule\endhead"]
    for (char, cls), (kind, note) in REVIEW.items():
        if kind != verdict or (char, cls) not in left:
            continue
        cells = []
        for style in STYLES:
            m = _ours(style)
            value = _signed(_off(m, char, cls))
            value = rf"\textbf{{{value}}}" if style in left[(char, cls)] else rf"\textcolor{{gray}}{{{value}}}"
            cells.append(rf"{_lined(m, chr(92) + 'Patch', style, char, cls, 20)}\ \ {value}\ {{\scriptsize({_fonts(_range(style, char, cls))})}}")
        rows.append(rf"\rule[-12pt]{{0pt}}{{36pt}}{char} {SIDE[cls]} & " + " & ".join(cells) + rf" & {note}\\")
    return "\n".join([*rows, r"\bottomrule\end{longtable}"])


def write_sheet():
    left = _remaining()
    if missing := set(left) - set(REVIEW):
        raise ValueError(f"curated anchors without a verdict: {sorted(missing)}")
    count = {v: sum(len(left[k]) for k, (kind, _) in REVIEW.items() if kind == v and k in left) for v in (LOOK, RULE, KEEP)}
    anchors = sum(len(p[2]) for p in PROPOSALS)
    print(f"{anchors} proposed changes; left curated: {count}")
    intro = rf"""\section*{{Check of the curated anchors (2026-12-31)}}
\textbf{{Part 1 approved 2026-12-31, except 13, which was withdrawn}} (the mark is already on the middle of ʐ's top bar, as in italic; the proposal measured from a box that takes in the hook). Part 2 is taken up again on \texttt{{curated\_part2\_test\_sheet.pdf}}. This sheet is the record; its text is the proposal as it stood.\par\medskip\textbf{{Recommended:}} the {len(PROPOSALS)} proposals of part 1 ({anchors} anchors). They make the styles agree, or replace a reason that is out of date.

\textbf{{Clearest:}} 1 to 5 (Ʋ, ɠ, Ƶ), where the mark now stands outside the comparison fonts' range, or the styles do not agree. \textbf{{Most open to doubt:}} 6 and 7 (Ɔ), where the comparison fonts do not agree with each other, and 10 (ɜ).

Part 2 has the curated anchors that part 1 leaves: {count[LOOK]} to look at, {count[RULE]} that a further rule could set, {count[KEEP]} to keep.

\textcolor{{red}}{{Red line:}} the middle of the letter's ink, along the slant. Numbers: the macron's middle from that line, per 1000; minus is left. The comparison fonts are Brill (measured only), Gentium Plus, Junicode, Noto Serif, Pagella and STIX Two, as far as they have the letter, given as the lowest to the highest; a place more than 100 from all the others is left out.

"""
    body = [_head((r"\Check", NAME)).replace("run_cap_anchors_sheet", "run_curated_check_sheet").replace(r"\begin{document}", "\\usepackage{longtable}\n\\begin{document}", 1), intro,
            "\\section*{Part 1. Proposed changes}\n", _pairs([_block(n, p) for n, p in enumerate(PROPOSALS, 1)]),
            "\n\\newpage\\section*{Part 2. The other curated anchors}\nBold: curated in that style; gray: set by another stage. In brackets: the comparison fonts.\n"]
    for verdict, title in ((LOOK, "To look at"), (RULE, "A further rule could set these"), (KEEP, "Keep")):
        body.append(f"\\subsection*{{{title}}}\n" + _review(verdict, left) + "\n")
    TEX_PATH.write_text("".join([*body, "\\end{document}\n"]), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}")
