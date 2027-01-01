# font_patching.py — patch a font
"""
Top-level orchestration for patching Libertinus fonts.

This module is designed to be called from a wrapper script such as:
    from libertinus_analysis.font_patching import patch_font
    patch_font("regular")

Stages, in order (each is its own module):

     1. clean up the lookup:
        merge semibold top_punkt      font_patching_mergeclasses
        delete bad anchors            font_patching_deleteanchors
     2. add glyphs (CGJ)              font_patching_addglyphs
        fix outlines                  font_patching_redraw, _drafts,
                                      _dotoutlines, _rings
     3. add missing marks             font_patching_addmarks
        heavier capital accents (3c)  font_patching_capaccents
     4. capital-mark anchors          font_patching_capmarks
        mark-axis rule                font_patching_markaxis
     5. normalize designer anchor y   font_patching_normalizeanchors
     6. heuristic anchors             font_patching_heuristicanchors
     7. human-curated anchors         font_patching_anchors
        stem-axis rule (7b)           font_patching_stemaxis
        letter rules (7b2)            font_patching_letterrules
        rounded letter rule (7c)      font_patching_roundedletters
     8. derived-letter inheritance    font_patching_derivedanchors
     9. precomposed inheritance       font_patching_precomposed_anchors
        accents of precomposed (9-)   font_patching_accents, _horns
        stacking anchors (9a)         font_patching_stacking
        hooks and overlays (9a2)      font_patching_attached
        dot lookup (9b)               font_patching_dotanchors
        space after overhangs (9c)    font_patching_overhang
        mark-to-mark (9d)             font_patching_marktomark
        Latin kerning (9e)            font_patching_kerning, _horns
        double grave after f (9e2)    font_patching_gravekern
        small-cap kerning (9f)        font_patching_smallcaps
        accented small capitals (9g)  font_patching_smallcapaccents
    10. GSUB ccmp                     font_patching_gsub
    11. sort mark-to-base coverage   font_patching_sortcoverage
        check the accents of 9-       font_patching_accents
    12. hint the glyphs without hints  font_hinting
    13. save

Glyphs come first, because every later stage may give them anchors. The
scripted anchor stages (4-6) come before the human-curated anchors, so that
a curated anchor always overrules a scripted one. Derived letters (a base
letter plus a bar, hook, tail...) inherit after the curated anchors, so that
they inherit their base letter's final anchor, but never over a curated
anchor of their own. Precomposed glyphs inherit last of the anchor stages, so
that they inherit the final anchors of their bases. GSUB is rebuilt at the end, when every glyph it names exists. The
mark-to-base coverage is sorted last, because every anchor stage appends to it.
The check of the accents shapes with the finished font, so it follows both.

Stage 6 gives each Latin and IPA base that still lacks an above or below
anchor the anchor model's candidate (get_anchor_candidate, see
ANCHOR-HEURISTICS.md). It only fills gaps: designer anchors are moved only by
stage 5, and curated anchors (stage 7) overrule its candidates.
"""

import json
from pathlib import Path

from .font_context import FONTS
from .font_patching_addglyphs import add_custom_glyphs
from .font_patching_drafts import add_draft_glyphs
from .font_patching_dotoutlines import patch_dot_outlines
from .font_patching_dotless import add_dotless_glyphs, copy_dotless_anchors
from .font_patching_addmarks import add_cap_dot, add_cap_tilde, add_missing_marks
from .font_patching_redraw import redraw_glyphs, comma_below_d, move_u_horn, round_counter_corners, round_d_serifs, trim_eogonek
from .font_patching_sourceerrors import fix_source_errors
from .font_patching_rings import patch_rings
from .font_patching_anchors import load_human_anchors, patch_anchors_human
from .font_patching_capaccents import patch_capital_accents, raise_touching_accents
from .font_patching_capmarks import patch_cap_mark_anchors
from .font_patching_markaxis import patch_mark_axis
from .font_patching_checkdeletions import check_deletions
from .font_patching_deleteanchors import anchors_to_delete, delete_bad_anchors
from .font_patching_derivedanchors import patch_derived_anchors
from .font_patching_dotanchors import patch_dot_lookup
from .font_patching_gsub import patch_gsub_ccmp
from .font_patching_glyphclasses import fix_glyph_classes
from .font_patching_heuristicanchors import patch_anchors_heuristic
from .font_patching_stemaxis import patch_stem_axis
from .font_patching_letterrules import patch_letter_rules
from .font_patching_roundedletters import patch_rounded_letters
from .font_patching_corneranchors import patch_corner_anchors
from .font_patching_aboveright import patch_above_right
from .font_patching_attached import patch_attached
from .font_patching_overhang import patch_overhang
from .font_patching_marktomark import patch_mark_to_mark
from .font_patching_horns import caron_kerning
from .font_patching_kerning import patch_kerning
from .font_patching_gravekern import patch_grave_kerning
from .font_patching_smallcaps import patch_small_caps
from .font_patching_smallcapaccents import patch_small_cap_accents
from .font_patching_nestedcaron import add_nested_k_caron
from .font_patching_widths import patch_widths
from .slant import normalize_slant
from .font_patching_semibold_marks import patch_semibold_marks, patch_tildes, patch_twin_weights
from .font_patching_mergeclasses import merge_anchor_classes
from .font_patching_normalizeanchors import normalize_anchor_y
from .font_patching_precomposed_anchors import patch_precomposed_anchors
from .font_patching_stacking import patch_stacking_anchors
from .font_patching_sortcoverage import sort_mark_to_base_coverage
from .font_patching_accents import check_accents, patch_accents
from .font_patching_gravecircumflex import patch_circumflex_graves
from .font_patching_joinedaccents import patch_joined_accents
from .font_patching_besideaccents import patch_beside_accents
from .font_hinting import fix_hints, hint_new_glyphs
from .font_naming import save_renamed
from .font_source import get_source, open_original

# Stage 1 always deletes the anchors in DELETE in data/anchor_deletions.py.
# The audit's own "bad" verdicts are also deleted only if DELETE_BAD_ANCHORS
# is true. It is off because the audit's list is not limited to Latin and
# IPA, and stage 6 replaces nothing outside them. KEEP in the same file
# dismisses the audit's verdicts.
DELETE_BAD_ANCHORS = False

# The owner of every base anchor in the patched font, per style, written on every
# patch run to data/anchor_provenance/{style}.json as {glyph: {class: owner}}.
# The owner is the last stage that set the anchor:
#   designer     the original font's anchor (after stage 1's merge and deletions), unchanged
#   normalized   the designer's anchor, moved by stage 5 (Y snapped or moved to the capital reference)
#   heuristic    stage 6's candidate
#   curated      stage 7 (data/fontanchors_human/{style}.py), even where it equals the anchor before it
#   stem         stage 7b, the stem-axis rule
#   rule         stage 7b2, a letter rule (counter apex, stem, between the stems, foot, ink, advance), even where it equals the anchor before it
#   rounded      stage 7c, the rounded letter rule (X), even where it equals the anchor before it
#   corner       stage 7d, for U+031A (no audible release)
#   above_right  stage 7e, for U+0315 and U+0358
#   derived      stage 8, inherited by a derived letter
#   precomposed  stage 9, inherited by a precomposed letter
#   stacking     stage 9a, for a second above mark on a precomposed letter
#   attached     stage 9a2, for the ogonek and hooks, the cedilla and the overlays
# The fontmetrics tables of the report read it.
PROVENANCE_DIR = Path(__file__).resolve().parents[2] / "data" / "anchor_provenance"


def _base_anchors(ttfont, lookup_index):
    """{(glyph name, class): (x, y)} of every base anchor in the mark-to-base lookup."""
    found = {}
    lookup = ttfont["GPOS"].table.LookupList.Lookup[lookup_index]
    for sub in lookup.SubTable:
        if sub.LookupType == 9:
            sub = sub.ExtSubTable
        if sub.LookupType != 4:
            continue
        for glyph, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
            for cls, anchor in enumerate(record.BaseAnchor):
                if anchor is not None:
                    found[(glyph, cls)] = (anchor.XCoordinate, anchor.YCoordinate)
    return found


def _curated_bases(font_key, cmap):
    """{(glyph name, class)} of the curated base anchors of stage 7."""
    human = load_human_anchors(font_key)
    keys = set()
    for cp, classes in human.get("bases", {}).items():
        if cp in cmap:
            keys.update((cmap[cp], int(c)) for c in classes)
    for glyph, classes in human.get("bases_by_name", {}).items():
        keys.update((glyph, int(c)) for c in classes)
    return keys


def _owners(snapshots, set_by):
    """
    {glyph: {class: owner}} from base-anchor snapshots [(owner, {(glyph, class): xy}), ...],
    the first taken after stage 1 and one after each anchor stage: an anchor is owned by
    the last stage that changed it, or that set it even to the value it had, where
    set_by[stage] lists what the stage set (curated anchors; stage 8's inherited ones).
    """
    owner = {key: snapshots[0][0] for key in snapshots[0][1]}
    for (_, before), (name, after) in zip(snapshots, snapshots[1:]):
        for key, xy in after.items():
            if before.get(key) != xy or key in set_by.get(name, ()):
                owner[key] = name
    result = {}
    for (glyph, cls), name in sorted(owner.items()):
        result.setdefault(glyph, {})[str(cls)] = name
    return result

def patch_font(font_key: str, output_path=None, extra_deletions=frozenset(), mark_weight=None, twin_weights=True, capital_accents=True) -> None:
    """
    Patch a Libertinus font in multiple stages.

    output_path replaces the default *-patch.otf. extra_deletions is a set of
    (glyph name, class) anchors for stage 1 to delete as well; the anchor
    review uses both to build the candidate fonts. mark_weight replaces
    the weights of stage 3b (for run_semibold_marks_sheet.py). twin_weights=False leaves out what stage 3b
    does since 2026-12-28 (for run_mark_weight_sheet.py), capital_accents=False stage 3c
    (for run_capital_accents_sheet.py).
    """

    meta = FONTS[font_key]
    input_path = meta["path"]
    lookup_index = meta["lookup_index"]

    if output_path is None:
        output_path = input_path.with_name(f"{input_path.stem}-patch{input_path.suffix}")

    # The released OTF, or the same font built from its SFD (font_source.py).
    ttfont = open_original(font_key)
    print(f"[{font_key}] source: {get_source()}")

    # ------------------------------------------------------------
    # 1. Clean up the lookup
    #    Merge semibold's second above class (top_punkt) into above,
    #    before any stage copies or sets a mark anchor.
    #    Fix GDEF glyph classes (font_patching_glyphclasses.py).
    #    Delete bad anchors: DELETE in data/anchor_deletions.py, and the audit's
    #    bad verdicts if DELETE_BAD_ANCHORS (see above). Stages 6-8
    #    refill them.
    # ------------------------------------------------------------
    for line in merge_anchor_classes(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")
    # GDEF: marks the release classes as bases (semibold italic caron.cap).
    for line in fix_glyph_classes(ttfont, font_key):
        print(f"[{font_key}] {line}")

    before_deletion = _base_anchors(ttfont, lookup_index)
    deleted = set()
    for glyph_name, classIndex, xy in delete_bad_anchors(
        ttfont, font_key, lookup_index, use_audit=DELETE_BAD_ANCHORS, extra=extra_deletions
    ):
        deleted.add((glyph_name, classIndex))
        print(f"[{font_key}] {glyph_name}: deleted anchor class {classIndex} {xy}")
    snapshots = [("designer", _base_anchors(ttfont, lookup_index))]

    # ------------------------------------------------------------
    # 2. Add glyphs (spacing base glyph, combining grapheme joiner);
    #    outline fixes (semibold ɭ, ʅ, italic ɍ, dots, semibold rings)
    # ------------------------------------------------------------
    add_custom_glyphs(ttfont, font_key)
    for line in redraw_glyphs(ttfont, font_key):
        print(f"[{font_key}] {line}")
    # Specks, semibold ƌ, the dots of semibold j and of ʝ, the advance of dotaccent.cap (font_patching_sourceerrors.py)
    for line in fix_source_errors(ttfont, font_key):
        print(f"[{font_key}] {line}")
    # The approved drafts of the letters the style lacks (data/draft_glyphs,
    # written by run_missing_glyphs_sheet.py), before the anchor stages.
    for line in add_draft_glyphs(ttfont, font_key):
        print(f"[{font_key}] {line}")
    # The counter of P and R (capital and small) in the semibold styles
    for line in (line for stage in (round_counter_corners, round_d_serifs, trim_eogonek, comma_below_d, move_u_horn) for line in stage(ttfont, font_key)):
        print(f"[{font_key}] {line}")
    # Semibold italic small capitals H I K U Þ Ŋ at the slant of the others (slant.py)
    if slanted := normalize_slant(ttfont, font_key):
        print(f"[{font_key}] slant of the small capitals: {', '.join(slanted)}")
    # Dot outlines: U+0323 and the dot of ṃ take the precomposed letters' dot
    # (U+02D9), U+0324 the diaeresis of U+0308 / ṳ; italic ỵ's dot moves right.
    for line in patch_dot_outlines(ttfont, font_key):
        print(f"[{font_key}] {line}")
    # Dotless forms of the precomposed soft-dotted letters ị ḭ į ʝ, for ccmp's
    # dot removal before an above mark (the dotted glyph without its dot).
    for line in add_dotless_glyphs(ttfont, font_key):
        print(f"[{font_key}] {line}")
    # Heavier rings in the semibold styles (1.25 / 1.20 x the light style's stroke).
    for line in patch_rings(ttfont, font_key):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 2b. Advance widths, semibold styles: W; semibold italic's
    #     accented letters (font_patching_widths.py). Before the anchor
    #     stages: the italic candidates use the advance width.
    # ------------------------------------------------------------
    for line in patch_widths(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 3. Add missing marks, with mark anchors
    #    dotaccent.cap in the italic styles; tildecomb.cap; the combining marks
    #    that semibold and semibold italic lack.
    # ------------------------------------------------------------
    # Semibold italic's combining tildes first: stage 3 copies them (stage 3b's module).
    for line in patch_tildes(ttfont, font_key) if twin_weights else []:
        print(f"[{font_key}] {line}")
    for line in (add_cap_dot(ttfont, font_key) + add_cap_tilde(ttfont, font_key)
                 + add_missing_marks(ttfont, font_key)):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 3b. Regular: U+032D is U+0302. Semibold styles: heavier combining commas, and U+031A redrawn
    #     from the light style; then the marks as heavy as their twins
    #     (tie bar, U+032C ...), and the commas of ș ț ... (font_patching_semibold_marks.py)
    # ------------------------------------------------------------
    for line in patch_semibold_marks(ttfont, font_key, mark_weight) + (
            patch_twin_weights(ttfont, font_key) if twin_weights else []):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 3c. Semibold styles: heavier capital accents, in semibold italic
    #     at the design slant (font_patching_capaccents.py). Before
    #     stage 4, which places the .cap marks by the capitals. Every
    #     style: the upper accent of Ẳ Ẵ Ẩ Ố ố where the two touched.
    # ------------------------------------------------------------
    for line in (patch_capital_accents(ttfont, font_key) if capital_accents else []) + raise_touching_accents(ttfont, font_key):
        print(f"[{font_key}] {line}")

    # Refresh cmap after glyph additions
    cmap = ttfont.getBestCmap()
    cmap_reverse = {g: u for u, g in cmap.items()}

    # ------------------------------------------------------------
    # 4. Capital-mark anchors, from the precomposed capitals;
    #    then the mark-axis rule: symmetric above marks with
    #    k != K get their anchor X on their own axis
    # ------------------------------------------------------------
    for line in patch_cap_mark_anchors(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")
    for line in patch_mark_axis(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 5. Normalize designer-set anchor Y values
    #    Semibold's capitals move to the capital reference (stage 4
    #    has already moved the .cap mark anchors to match). Anchors
    #    within 5 of a Y reference snap to it; others are reported.
    # ------------------------------------------------------------
    for line in normalize_anchor_y(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")
    snapshots.append(("normalized", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 6. Heuristic anchors: the anchor-model candidate for each
    #    Latin/IPA base still lacking an above or below anchor
    # ------------------------------------------------------------
    for line in patch_anchors_heuristic(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")
    snapshots.append(("heuristic", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 7. Patch anchors using human-curated data
    #    Overrules every scripted anchor above.
    # ------------------------------------------------------------
    patch_anchors_human(
        ttfont=ttfont,
        font_key=font_key,
        lookup_index=lookup_index,
        cmap=cmap,
        cmap_reverse=cmap_reverse,
    )
    snapshots.append(("curated", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 7b. Stem-axis rule: i ı j ȷ l get their anchor X on the axis
    #     of their stem, over designer and curated anchors alike
    # ------------------------------------------------------------
    for line in patch_stem_axis(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")
    snapshots.append(("stem", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 7b2. Letter rules: the above and below anchors, X and Y, of
    #      letters whose place a feature of the outline gives (counter
    #      apex, stem, between the stems, foot, ink, advance)
    # ------------------------------------------------------------
    rule_set = set()
    for line in patch_letter_rules(ttfont, font_key, lookup_index, touched=rule_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("rule", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 7c. Rounded letter rule: o b d p q ɑ ꭤ ɒ (ink centroid) and
    #     c e ɔ ə ǝ ɘ (halfway rule) get their anchor X from it,
    #     over designer and curated anchors alike
    # ------------------------------------------------------------
    rounded_set = set()
    for line in patch_rounded_letters(ttfont, font_key, lookup_index, touched=rounded_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("rounded", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 7d. No audible release U+031A (left angle above): placed after
    #     the letter like the release marks, on the stops and m n ŋ
    #     only; its outline is moved, the designer's other anchors of
    #     its class are deleted, and semibold gets the class
    #     (font_patching_corneranchors.py)
    # ------------------------------------------------------------
    corner_set = set()
    for line in patch_corner_anchors(ttfont, font_key, lookup_index, touched=corner_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("corner", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 7e. Above-right anchors: the comma above right U+0315 on the
    #     consonants, the dot above right U+0358 on O o and their
    #     accented forms (font_patching_aboveright.py)
    # ------------------------------------------------------------
    above_right_set = set()
    for line in patch_above_right(ttfont, font_key, lookup_index, touched=above_right_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("above_right", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 8. Derived letters inherit their base letter's anchor, plus the
    #    outline shift (data/derived_letters.py)
    # ------------------------------------------------------------
    derived_set = set()
    for line in patch_derived_anchors(ttfont, font_key, lookup_index, touched=derived_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("derived", _base_anchors(ttfont, lookup_index)))

    # 8b. The rounded letter rule on the italic letters built on b and d,
    #     which stage 8 cannot fit there: X at the Y stage 8 gave them
    for line in patch_rounded_letters(ttfont, font_key, lookup_index, touched=rounded_set, derived=True):
        print(f"[{font_key}] {line}")
    snapshots.append(("rounded", _base_anchors(ttfont, lookup_index)))

    # ------------------------------------------------------------
    # 9. Patch precomposed anchors
    # ------------------------------------------------------------
    report_above = patch_precomposed_anchors(ttfont, font_key, 0, lookup_index)
    report_below = patch_precomposed_anchors(ttfont, font_key, 2, lookup_index)

    for line in report_above + report_below:
        print(f"[{font_key}] {line}")

    snapshots.append(("precomposed", _base_anchors(ttfont, lookup_index)))

    # 9-. Accents of precomposed letters (font_patching_accents.py; PLACE,
    #     SHIFT, FOOT and LEVEL in data/precomposed_redraw.py): set where the
    #     patched anchors put them, moved sideways only, or level with
    #     another letter's; before the stages that measure them
    for line in patch_accents(ttfont, font_key, lookup_index) + patch_circumflex_graves(ttfont, font_key) + patch_joined_accents(ttfont, font_key) + patch_beside_accents(ttfont, font_key):
        print(f"[{font_key}] {line}")

    # 9a. Above anchors for a second above mark on the precomposed letters
    #     that have one (č + U+0313), over the designer's
    stacking_set = set()
    for line in patch_stacking_anchors(ttfont, font_key, lookup_index, touched=stacking_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("stacking", _base_anchors(ttfont, lookup_index)))

    # 9a2. Ogonek and hooks, cedilla, tilde, bar and solidus overlays: the classes set
    #      anew on the letters they are used with (font_patching_attached.py)
    attached_set = set()
    for line in patch_attached(ttfont, font_key, lookup_index, touched=attached_set):
        print(f"[{font_key}] {line}")
    snapshots.append(("attached", _base_anchors(ttfont, lookup_index)))

    # The dotless forms of stage 2 take the dotted glyph's anchors of every
    # class but above (stage 8 gave them their above anchor, from ı / ȷ).
    for line in copy_dotless_anchors(ttfont, lookup_index):
        print(f"[{font_key}] {line}")

    PROVENANCE_DIR.mkdir(exist_ok=True)
    owners = _owners(snapshots, {"curated": _curated_bases(font_key, cmap), "rule": rule_set, "rounded": rounded_set, "corner": corner_set, "above_right": above_right_set, "derived": derived_set, "stacking": stacking_set, "attached": attached_set})
    # Every anchor stage 1 deleted must have been set again by some stage.
    for line in check_deletions(before_deletion, deleted, anchors_to_delete(font_key, DELETE_BAD_ANCHORS),
                                _base_anchors(ttfont, lookup_index), owners, _curated_bases(font_key, cmap), cmap):
        print(f"[{font_key}] {line}")

    lines = [f"{json.dumps(glyph)}: {json.dumps(classes)}" for glyph, classes in owners.items()]
    (PROVENANCE_DIR / f"{font_key}.json").write_text(
        "{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")

    # ------------------------------------------------------------
    # 9b. Dot lookup: a second mark-to-base lookup, after the main one,
    #     that puts the dot above / below of the letters in
    #     data/dot_letters.py (and their derived and precomposed letters)
    #     at the x-height / baseline reference, as the designer's ḃ ḋ ḣ ỵ.
    #     Its owners go to data/anchor_provenance/{style}_dot.json.
    # ------------------------------------------------------------
    dot_report, dot_owners = patch_dot_lookup(ttfont, font_key, lookup_index)
    for line in dot_report:
        print(f"[{font_key}] {line}")
    lines = [f"{json.dumps(glyph)}: {json.dumps(classes)}" for glyph, classes in dot_owners.items()]
    (PROVENANCE_DIR / f"{font_key}_dot.json").write_text(
        "{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")

    # ------------------------------------------------------------
    # 9c. Space after a letter whose U+0315 would run into the next
    #     glyph, and U+031A's width (font_patching_overhang.py)
    # ------------------------------------------------------------
    for line in patch_overhang(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 9d. A second above mark over a first that stays a glyph (ɔ̃́):
    #     stage 9a's rule, mark-to-mark. Its lookup must stay the last.
    #     Before it, the double acute and double grave on ã: a little higher.
    # ------------------------------------------------------------
    for line in patch_mark_to_mark(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 9e. Latin kerning (font_patching_kerning.py). It edits the kern
    #     lookup in place, so 9d's stays the last.
    # ------------------------------------------------------------
    for line in patch_kerning(ttfont, font_key):
        print(f"[{font_key}] {line}")
    #     ď ľ ť before b h k l and closing punctuation (font_patching_horns.py)
    print(f"[{font_key}] caron kerns: {caron_kerning(ttfont)}")

    # ------------------------------------------------------------
    # 9e2. Space between f ʃ ʄ and a letter with the double grave
    #      (font_patching_gravekern.py), over 9e's kerns. It appends a
    #      lookup to `kern`, which attaches no marks.
    # ------------------------------------------------------------
    for line in patch_grave_kerning(ttfont, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 9f. Small-cap kerning (font_patching_smallcaps.py), after 9e,
    #     which starts again from the source font's lookup.
    # ------------------------------------------------------------
    for line in patch_small_caps(ttfont, font_key):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 9g. Accented small capitals (font_patching_smallcapaccents.py):
    #     anchors on the small capitals, and 13 glyphs. After 9f,
    #     whose kerning the new glyphs copy; stage 10 has the rules.
    # ------------------------------------------------------------
    for line in patch_small_cap_accents(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 9h. uni01E9.nested, ǩ with the caron beside the ascender, for
    #     cv01 (font_patching_nestedcaron.py). After every stage that
    #     measures or kerns ǩ; stage 10 has the feature.
    # ------------------------------------------------------------
    for line in add_nested_k_caron(ttfont, font_key, lookup_index):
        print(f"[{font_key}] {line}")

    # ------------------------------------------------------------
    # 10. Patch GSUB using human-curated .fea file
    #    (GPOS and GDEF are kept across the rebuild)
    # ------------------------------------------------------------
    patch_gsub_ccmp(ttfont, font_key)

    # ------------------------------------------------------------
    # 11. Sort mark-to-base coverage by glyph ID
    #     (the anchor stages append glyphs out of order)
    # ------------------------------------------------------------
    for line in sort_mark_to_base_coverage(ttfont, lookup_index):
        print(f"[{font_key}] {line}")

    #     Then check that no later stage has moved the places of the
    #     accents set in stage 9- (the dot anchors could); before hinting
    # ------------------------------------------------------------
    print(f"[{font_key}] {check_accents(ttfont, font_key)}")

    # ------------------------------------------------------------
    # 12. Hint the glyphs that have no hints: those the patch added
    #     or redrew. The others keep the release's hints.
    # ------------------------------------------------------------
    #     Semibold italic small-cap B P R: one hint for serif and bowl.
    #     P and R, every style: the bowl's hint ends at H's flat top.
    ttfont, hinted = hint_new_glyphs(ttfont, lambda font: fix_hints(font, font_key))
    print(f"[{font_key}] hinted {len(hinted)} glyphs that had no hints")

    # ------------------------------------------------------------
    # 13. Save patched font
    # ------------------------------------------------------------
    save_renamed(ttfont, output_path)
    print(f"Patched font saved to {output_path}")
