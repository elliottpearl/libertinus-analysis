# patch_data_check.py
"""
A check of the hand-edited data files before the patch runs (about a second a style), so that a wrong entry
is reported at once and not after the source font is built.

It reads the released OTF, whose anchors are the SFD build's (run_check_sfd_build.py), and reports:
    - data/anchor_deletions.py: an entry of DELETE or KEEP that is not the designer's anchor at the recorded
      place, or that is in both (stage 1's own test, on a copy in memory);
    - data/fontanchors_human/{style}.py: an anchor that is not {class: (x, y)} with whole numbers, or a mark with
      more than one class, or a base anchor that a letter rule sets too (stage 7b2);
    - data/precomposed_redraw.py: a letter or drawing the font lacks, a letter in PLACE and also in SHIFT or
      LEVEL in the style (LEVEL may go with SHIFT; FOOT may go with SHIFT, not with the others; NESTED_DOT with none; TOP with all but PLACE), or a SHIFT_AS
      entry for a letter that is not in SHIFT;
    - the same file, the tables of second accents (BESIDE_*, JOINED, GRAVE_BY_SEMIBOLD, NESTED_ACUTE, HORNED_DRAWING)
      and SHIFT_UNFOUND: an unknown style, a letter the font lacks, a letter (or its model) without the number of
      accents above that the table works on, a wrong kind of value, or a model that the same table moves
      only after the letter that goes by it.
The stages still make their own tests.
"""

import contextlib
import io
import unicodedata

from fontTools.ttLib import TTFont

from data.precomposed_redraw import (
    BESIDE_AS, BESIDE_DOT, BESIDE_DRAWING, BESIDE_FIRST, BESIDE_FOOT, BESIDE_LEVEL, BESIDE_OVER, BESIDE_RISE, BESIDE_WEIGHT,
    FOOT, GRAVE_BY_SEMIBOLD, HORNED_DRAWING, JOINED, LEVEL, NESTED_ACUTE, NESTED_DOT, PLACE, SHIFT, SHIFT_AS, SHIFT_UNFOUND, TOP,
)

from .font_context import FONTS
from .font_patching_anchors import load_human_anchors
from .font_patching_deleteanchors import delete_bad_anchors
from .font_patching_horns import ACCENTED
from .font_patching_letterrules import RULES
from .font_patching_mergeclasses import merge_anchor_classes
from .font_source import STYLES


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
            elif not isinstance(classes, dict):
                problems.append(f"{label}: not a dict of classes")
            else:
                if group.startswith("marks") and len(classes) != 1:
                    problems.append(f"{label}: {len(classes)} classes; a mark has one")
                for cls, xy in classes.items():
                    if not isinstance(cls, int) or len(xy) != 2 or not all(isinstance(v, int) for v in xy):
                        problems.append(f"{label}: class {cls!r}: {xy!r}")
                    elif group == "bases" and (key, cls, style) in RULES:
                        problems.append(f"{label}: class {cls} is also set by a letter rule (font_patching_letterrules.py)")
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
    for a, b, names in ((placed, shifted, "PLACE and SHIFT"), (placed, level, "PLACE and LEVEL"),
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


def _accents_above(char):
    """How many accents stand above the letter (not the horn)."""
    return sum(unicodedata.combining(mark) == 230 for mark in unicodedata.normalize("NFD", char)[1:])


def _second_accents(font, style):
    """The tables of second accents, and SHIFT_UNFOUND."""
    problems, cmap, where = [], font.getBestCmap(), f"[{style}] data/precomposed_redraw.py"

    def letter(table, char, accents):
        """Is it a letter of the font with that many accents above?"""
        if not isinstance(char, str) or len(char) != 1:
            problems.append(f"{where}: {table}: {char!r} is not one letter")
        elif ord(char) not in cmap:
            problems.append(f"{where}: {table}: {char} (U+{ord(char):04X}) is not in the font")
        elif _accents_above(char) != accents:
            problems.append(f"{where}: {table}: {char} has {_accents_above(char)} accents above, not {accents}")

    def number(table, char, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            problems.append(f"{where}: {table}, {char}: {value!r} is not a number")

    def order(table, entries):
        """A model that the table itself moves must stand before the letters that go by it."""
        chars = list(entries)
        for char, model in entries.items():
            if isinstance(model, str) and model in entries and chars.index(model) >= chars.index(char):
                problems.append(f"{where}: {table}: {char} goes by {model}, which the table moves later")

    by_style = {"BESIDE_AS": BESIDE_AS, "BESIDE_OVER": BESIDE_OVER, "BESIDE_RISE": BESIDE_RISE, "BESIDE_FOOT": BESIDE_FOOT,
                "BESIDE_FIRST": BESIDE_FIRST, "BESIDE_WEIGHT": BESIDE_WEIGHT, "JOINED": JOINED,
                "GRAVE_BY_SEMIBOLD": GRAVE_BY_SEMIBOLD, "HORNED_DRAWING": HORNED_DRAWING}
    for table, styles in by_style.items():
        problems += [f"{where}: {table}: unknown style {name!r}" for name in styles if name not in STYLES]

    for table, entries in (("BESIDE_AS", BESIDE_AS.get(style, {})), ("BESIDE_OVER", BESIDE_OVER.get(style, {})),
                           ("BESIDE_LEVEL", BESIDE_LEVEL)):
        for char, model in entries.items():
            letter(table, char, 2)
            if table == "BESIDE_OVER" and not isinstance(model, (str, tuple)):
                if isinstance(model, bool) or not isinstance(model, int):   # stage 9- takes whole units only
                    problems.append(f"{where}: {table}, {char}: {model!r} is not a whole number")
            elif isinstance(model, tuple) and table != "BESIDE_LEVEL":
                if len(model) != 2 or model[1] not in STYLES:
                    problems.append(f"{where}: {table}, {char}: {model!r} is not (letter, style)")
                else:
                    letter(table, model[0], 2)
            else:
                letter(table, model, 2)
        order(table, entries)
    for table, entries in (("BESIDE_RISE", BESIDE_RISE.get(style, {})), ("BESIDE_FOOT", BESIDE_FOOT.get(style, {}))):
        for char, value in entries.items():
            letter(table, char, 2)
            number(table, char, value)
    for table, entries in (("BESIDE_FIRST", BESIDE_FIRST.get(style, {})), ("BESIDE_DRAWING", BESIDE_DRAWING)):
        for char, plain in entries.items():
            letter(table, char, 2)
            letter(table, plain, 1)
    for table, entries in (("BESIDE_DOT", BESIDE_DOT), ("NESTED_ACUTE", NESTED_ACUTE)):
        for char, (plain, value) in entries.items():
            letter(table, char, 2)
            letter(table, plain, 1)
            number(table, char, value)
    for letters, drawing, model in BESIDE_WEIGHT.get(style, ()):
        for char in letters + model:
            letter("BESIDE_WEIGHT", char, 2)
        if drawing not in font.getGlyphOrder():
            problems.append(f"{where}: BESIDE_WEIGHT, {letters}: no glyph {drawing}")
    for char in GRAVE_BY_SEMIBOLD.get(style, ""):
        letter("GRAVE_BY_SEMIBOLD", char, 2)
    for char, (plain, sister, model_style) in JOINED.get(style, {}).items():
        letter("JOINED", char, 2)
        letter("JOINED", plain, 1)
        letter("JOINED", sister, 2)
        if model_style not in STYLES:
            problems.append(f"{where}: JOINED, {char}: unknown style {model_style!r}")
    for char, plain in HORNED_DRAWING.get(style, {}).items():
        letter("HORNED_DRAWING", char, 1)
        letter("HORNED_DRAWING", plain, 1)
        if char not in ACCENTED:
            problems.append(f"{where}: HORNED_DRAWING: {char} is not a horned letter with an accent")
    above = {char for letters, _, side, _ in SHIFT if side == "above" for char in letters}
    for char, model in SHIFT_UNFOUND.items():
        for each in (char, model):
            letter("SHIFT_UNFOUND", each, 2)
            if each not in above:
                problems.append(f"{where}: {each} is in SHIFT_UNFOUND but not in SHIFT above")
    return problems


def check_patch_data(style, use_audit=False):
    """What is wrong in the data files for the style, as lines; empty if nothing is."""
    font = TTFont(FONTS[style]["path"])
    return _accents(font, style) + _second_accents(font, style) + _curated(style) + _deletions(font, style, use_audit)
