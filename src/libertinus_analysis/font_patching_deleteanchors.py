# font_patching_deleteanchors.py
"""
Anchor-deletion stage of the Libertinus patching pipeline.

Deletes designer-set base anchors, so that later stages can set them again
(stage 6 with the anchor-model candidate, stage 7 with a curated anchor,
stages 8 and 9 by inheritance). Two sources:

    - DELETE in data/anchor_deletions.py: always deleted. Each entry records
      the designer's coordinates; if the font has no such anchor, or has it
      elsewhere, this raises, so that an upstream change is reviewed rather
      than deleted unseen;
    - the anchor audit's "bad" verdicts (data/fontanchors_audit/<font_key>.py,
      written by run_anchor_audit.py), only if use_audit is true; KEEP in
      data/anchor_deletions.py then saves an anchor from them (also checked).

Behavior:
    - The BaseRecord itself is kept; only the anchor is set to None.
"""

# ------------------------------------------------------------
# Loaders for the audit record and the deletion list
# ------------------------------------------------------------

def load_anchor_audit(font_key: str):
    """
    Dynamically import data.fontanchors_audit.<font_key>
    and return its `audit` dict.
    """
    module_name = f"data.fontanchors_audit.{font_key}"
    mod = __import__(module_name, fromlist=["audit"])
    return mod.audit


def _flatten(table):
    return {(glyph, cls): (tuple(xy), reason)
            for glyph, classes in table.items() for cls, (xy, reason) in classes.items()}


def load_deletions(font_key: str):
    """{(glyph_name, classIndex): ((x, y), reason)} for the anchors stage 1 deletes in this style."""
    mod = __import__("data.anchor_deletions", fromlist=["DELETE"])
    return _flatten(mod.DELETE.get(font_key, {}))


def load_keeps(font_key: str):
    """{(glyph_name, classIndex): ((x, y), reason)} for the audit's flags dismissed in this style."""
    mod = __import__("data.anchor_deletions", fromlist=["KEEP"])
    return _flatten(mod.KEEP.get(font_key, {}))

# ------------------------------------------------------------
# Which anchors to delete
# ------------------------------------------------------------

def anchors_to_delete(font_key: str, use_audit: bool = True):
    """
    Return {(glyph_name, classIndex)} for the anchors to delete: those in
    DELETE, and (if use_audit) those audited as bad and not in KEEP.
    """
    listed = load_deletions(font_key)
    keeps = load_keeps(font_key)
    overlap = set(listed) & set(keeps)
    if overlap:
        raise ValueError(f"[{font_key}] in both DELETE and KEEP: {sorted(overlap)}")

    doomed = set()
    if use_audit:
        audit = load_anchor_audit(font_key)
        for glyph_name, class_map in audit.items():
            for classIndex, record in class_map.items():
                if record["verdict"] == "bad":
                    doomed.add((glyph_name, classIndex))
    doomed -= set(keeps)
    doomed |= set(listed)
    return doomed

# ------------------------------------------------------------
# Main entry point
# ------------------------------------------------------------

def delete_bad_anchors(ttfont, font_key, lookup_index, use_audit=True, extra=frozenset()):
    """
    Delete the listed (and, with use_audit, the audited bad) base anchors from
    the MarkToBase lookup, and the (glyph_name, classIndex) anchors in extra.
    Raises ValueError if an anchor in DELETE or KEEP is missing or not at its
    recorded coordinates.

    Returns the list of (glyph_name, classIndex, (x, y)) actually deleted.
    """
    listed = load_deletions(font_key)
    recorded = {**load_keeps(font_key), **listed}
    doomed = anchors_to_delete(font_key, use_audit) | set(extra)

    gpos = ttfont["GPOS"].table
    lookup = gpos.LookupList.Lookup[lookup_index]

    deleted, seen, moved = [], set(), []
    for sub in lookup.SubTable:
        if sub.LookupType != 4:
            continue  # only MarkToBase

        for glyph_name, baserec in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
            for classIndex, anchor in enumerate(baserec.BaseAnchor):
                key = (glyph_name, classIndex)
                if anchor is None:
                    continue
                xy = (anchor.XCoordinate, anchor.YCoordinate)
                if key in recorded:
                    seen.add(key)
                    if xy != recorded[key][0]:
                        moved.append(f"{glyph_name}:{classIndex} recorded {recorded[key][0]}, font {xy}")
                if key not in doomed:
                    continue
                deleted.append((glyph_name, classIndex, xy))
                baserec.BaseAnchor[classIndex] = None

    missing = sorted(set(recorded) - seen)
    if moved or missing:
        raise ValueError(
            f"[{font_key}] data/anchor_deletions.py does not match the font; review these entries: "
            + "; ".join(moved + [f"{g}:{c} recorded {recorded[(g, c)][0]}, font has none" for g, c in missing]))

    source = "list and audit" if use_audit else "list only"
    print(f"[{font_key}] deleted {len(deleted)} designer anchors ({len(doomed)} to delete; {source})")
    return deleted
