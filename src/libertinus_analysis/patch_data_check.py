# patch_data_check.py
"""
A check of the hand-edited data files before the patch runs (about a second a style), so that a wrong entry
is reported at once and not after the source font is built.

It reads the released OTF, whose anchors are the SFD build's (run_check_sfd_build.py), and reports:
    - data/anchor_deletions.py: an entry of DELETE or KEEP that is not the designer's anchor at the recorded
      place, or that is in both (stage 1's own test, on a copy in memory);
    - data/fontanchors_human/{style}.py: a base anchor that is not {class: (x, y)} with whole numbers;
    - data/precomposed_redraw.py: a letter or drawing the font lacks, a letter in more than one of PLACE, SHIFT and
      LEVEL in the style (FOOT may go with SHIFT, not with the others; NESTED_DOT with none; TOP with all but PLACE), or a SHIFT_AS
      entry for a letter that is not in SHIFT.
The stages still make their own tests.
"""

import contextlib
import io
import unicodedata

from fontTools.ttLib import TTFont

from data.precomposed_redraw import FOOT, LEVEL, NESTED_DOT, PLACE, SHIFT, SHIFT_AS, TOP

from .font_context import FONTS
from .font_patching_anchors import load_human_anchors
from .font_patching_deleteanchors import delete_bad_anchors
from .font_patching_mergeclasses import merge_anchor_classes


def _deletions(font, style, use_audit):
    lookup = FONTS[style]["lookup_index"]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            merge_anchor_classes(font, style, lookup)
            delete_bad_anchors(font, style, lookup, use_audit=use_audit)
    except ValueError as error:
        return [str(error)]
    return []


def _curated(style):
    problems = []
    for group, entries in load_human_anchors(style).items():
        for key, classes in entries.items():
            label = f"[{style}] data/fontanchors_human/{style}.py, {group}, {key if isinstance(key, str) else f'U+{key:04X}'}"
            if group.endswith("_by_name") != isinstance(key, str):
                problems.append(f"{label}: wrong kind of key")
            elif group.startswith("marks"):
                continue  # a mark's entry has a shape of its own; stage 7 reads it
            elif not isinstance(classes, dict):
                problems.append(f"{label}: not a dict of classes")
            else:
                for cls, xy in classes.items():
                    if not isinstance(cls, int) or len(xy) != 2 or not all(isinstance(v, int) for v in xy):
                        problems.append(f"{label}: class {cls!r}: {xy!r}")
    return problems


def _accents(font, style):
    problems, cmap = [], font.getBestCmap()
    where = f"[{style}] data/precomposed_redraw.py"
    placed = {chr(cp) for cp, (styles, _) in PLACE.items() if style in styles}
    seen = set()
    for letters, styles, side, _ in SHIFT:
        for char in letters if style in styles else "":
            if (char, side) in seen:
                problems.append(f"{where}: {char} {side} is twice in SHIFT")
            seen.add((char, side))
    shifted, level = {char for char, _ in seen}, set(LEVEL)
    feet = [char for letters, styles, *_ in FOOT if style in styles for char in letters]
    problems += [f"{where}: {char} is twice in FOOT" for char in sorted(set(feet)) if feet.count(char) > 1]
    feet = set(feet)
    tops = [char for letters, styles, *_ in TOP if style in styles for char in letters]
    problems += [f"{where}: {char} is twice in TOP" for char in sorted(set(tops)) if tops.count(char) > 1]
    tops = set(tops)
    nested = [char for letters, styles, *_ in NESTED_DOT if style in styles for char in letters]
    problems += [f"{where}: {char} is twice in NESTED_DOT" for char in sorted(set(nested)) if nested.count(char) > 1]
    nested = set(nested)
    for a, b, names in ((placed, shifted, "PLACE and SHIFT"), (placed, level, "PLACE and LEVEL"), (shifted, level, "SHIFT and LEVEL"),
                        (placed, feet, "PLACE and FOOT"), (level, feet, "LEVEL and FOOT"), (placed, tops, "PLACE and TOP"), (nested, placed | shifted | level | feet, "NESTED_DOT and another list")):
        problems += [f"{where}: {char} is in both {names}" for char in sorted(a & b)]
    ever_shifted = {char for letters, *_ in SHIFT for char in letters}
    problems += [f"{where}: {char} is in SHIFT_AS but not in SHIFT" for char in SHIFT_AS if char not in ever_shifted]
    references = {reference for _, reference, _ in LEVEL.values()}
    problems += [f"{where}: {char} takes its height from {reference}, whose accent the patch moves"
                 for char, (_, reference, _) in LEVEL.items() if reference in placed | level | feet]
    problems += [f"{where}: LEVEL, {char}: no glyph {drawing}"
                 for char, (drawing, *_) in LEVEL.items() if drawing and drawing not in font.getGlyphOrder()]
    for char in shifted | placed | level | feet | nested | references | set(SHIFT_AS) | set(SHIFT_AS.values()) | tops:
        if ord(char) not in cmap:
            problems.append(f"{where}: {char} (U+{ord(char):04X}) is not in the font")
        elif not unicodedata.decomposition(char):
            problems.append(f"{where}: {char} is not a precomposed letter")
    return problems


def check_patch_data(style, use_audit=False):
    """What is wrong in the data files for the style, as lines; empty if nothing is."""
    font = TTFont(FONTS[style]["path"])
    return _accents(font, style) + _curated(style) + _deletions(font, style, use_audit)
