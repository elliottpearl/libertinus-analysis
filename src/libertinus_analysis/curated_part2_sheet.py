# curated_part2_sheet.py
"""
Parts A and B approved 2027-01-01 and in the patch; a record. Run again, it would compare the patch with itself.
Part C is a list for a check by eye, still to be done on the PDF.

Test sheet: before and after for part 2 of the check of the curated anchors (part 1: curated_check_sheet.py, a record).

Part A: proposals that move a mark visibly. Part B: letter rules that would set curated anchors where they already are,
within a few units; the digraphs are a family of their own. Part C: the curated anchors that would be left.

Measure: as in curated_check_sheet.py (the macron's middle from the middle of the letter's ink, across the slant, per 1000).

fonts/*-curatedpart2.otf, test fonts: copies of the patched fonts with the anchors of parts A and B changed (the letters' own
anchors only). Brill is measured in memory, never drawn.
"""

from concurrent.futures import ProcessPoolExecutor
from statistics import median

from fontTools.ttLib import TTFont

from .cap_anchors_sheet import COMPARISON, _comparison_paths, _head
from .config import TEX_DIR
from .curated_check_sheet import (
    ALL, ITALICS, KEEP, R, REVIEW, SIDE, Rules, _fonts, _lined, _off, _ours, _pairs, _range, _read, _signed,
)
from .flat_stacks_sheet import FILES
from .font_naming import save_renamed
from .font_patching_anchors import load_human_anchors
from .font_patching_inherit import ensure_base_record_for_glyph, intervals, set_anchor_in_baserec
from .font_patching_letterrules import _bounds, glyph_segments
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLES

NAME = "curatedpart2"
TEX_PATH = TEX_DIR / "curated_part2_test_sheet.tex"


def path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-{NAME}.otf"


class Part2Rules(Rules):
    """The X rules of this sheet. Each takes (letter, class, y) and returns the anchor's X."""

    def _shape(self, char):
        glyph = self.cmap[ord(char)]
        _, low, _, high = _bounds(self.glyphs, glyph)
        return glyph_segments(self.glyphs, glyph), low, high

    def shared_stroke(self, char, cls, y):
        """Digraphs: the middle of the stroke that the two letters share, the second stroke from the left; the median
        over the heights from 15 to 85 % where there are three strokes or more."""
        segs, low, high = self._shape(char)
        found = []
        for percent in range(15, 86):
            strokes = intervals(segs, self.slope, low + (high - low) * percent / 100 + 0.3)
            if len(strokes) >= 3:
                found.append(sum(strokes[1]) / 2)
        return self._carried(median(found), cls, y)

    def outer_feet(self, char, cls, y):
        """Halfway between the outermost strokes where they stand on the baseline (V: its one vertex)."""
        strokes = intervals(self._shape(char)[0], self.slope, 10.5)
        return self._carried((sum(strokes[0]) + sum(strokes[-1])) / 4, cls, y)

    def vertex(self, char, cls, y):
        """The middle of the stroke at the baseline, where the arms of y meet; the tail does not count."""
        return self._carried(sum(intervals(self._shape(char)[0], self.slope, 0.5)[0]) / 2, cls, y)

    def bowl(self, char, cls, y):
        """β: the middle of the lower bowl from the stem's right edge to the letter's, between the baseline and 120."""
        segs = self._shape(char)[0]
        rows = [intervals(segs, self.slope, h + 0.5) for h in range(0, 120)]
        rows = [r for r in rows if len(r) >= 2]
        return self._carried((median(r[0][1] for r in rows) + max(r[-1][1] for r in rows)) / 2, cls, y)

    def as_c(self, char, cls, y):
        """As far from the middle of the ink as c's anchor is from c's."""
        cx, cy = self.anchor("c", cls)
        return self.ink(char, cls, y) + cx - self.ink("c", cls, cy)


# (letter, class, styles, rule, heading, why)
VISIBLE = [
    ("ȴ", 2, ALL, "ink", "under the middle of the letter with its curl",
     "It is under the stem now. The comparison fonts centre the mark on the whole letter, or go further right."),
    ("ɭ", 2, ALL, "ink", "under the middle of the letter with its tail", "As ȴ. The comparison fonts stand on both sides of the middle."),
    ("ʗ", 0, ALL, "as_c", "as far right of the middle as on c",
     "ʗ is a stretched c with the same opening. Regular was set from c, 10 further right; the other styles are on the middle or the metric candidate."),
    ("t", 0, (R,), "ink", "on the middle of the letter, as in the other styles",
     "24 left now: neither over the highest point (1 right) nor over the stem (34 left). The accents of ṫ and ẗ would move with it."),
    ("æ", 2, ALL, "shared_stroke", "under the stroke shared by a and e",
     "The digraph rule, as Æ Œ œ ɶ below. The comparison fonts are within 15 of their own shared stroke."),
    ("β", 2, ALL, "bowl", "under the middle of the lower bowl, without the stem",
     "This is the recorded reason, now measured alike in every style: the upright styles do not move, and the italics come into the comparison fonts' range. The height is at the baseline reference already."),
]
QUIET = [
    ("Digraphs: the stroke shared by the two letters",
     [("Æ", 2, ALL, "shared_stroke"), ("Œ", 0, ALL, "shared_stroke"), ("Œ", 2, ALL, "shared_stroke"), ("œ", 0, ALL, "shared_stroke"),
      ("œ", 2, ALL, "shared_stroke"), ("ɶ", 0, ALL, "shared_stroke"), ("ɶ", 2, ALL, "shared_stroke")]),
    ("Pointed letters: the vertex, or halfway between the outer two",
     [("V", 2, ALL, "outer_feet"), ("W", 2, ALL, "outer_feet"), ("y", 2, ITALICS, "vertex")]),
    ("Middle of the ink", [("W", 0, ALL, "ink")]),
]
# Curated anchors that stay, where the verdict of part 1's sheet is replaced
STAY = {
    ("ƈ", 0): "c's halfway rule on ƈ without its hook (decided 2026-12-28). The comparison fonts are further left in the upright styles.",
    ("ɽ", 0): "Midway between the stem and the ball, without the slab serif; up to 8 right of the range.",
    ("S", 0): "The middle of the top quarter; the semibold styles are not on it, so it is no rule.",
    ("æ", 0): "The middle of the top quarter. The shared stroke would put it about 10 left; the comparison fonts stand right of theirs, as ours does.",
    ("z", 0): "Near the middle of the top bar. A rule from the bar would put the mark 13 to 20 further right, out of the range.",
    ("ʐ", 0): "On the middle of the top bar, within 4; the hook does not count. Part 1 proposed 29 further left in semibold italic by mistake.",
    ("A", 2): "The feet differ in width: a rule from them would move semibold 19 left.",
    ("ȿ", 2): "In the range. Only regular has an anchor.",
}


def _items():
    return [p[:4] for p in VISIBLE] + [item for _, items in QUIET for item in items]


def _build(style):
    font = TTFont(patched(style))
    rules, new = Part2Rules(font, style), []
    for char, cls, styles, rule in _items():
        if style in styles:
            old = rules.anchor(char, cls)
            new.append((char, cls, old, (round(getattr(rules, rule)(char, cls, old[1])), old[1])))
    for char, cls, _, (x, y) in new:    # set together, so that no rule reads a changed anchor
        set_anchor_in_baserec(ensure_base_record_for_glyph(rules.sub, rules.cmap[ord(char)])[0], cls, x, y)
    save_renamed(font, path(style))
    return style, new


def build_fonts():
    with ProcessPoolExecutor(4) as pool:
        for style, new in pool.map(_build, STYLES):
            print(style, "  ".join(f"{c} {SIDE[k]} {a}->{b}" for c, k, a, b in new))


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _after(style):
    return _read(path(style), SLOPE[style])


def _block(number, proposal):
    char, cls, styles, _, heading, why = proposal
    now, new, numbers, theirs = [], [], [], []
    for style in STYLES:
        a, b = _ours(style), _after(style)
        x, z = _off(a, char, cls), _off(b, char, cls)
        now.append(_lined(a, r"\Patch", style, char, cls))
        new.append(_lined(b, r"\Check", style, char, cls) if style in styles else r"\textcolor{gray}{unchanged}")
        numbers.append(rf"{_signed(x)} $\to$ \textbf{{{_signed(z)}}}" if style in styles else _signed(x))
        theirs.append(rf"{{\footnotesize {_fonts(_range(style, char, cls))}}}")
    strut = r"\rule[-26pt]{0pt}{64pt}"
    out = [r"\begin{minipage}[t]{.485\textwidth}" + rf"\subsection*{{{number}. {char} {SIDE[cls]}: {heading}}}{why}\par\smallskip",
           r"\begin{tabular}{@{}l" + r"@{\hspace{16pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule",
           rf"{strut}before & " + " & ".join(now) + r"\\", rf"{strut}\textbf{{after}} & " + " & ".join(new) + r"\\",
           "from the middle & " + " & ".join(numbers) + r"\\", "comparison fonts & " + " & ".join(theirs) + r"\\"]
    for name, family in COMPARISON:
        cells = [_lined(_read(f"fonts/{_comparison_paths(name)[i]}"), family, s, char, cls, 24) for i, s in enumerate(STYLES)]
        if any(c != "--" for c in cells):
            out.append(rf"\rule[-18pt]{{0pt}}{{44pt}}{name} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}\end{minipage}"])


def _quiet(items):
    """Before and after beside each other, per style."""
    rows = [r"\begin{longtable}{@{}l" + r"@{\hspace{14pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule\endhead"]
    for char, cls, styles, _ in items:
        cells = []
        for style in STYLES:
            a, b = _ours(style), _after(style)
            x, z = _off(a, char, cls), _off(b, char, cls)
            if style in styles:
                cells.append(rf"{_lined(a, chr(92) + 'Patch', style, char, cls, 24)}\ {_lined(b, chr(92) + 'Check', style, char, cls, 24)}\ \ {_signed(x)} $\to$ \textbf{{{_signed(z)}}}")
            else:
                cells.append(rf"\textcolor{{gray}}{{{_signed(x)}}}")
        rows.append(rf"\rule[-18pt]{{0pt}}{{46pt}}{char} {SIDE[cls]} & " + " & ".join(cells) + r"\\")
    return "\n".join([*rows, r"\bottomrule\end{longtable}"])


def _left():
    """{(letter, class): styles where it is curated and no rule of this sheet sets it}."""
    set_here = {(c, k, s) for c, k, styles, _ in _items() for s in styles}
    left = {}
    for style in STYLES:
        for cp, classes in load_human_anchors(style)["bases"].items():
            for cls in classes:
                if (chr(cp), cls, style) not in set_here:
                    left.setdefault((chr(cp), cls), []).append(style)
    return left


def _keep(left):
    notes = {key: note for key, (kind, note) in REVIEW.items() if kind == KEEP} | STAY
    if missing := set(left) - set(notes):
        raise ValueError(f"curated anchors without a note: {sorted(missing)}")
    rows = [r"\begin{longtable}{@{}l@{\hspace{8pt}}*{4}{l@{\hspace{8pt}}}p{5.6cm}@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r" & \\\midrule\endhead"]
    for key, styles in left.items():
        cells = []
        for style in STYLES:
            value = _signed(_off(_ours(style), *key))
            value = rf"\textbf{{{value}}}" if style in styles else rf"\textcolor{{gray}}{{{value}}}"
            cells.append(rf"{_lined(_ours(style), chr(92) + 'Patch', style, *key, 24)}\ \ {value}\ {{\scriptsize({_fonts(_range(style, *key))})}}")
        rows.append(rf"\rule[-16pt]{{0pt}}{{44pt}}{key[0]} {SIDE[key[1]]} & " + " & ".join(cells) + rf" & {notes[key]}\\")
    return "\n".join([*rows, r"\bottomrule\end{longtable}"])


def curated_count():
    return sum(len(classes) for s in STYLES for classes in load_human_anchors(s)["bases"].values())


def write_sheet():
    left = _left()
    stay = sum(map(len, left.values()))
    for char, cls, styles, rule in _items():
        print(char, SIDE[cls], rule, *(f"{_off(_ours(s), char, cls)}->{_off(_after(s), char, cls)} {_range(s, char, cls)}" for s in styles), sep="  ")
    print(f"curated {curated_count()}, left {stay}")
    intro = rf"""\section*{{Curated anchors, part 2: before and after}}
\textbf{{Parts A and B approved 2027-01-01,}} as proposed. Part C has not been checked by eye yet.

Of the {curated_count()} base anchors that are still curated, parts A and B leave {stay}.

\textbf{{Part A}} has the changes that you can see. \textbf{{Part B}} has rules that would put curated anchors where they already are, or within a few units. The digraphs have a rule of their own there, apart from the pointed letters. \textbf{{Part C}} has the anchors that would stay curated, for a check by eye.

\textcolor{{red}}{{Red line:}} the middle of the letter's ink, along the slant. Numbers: the macron's middle from that line, per 1000; minus is left. The comparison fonts are Brill (measured only), Gentium Plus, Junicode, Noto Serif, Pagella and STIX Two, as far as they have the letter, given as the lowest to the highest; a place more than 100 from all the others is left out.

"""
    body = [_head((r"\Check", NAME)).replace("run_cap_anchors_sheet", "run_curated_part2_sheet").replace(r"\begin{document}", "\\usepackage{longtable}\n\\begin{document}", 1),
            intro, "\\section*{Part A. Visible changes}\n", _pairs([_block(n, p) for n, p in enumerate(VISIBLE, 1)]),
            "\n\\newpage\\section*{Part B. Rules that change little or nothing}\nEach pair: before, after. Gray: not set by the rule.\n"]
    body += [f"\\subsection*{{{title}}}\n{_quiet(items)}\n" for title, items in QUIET]
    body += ["\\newpage\\section*{Part C. Still curated}\nBold: curated in that style; gray: set by another stage. In brackets: the comparison fonts.\n", _keep(left), "\n\\end{document}\n"]
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}")
