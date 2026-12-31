# beside_checks.py
"""
The record of which side-by-side and nested accents (BESIDE and NESTED, data/precomposed_beside.py) have had their clearance checked by eye:
data/beside_checked.json, {letter: {style: {clearance, offset, overlap, date, note}}}.

clearance   the nearest distance between the outlines of the two accents
offset      the second accent's middle from the first's, across the slant
overlap     how far the two overlap in height

The three measurements are those of the day of the check. status() compares them with the font as it is now.
"""

import json
from datetime import date

from data.precomposed_beside import BESIDE, NESTED
from data.precomposed_redraw import BESIDE_AS, BESIDE_DOT, BESIDE_FOOT, BESIDE_OVER, BESIDE_RISE, BESIDE_WEIGHT, GRAVE_BY_SEMIBOLD, JOINED

from .config import ROOT

PATH = ROOT / "data" / "beside_checked.json"
SAME = 1   # units: a smaller change is rounding
LETTERS = {char: reason for chars, reason in BESIDE + NESTED for char in chars}
KEYS = ("clearance", "offset", "overlap")

TO_CHECK, CHANGED, SET, CHECKED = "to check", "changed", "set", "checked"


def load():
    return json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else {}


def _set_by_patch(char, style):
    """Whether the patch itself sets the gap, by a rule approved on a test sheet."""
    from .font_patching_capaccents import TOUCHING   # it imports the report, through font_patching_accents
    return (char in JOINED.get(style, {}) or char in GRAVE_BY_SEMIBOLD.get(style, "")
            or char in TOUCHING.get(style, "") or char in BESIDE_AS.get(style, {}) or char in BESIDE_DOT
            or char in BESIDE_OVER.get(style, {}) or char in BESIDE_RISE.get(style, {}) or char in BESIDE_FOOT.get(style, {})
            or any(char in letters for letters, *_ in BESIDE_WEIGHT.get(style, ())))


def status(records, char, style, measured):
    """(status, the record or None); measured is (clearance, offset, overlap), or None if it could not be measured."""
    record = records.get(char, {}).get(style)
    if record:
        same = measured is not None and all(abs(record[k] - m) <= SAME for k, m in zip(KEYS, measured))
        return (CHECKED if same else CHANGED), record
    return (SET if _set_by_patch(char, style) else TO_CHECK), None


def record(measurements, chars, styles, note=""):
    """Record the letters as checked in the styles, at the present measurements {(letter, style): (…)}. Returns lines."""
    unknown = [c for c in chars if c not in LETTERS]
    if unknown:
        raise SystemExit(f"not in BESIDE or NESTED (data/precomposed_beside.py): {' '.join(unknown)}")
    records, lines = load(), []
    for char in chars:
        for style in styles:
            measured = measurements.get((char, style))
            if measured is None:
                raise SystemExit(f"{char} {style}: the distance between the accents could not be measured; nothing recorded")
            entry = dict(zip(KEYS, measured), date=date.today().isoformat())
            if note:
                entry["note"] = note
            records.setdefault(char, {})[style] = entry
            lines.append(f"checked: {char} {style}, clearance {measured[0]}")
    text = json.dumps(dict(sorted(records.items())), ensure_ascii=False, indent=1)
    PATH.write_text(text + "\n", encoding="utf-8")
    return lines
