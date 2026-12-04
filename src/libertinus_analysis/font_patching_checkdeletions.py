# font_patching_checkdeletions.py
"""
Check, after the last anchor stage, that what stage 1 deleted was set again.

Read-only: it looks at the designer's anchors (after stage 1's merge), the
deletions, the final anchors with their owners, and the curated anchors.

    - a deleted above/below anchor that no stage set is an error, unless the
      letter takes no marks (BASE_NO_MARK);
    - reported, not errors: how many deleted anchors each stage set, entries
      of data/anchor_deletions.py with no designer anchor to delete (stage 1
      raises on those first), deleted anchors of other
      classes left unset, and curated above/below anchors that overwrite a
      designer anchor that was not deleted.
"""

from .ipa_loader import unicode_groups

ABOVE_BELOW = (0, 2)


def _label(key, cmap_reverse):
    glyph, cls = key
    return f"{chr(cmap_reverse[glyph]) if glyph in cmap_reverse else glyph}:{cls}"


def check_deletions(before, deleted, listed, final, owners, curated, cmap):
    """
    before: {(glyph, class): xy} before the deletions; deleted: {(glyph, class)} deleted;
    listed: {(glyph, class)} in DELETE (data/anchor_deletions.py); final: {(glyph, class): xy}
    after the last anchor stage; owners: {glyph: {class: owner}}; curated: {(glyph, class)}.
    Returns report lines; raises ValueError if a listed deletion was left unset.
    """
    rev = {g: cp for cp, g in cmap.items()}
    no_mark = {cp for cp in unicode_groups["BASE_NO_MARK"]["items"]}
    names = lambda keys: " ".join(sorted(_label(k, rev) for k in keys))

    unset = {k for k in deleted if k not in final}
    expected = {k for k in unset if k[1] in ABOVE_BELOW and rev.get(k[0]) in no_mark}
    other = {k for k in unset if k[1] not in ABOVE_BELOW}
    bad = (unset - expected - other) & set(listed)

    counts = {}
    for glyph, cls in deleted - unset:
        o = owners.get(glyph, {}).get(str(cls), "?")
        counts[o] = counts.get(o, 0) + 1
    lines = [f"CHECK deleted {len(deleted)} designer anchors, set again by: "
             + ", ".join(f"{o} {n}" for o, n in sorted(counts.items()))]
    if expected:
        lines.append(f"CHECK deleted, unset on purpose (takes no marks): {names(expected)}")
    if other:
        lines.append(f"CHECK deleted, unset (classes other than above/below): {names(other)}")
    absent = {k for k in listed if k not in before}
    if absent:
        lines.append(f"CHECK marked delete, but the designer has no such anchor: {names(absent)}")
    over = {k for k in curated if k in before and k not in deleted and k[1] in ABOVE_BELOW}
    if over:
        lines.append(f"CHECK curated over a designer anchor that was not deleted ({len(over)}): {names(over)}")
    if bad:
        raise ValueError(f"deleted anchors that no stage set: {names(bad)}")
    return lines
