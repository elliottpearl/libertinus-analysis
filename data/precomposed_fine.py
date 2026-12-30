# data/precomposed_fine.py
"""
Precomposed letters that the patched anchors would not build, and are not meant to (decided 2026-12-26; Å 2026-12-27):
their accents are not compared with the anchors, and the letters are listed apart
on tex/precomposed_redraw_sheet.pdf, without measurements.

CARON: the Czech and Slovak form of the caron on letters with an ascender is a
drawing of its own, like an apostrophe, not a caron. It could be built with a comma
above right, which is not worth a redraw. Since 2026-12-30 the patch corrects the space after them:
the widths of regular ť and semibold italic Ľ, and kerning before b h k l and closing punctuation.

RING: the ring of Å is merged with the apex, in all four styles. Å is a letter of its own
in the Scandinavian languages, and Junicode and Noto Serif fuse it too. The combining ring
keeps its clearance, so A + CGJ + U+030A differs on purpose. Ů is not listed: its
ring is not fused, but dips between the serifs.

HORN: the Vietnamese letters with a horn and an accent above. Until 2026-12-30 they were left as the designer
composed them; since then the patch has the accent where the plain letter has it (ớ as ó), clear of the horn
(font_patching_horns.py), and wider semibold ơ ư Ư. Ơ ơ ư have no above anchor on purpose: the marks that Vietnamese uses
are all precomposed, and others would run into the horn. Ư has U's anchor (stage 9),
because on it no mark touched the horn. In LangSci's sources the only other mark above
a horned letter is one breve, in the Bahnar title "nơ̆r" (volume 48, bibliography).
"""

CARON = "caron drawn as an apostrophe, the Czech and Slovak form"
RING = "ring merged with the apex, on purpose"
HORN = "Vietnamese horn and accent; the accent as on the plain letter"

FINE = {
    **dict.fromkeys((0x010F, 0x013D, 0x013E, 0x0165), CARON),            # ď Ľ ľ ť
    0x00C5: RING,                                                       # Å
    **dict.fromkeys((*range(0x1EDA, 0x1EE2), *range(0x1EE8, 0x1EF0)), HORN),   # Ớ ớ Ờ ờ Ở ở Ỡ ỡ Ứ ứ Ừ ừ Ử ử Ữ ữ
}
