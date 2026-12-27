# data/precomposed_fine.py
"""
Precomposed letters that are fine as the designer drew them, though the patched
anchors would not build them (decided 2026-12-26): never redrawn, and listed apart
on tex/precomposed_redraw_sheet.pdf, without measurements.

CARON: the Czech and Slovak form of the caron on letters with an ascender is a
drawing of its own, like an apostrophe, not a caron. It could be built with a comma
above right, which is not worth a redraw.

HORN: the Vietnamese letters with a horn and an accent above are the designer's own
compositions. Ơ ơ ư have no above anchor on purpose: the marks that Vietnamese uses
are all precomposed, and others would run into the horn. Ư has U's anchor (stage 9),
because on it no mark touched the horn. In LangSci's sources the only other mark above
a horned letter is one breve, in the Bahnar title "nơ̆r" (volume 48, bibliography).
"""

CARON = "caron drawn as an apostrophe, the Czech and Slovak form"
HORN = "Vietnamese horn and accent, composed by the designer"

FINE = {
    **dict.fromkeys((0x010F, 0x013D, 0x013E, 0x0165), CARON),            # ď Ľ ľ ť
    **dict.fromkeys((*range(0x1EDA, 0x1EE2), *range(0x1EE8, 0x1EF0)), HORN),   # Ớ ớ Ờ ờ Ở ở Ỡ ỡ Ứ ứ Ừ ừ Ử ử Ữ ữ
}
