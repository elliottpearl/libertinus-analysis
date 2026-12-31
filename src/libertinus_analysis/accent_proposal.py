# accent_proposal.py
"""
What the sheets that propose anchors and accent moves for precomposed letters share (accent_rest_sheet.py,
accent_last_sheet.py). A Proposal holds the entries; build() writes the test fonts by the whole patch with the
entries added to its data in memory, so that they are what the patch would give; write_sheet() compares them with the patched
fonts and the comparison fonts (Brill measured in memory, never drawn).
"""

import contextlib
import importlib
import io
import statistics
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from tempfile import mkdtemp
from typing import Callable

from data import precomposed_redraw as redraw

from fontTools.ttLib import TTFont

from .cap_anchors_sheet import CGJ, COMPARISON, Letters, _anchor, _comparison_paths, _head
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, STYLES, FINE, Style, _letters, _short_mark, decompose

ABOVE, BELOW = 0, 2


@dataclass
class Proposal:
    name: str       # of the test fonts: fonts/*-{name}.otf
    tex: str        # the sheet, without .tex
    script: str     # its run script, without .py
    intro: str      # LaTeX; @ANCHORS@ @ACCENTS@ @COMPARED@ @BEFORE@ @AFTER@ are filled in
    shift: list     # as SHIFT in data/precomposed_redraw.py
    groups: tuple   # (title, side, combining mark) of the accents section
    deletions: dict = field(default_factory=dict)   # {style: {(glyph, class)}}: the designer's anchor goes, for the metric candidate
    curated: dict = field(default_factory=dict)     # {style: {letter: {class: X}}}; Y stays on the reference line
    dropped: dict = field(default_factory=dict)     # {style: {(letter, class)}}: a curated anchor that goes
    unfound: dict = field(default_factory=dict)     # as SHIFT_UNFOUND
    marks: dict = field(default_factory=dict)       # {style: {combining mark: {class: (x, y)}}}
    foot: list = field(default_factory=list)        # as FOOT
    top: list = field(default_factory=list)         # as TOP
    nested_acute: dict = field(default_factory=dict)   # as NESTED_ACUTE
    grave_by_semibold: dict = field(default_factory=dict)   # as GRAVE_BY_SEMIBOLD
    joined: dict = field(default_factory=dict)      # as JOINED
    beside_weight: dict = field(default_factory=dict)   # as BESIDE_WEIGHT
    beside_as: dict = field(default_factory=dict)   # as BESIDE_AS
    beside_over: dict = field(default_factory=dict)   # as BESIDE_OVER
    beside_rise: dict = field(default_factory=dict)   # as BESIDE_RISE
    beside_drawing: dict = field(default_factory=dict)   # as BESIDE_DRAWING
    beside_level: dict = field(default_factory=dict)   # as BESIDE_LEVEL
    beside_foot: dict = field(default_factory=dict)   # as BESIDE_FOOT
    beside_first: dict = field(default_factory=dict)   # as BESIDE_FIRST
    beside_dot: dict = field(default_factory=dict)  # as BESIDE_DOT
    second_raise: dict = field(default_factory=dict)   # as SECOND_RAISE in font_patching_marktomark.py
    outline: dict = field(default_factory=dict)     # {table of font_patching_roundedletters: {code point: classes}}
    marks_by_name: dict = field(default_factory=dict)   # {style: {mark glyph: {class: (x, y)}}}
    raised: dict = field(default_factory=dict)      # as RAISED in font_patching_sourceerrors.py
    place: str = ""                                 # letters for PLACE, in every style
    extra_section: Callable | None = None           # more LaTeX before the base anchors


def path(p, style):
    return f"fonts/LibertinusSerif-{FILES[style]}-{p.name}.otf"


def _anchor_y(char, side):
    return -110 if side == BELOW else 850 if char.isupper() else 645


def _build(job):
    p, style = job
    from . import font_patching, font_patching_marktomark, font_patching_roundedletters, font_patching_sourceerrors
    listed = lambda rows: {(char, side) for letters, styles, side, _ in rows if style in styles for char in letters}
    if twice := listed(p.shift) & listed(redraw.SHIFT):
        raise ValueError(f"{style}: already in SHIFT, would move twice: {sorted(twice)}")
    redraw.SHIFT.extend(p.shift)
    redraw.SHIFT_UNFOUND.update(p.unfound)
    redraw.FOOT.extend(p.foot)
    redraw.TOP.extend(p.top)
    redraw.NESTED_ACUTE.update(p.nested_acute)
    for table, letters in p.outline.items():
        getattr(font_patching_roundedletters, table).update(letters)
    redraw.GRAVE_BY_SEMIBOLD.update(p.grave_by_semibold)
    redraw.JOINED.update(p.joined)
    redraw.BESIDE_WEIGHT.update(p.beside_weight)
    for table, entries in ((redraw.BESIDE_AS, p.beside_as), (redraw.BESIDE_OVER, p.beside_over), (redraw.BESIDE_RISE, p.beside_rise),
                           (redraw.BESIDE_FOOT, p.beside_foot), (redraw.BESIDE_FIRST, p.beside_first)):
        for where, letters in entries.items():
            table[where] = {**table.get(where, {}), **letters}
    redraw.BESIDE_DOT.update(p.beside_dot)
    font_patching_marktomark.SECOND_RAISE.update(p.second_raise)
    redraw.BESIDE_DRAWING.update(p.beside_drawing)
    redraw.BESIDE_LEVEL.update(p.beside_level)
    bases = importlib.import_module(f"data.fontanchors_human.{style}").anchors["bases"]
    for char, anchors in p.curated.get(style, {}).items():
        bases.setdefault(ord(char), {}).update({side: (x, _anchor_y(char, side)) for side, x in anchors.items()})
    for char, side in p.dropped.get(style, ()):
        del bases[ord(char)][side]
    marks = importlib.import_module(f"data.fontanchors_human.{style}").anchors["marks"]
    for mark, anchors in p.marks.get(style, {}).items():
        marks.setdefault(ord(mark), {}).update(anchors)
    by_name = importlib.import_module(f"data.fontanchors_human.{style}").anchors["marks_by_name"]
    for glyph, anchors in p.marks_by_name.get(style, {}).items():
        by_name.setdefault(glyph, {}).update(anchors)
    font_patching_sourceerrors.RAISED.update(p.raised)
    redraw.PLACE.update({ord(char): (STYLES, "accent too low") for char in p.place})
    # the test fonts must not overwrite the patch's own provenance records
    font_patching.PROVENANCE_DIR = Path(mkdtemp())
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        font_patching.patch_font(style, output_path=Path(path(p, style)), extra_deletions=p.deletions.get(style, frozenset()))
    return style, log.getvalue().splitlines()


def build(p):
    """Write the test fonts; {style: the patch's log}."""
    with ProcessPoolExecutor(4) as pool:
        return dict(pool.map(_build, [(p, s) for s in STYLES]))


# ------------------------------------------------------------
# Measuring
# ------------------------------------------------------------
CLASS_SIDE = {ABOVE: "above", BELOW: "below"}
SYMMETRIC = {"above": "\u0307\u0304\u030c\u0302\u0308", "below": "\u0323\u0331"}
FONTS = (("Brill", None), *COMPARISON)


def moved_anchors(p):
    """[(letter, class, style)] of the anchors that change, above first."""
    found = {(glyph, side, style) for style, anchors in p.deletions.items() for glyph, side in anchors}
    found |= {(char, side, style) for style, letters in p.curated.items() for char, anchors in letters.items() for side in anchors}
    found |= {(char, side, style) for style, anchors in p.dropped.items() for char, side in anchors}
    styles = {"ROMAN_CLOSED": ("regular", "semibold")}
    found |= {(chr(cp), side, style) for table, letters in p.outline.items() for cp, sides in letters.items() for side in sides
              for style in styles.get(table, STYLES)}
    return sorted(found, key=lambda m: (m[1], m[0].lower(), m[0], STYLES.index(m[2])))


def _place(m, base, side, ours):
    """The middle of a symmetric mark from the middle of the letter's ink: the median over the marks. Ours composed, others precomposed."""
    values = []
    for mark in SYMMETRIC[side]:
        if ours:
            found = m.composed(base, mark, CGJ)
            values.append(None if found is None else found[0] + (m.middle(base) - m.ink(base)) * m.scale)
        else:
            char = unicodedata.normalize("NFC", base + mark)
            values.append(m.offset(char, side) if len(char) == 1 else None)
    values = [v for v in values if v is not None]
    return round(statistics.median(values)) if values else None


def _measure(job):
    """(style, {(letter, class): (X now, X new, place now, place new, places in the comparison fonts)}, {(letter, side): move},
    {letter: how far its accents are from the anchors in the test font})."""
    p, style = job
    index = STYLES.index(style)
    now, new = Letters(patched(style), SLOPE[style]), Letters(path(p, style), SLOPE[style])
    others = [Letters(f"fonts/{_comparison_paths(name)[index]}") for name, _ in FONTS]
    fonts = TTFont(patched(style)), TTFont(path(p, style))
    anchors = {}
    for char, side, where in moved_anchors(p):
        if where == style:
            name = CLASS_SIDE[side]
            anchors[char, side] = (*(_anchor(font, style, char, name)[0] for font in fonts), _place(now, char, name, True),
                                   _place(new, char, name, True), [x for m in others if (x := _place(m, char, name, False)) is not None])
    moves = {}
    for letters, styles, side, _ in p.shift:
        for char in letters:
            a, b = now.offset(char, side), new.offset(char, side)
            moves[char, side] = None if a is None or b is None else (b - a, b, [v for m in others if (v := m.offset(char, side)) is not None])
    font = Style(style, fonts[1])
    return style, anchors, moves, {cp: font.compare(cp, text) for cp, text in _letters().items()}


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
REACH = 20
PER_ROW = 14
OTHERS = "Other accents on a letter whose anchor moves"


def _signed(value):
    return "--" if value is None else "0" if not value else f"{value:+d}".replace("-", "$-$")


def _outside(value, others):
    return bool(others) and not min(others) <= value <= max(others)


def _sample(family, style, text, size):
    return rf"{{{family}{STYLE_TEX[style]}\fontsize{{{size}}}{{{size + 4}}}\selectfont {text}}}"


@cache
def _cmap(name, style):
    return TTFont(f"fonts/{_comparison_paths(name)[STYLES.index(style)]}").getBestCmap()


def _has(name, style, text):
    """Whether the comparison font has the precomposed letter."""
    return len(text) == 1 and ord(text) in _cmap(name, style)


def _spread(others):
    """Median and range of the comparison fonts, or -- where none has an accent on the letter."""
    return f"{_signed(round(statistics.median(others)))} ({_signed(min(others))} to {_signed(max(others))})" if others else "--"


def _anchor_table(p, anchors):
    """One row per anchor that changes: a macron and a dot (below) or caron (above) on the letter, now, proposed, and as other fonts have it."""
    names = [name for name, _ in COMPARISON]
    out = [r"{\setlength{\tabcolsep}{5pt}\begin{longtable}{@{}lrrrrll" + "l" * len(names) + r"@{}}\toprule letter & \multicolumn{2}{c}{anchor X} & "
           r"\multicolumn{2}{c}{mark} & other fonts & now & \textbf{proposed} & " + " & ".join(names[:-1]) + rf" & {names[-1]}\\"
           "\n" r" & now & new & now & new & median (range)\\\midrule\endhead"]
    out[0] = out[0].replace("lrrrrll", "lrrrrlll")
    for char, side, style in moved_anchors(p):
        x, new_x, place, new_place, others = anchors[style][char, side]
        marks = ("\u030c", "\u0304") if side == ABOVE else ("\u0323", "\u0331")
        ours = r"\,".join(rf"{char}\cgj {mark}" for mark in marks)
        theirs = r"\,".join(unicodedata.normalize("NFC", char + mark) for mark in marks[:1])
        fonts = " & ".join(_sample(family, style, theirs, 22) if _has(name, style, theirs) else "--" for name, family in COMPARISON)
        out.append(rf"{char} {CLASS_SIDE[side]}, {STYLE_LABEL[style].lower()} & {x} & {new_x} & {_signed(place)} & \textbf{{{_signed(new_place)}}} & "
                   rf"{_spread(others)} & "
                   rf"{_sample(PATCH, style, ours, 22)} & {_sample(REST, style, ours, 22)} & {fonts}\\[4pt]")
    return "\n".join([*out, r"\bottomrule\end{longtable}}"])


PATCH, REST = r"\Patch", r"\Rest"


def _letters_of(p, side, mark):
    """The letters of p.shift with that accent on that side, in code point order; with mark None the ones with no accent of p.groups."""
    named = {(s, m) for _, s, m in p.groups}
    found = set()
    for letters, _, where, _ in p.shift:
        for char in letters:
            marks = _marks(char, where)
            if where == side and (mark in marks if mark else not any((side, m) in named for m in marks)):
                found.add(char)
    return sorted(found)


def _marks(char, side):
    """The accents of the letter on that side."""
    return [m for m in decompose(ord(char))[1:] if (unicodedata.combining(m) == 220) == (side == "below")]


def _group(letters, side, moves):
    """The letters now and proposed in each style, and how far each accent moves."""
    out = []
    for start in range(0, len(letters), PER_ROW):
        part = letters[start:start + PER_ROW]
        out.append(r"\begin{tabular}{@{}ll" + "c" * len(part) + r"@{}}\toprule")
        for style in STYLES:
            for label, family in (("now", PATCH), (r"\textbf{proposed}", REST)):
                out.append(rf"{STYLE_LABEL[style] if label == 'now' else ''} & {label} & "
                           + " & ".join(_sample(family, style, char, 24) for char in part) + r"\\")
            values = []
            for char in part:
                move = moves[style].get((char, side))
                values.append(rf"{{\footnotesize {_signed(move[0]) if move else '?'}}}")
            out.append(" & & " + " & ".join(values) + r"\\" + (r"\bottomrule" if style == STYLES[-1] else r"\midrule"))
        out.append(r"\end{tabular}\par\medskip")
    return "\n".join(out)


def _left(results):
    """[(accent, letters)] still REACH or more units off sideways in some style."""
    groups, letters = {}, set()
    for found in results.values():
        for cp, result in found.items():
            if result is None or cp in FINE or result.split:
                continue
            stacked = {side for side, *_ in result.stacks}
            for mark, side, dx, *_ in result.rows:
                if abs(dx) >= REACH and side not in stacked:
                    groups.setdefault(mark, set()).add(chr(cp))
                    letters.add(cp)
    return sorted(groups.items(), key=lambda g: -len(g[1])), letters


def write_sheet(p):
    tex = TEX_DIR / f"{p.tex}.tex"
    with ProcessPoolExecutor(4) as pool:
        measured = list(pool.map(_measure, [(p, s) for s in STYLES]))
    anchors, moves = {s: a for s, a, _, _ in measured}, {s: m for s, _, m, _ in measured}
    groups, left = _left({s: r for s, _, _, r in measured})
    compared = [(b - d, b, others) for m in moves.values() for v in m.values() if v and v[2] for d, b, others in [v]]
    before, after = (sum(_outside(row[i], row[2]) for row in compared) for i in (0, 1))
    largest = max((abs(v[0]), char, style) for style, m in moves.items() for (char, _), v in m.items() if v)
    count = len({(char, side) for letters, _, side, _ in p.shift for char in letters})
    print(f"{len(moved_anchors(p))} anchors; {count} accents; outside the comparison fonts' range {before} -> {after} of {len(compared)}; "
          f"largest move {largest}; left {len(left)}")
    for style, m in moves.items():
        rows = [(c, v[0], v[1], sorted(v[2])) for (c, _), v in m.items() if v and _outside(v[1], v[2])]
        print(style, "still outside:", "; ".join(f"{c} {d:+} at {x:+} [{o[0]:+} {o[-1]:+}]" for c, d, x, o in rows))
    body = [_head((REST, p.name)).replace("run_cap_anchors_sheet", p.script).replace(
                r"\usepackage{booktabs}", r"\usepackage{booktabs}\usepackage{longtable}"),
            p.intro.replace("@ANCHORS@", str(len(moved_anchors(p)))).replace("@ACCENTS@", str(count)).replace("@COMPARED@", str(len(compared)))
            .replace("@BEFORE@", str(before)).replace("@AFTER@", str(after)).replace("@LARGEST@", str(largest[0])), p.extra_section(p) if p.extra_section else "",
            *([] if not moved_anchors(p) else [r"\section*{1. Base anchors}" "\n",
            "Mark: the middle of a symmetric mark from the middle of the letter's ink, across the slant, per 1000; minus is left. "
            "Other fonts: the same in their precomposed letters (Brill in the numbers only).\n\n",
            _anchor_table(p, anchors), "\n\\newpage"]), (r"\section*{2. Accents}" if moved_anchors(p) else r"\section*{Accents}") + "\nUnder each letter: how far its accent moves; plus is right.\n\n"]
    for title, side, mark in p.groups:
        body += [rf"\subsection*{{{title}}}" "\n", _group(_letters_of(p, side, mark), side, moves), "\n"]
    if any(_letters_of(p, side, None) for side in ("below", "above")):
        body.append(rf"\subsection*{{{OTHERS}}}" "\n")
    body += [_group(_letters_of(p, side, None), side, moves) + "\n" for side in ("below", "above")]
    body.append((r"\section*{3. What would be left}" if moved_anchors(p) else r"\section*{What would be left}") + "\n")
    if groups:
        body += [f"{len(left)} letters are still {REACH} or more units off sideways in some style:\\par\\medskip\n",
                 r"\begin{tabular}{@{}lr>{\raggedright\arraybackslash}p{19cm}@{}}\toprule accent & letters & \\\midrule" "\n",
                 "\n".join(rf"{_short_mark(chr(mark))} & {len(chars)} & {{{REST}\large {' '.join(sorted(chars))}}}\\[3pt]" for mark, chars in groups),
                 "\n" r"\bottomrule\end{tabular}" "\n"]
    else:
        body.append(f"No letter with one accent per side is {REACH} or more units off sideways in any style.\n")
    body.append("\\end{document}\n")
    tex.write_text("".join(body), encoding="utf-8")
    print(f"wrote {tex.name}")
