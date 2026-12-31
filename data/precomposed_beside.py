# data/precomposed_beside.py
"""
Precomposed letters whose second accent stands beside (or nested in) the first, not above it, on purpose.
Anchoring cannot reconstruct them, and the patch's rule for stacks (stage 9d) is not meant to.

BESIDE, NESTED: [(letters, reason)]: the second accent next to the first, or between its parts or in its bowl. Only for tex/precomposed_redraw_sheet.pdf; the patch does not read it. There these letters
are two groups of their own, without the composed (stacked) form: the height of the first accent is no open difference, and the distance between the
two accents is given instead of the stack's gap. A letter with its second accent beside the first that is not listed
here is flagged on the sheet.

UNSTACKED: [(letters, how the designer drew it, date of the decision)]: a reminder on the sheet; not read by the patch.

That a letter is listed says only that the arrangement is meant, not that the distance between its accents has been
checked. The checks are recorded per letter and style in data/beside_checked.json, by

    .venv/bin/python run_precomposed_redraw_report.py --checked ẤẦ --styles regular italic --note "..."

with the clearance measured at that time; if the accents move afterwards, the sheet asks for a new check.

It replaces data/precomposed_designer_stacks.py (chosen by eye 2026-12-18), which also had Ẵ, whose tilde is above
the breve, and letters that ccmp splits since (Ḕ Ȭ Ṍ Ṏ).
"""

VIETNAMESE = "the Vietnamese form; stays (2026-12-24, lowercase 2026-12-27)"
LOW_DOT = "dot beside or inside the accent, low in other fonts too; stays (2026-12-24, lowercase 2026-12-27)"

BESIDE = [
    ("ẤẦẨẾỀỂỐỒỔấầẩếềểốồổ", VIETNAMESE),   # not ẪỄỖ ẫễỗ, whose tilde is above the circumflex
    ("Ṥṥ", LOW_DOT),
]

NESTED = [
    ("ẮẰẲắằẳ", VIETNAMESE),               # in the bowl of the breve; not Ẵ ẵ
    ("Ṧṧ", LOW_DOT),
]

# The other way round: the designer had the accents side by side or nested, and the patch stacks them (split in ccmp).
UNSTACKED = [
    ("ḖḔṒṐṌṸ", "side by side, except in semibold italic", "2026-12-24"),
    ("ṎṺȬǠȰ", "one accent between the parts of the other", "2026-12-24"),
    ("ǗǙǛḮ", "nested between the dots", "2026-12-24"),
    ("ǘǜḯ", "nested between the dots", "2026-12-30"),   # had been kept on 2026-12-27; ǚ, split with them, was above the dots
]
