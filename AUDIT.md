# Audit of the patch pipeline, 2026-12-31

Report only: no other project file was changed. It covers commit `1deb816`. All rebuilding and experiments were done in a copy outside the repository.

**Status:** findings 1 to 5 and 7 were settled the same day, after this report; their text below describes the state before. On 7 the deletion stays and its reason was corrected: the anchor is regular's ɜ, copied, and coincides with the candidate by accident. Of finding 5, italic Ƣ below stays curated: the anchor that would have replaced it is regular's, copied, and the model gives another place. Finding 8 was settled too, except that `copied_anchors.tex` and `precomposed_existing.tex` stay: live scripts write them. Finding 10 is settled too (`git gc`, test fonts). Of finding 6, each anchor was tested alone and 16 of the 34 were dropped, 18 kept (`tex/curated_trim_test_sheet.pdf`). Finding 9 is open.

Four questions: do the docs match the code; are the lists that must stay in step in step; which data entries have no effect; what code is dead or duplicated.

## Result

The fonts are sound. No finding is an error in a patched font.

- **The committed fonts are what the committed code builds.** A full rebuild gives the same four fonts, table by table, except `head` (timestamp and checksum), and the same provenance files and mark zone figures.
- **The lists are in step** in all four styles (section 2).
- **The precomposed accents agree with the anchors.** Of 497 precomposed Latin letters per style, the only ones more than 3 units off are recorded exceptions, letters with two accents, and semibold italic Ử (4 off: moves under 4 are left out by rule).

What needs work is around the fonts: a check that misses some tables, scripts that can overwrite their own record, some out-of-date statements, and entries that no longer do anything.

## Findings, most important first

| # | Finding | Kind | Suggested action |
|---|---|---|---|
| 1 | `run_patch_font.py --check` does not look at the newer accent tables | gap in a check | extend it |
| 2 | 37 scripts marked "do not run it again" have nothing that stops them | risk of losing a record | add a guard |
| 3 | Statements in the docs that are no longer true | docs | correct (list below) |
| 4 | Accent entries fully overridden by later ones | no effect | remove |
| 5 | 19 curated anchors that the stages reproduce within 2 units | no effect | remove, by your own rule |
| 6 | 34 more curated anchors reproduced within 3 to 10 units | your decision | review |
| 7 | One deletion whose reason is wrong (semibold italic ɜ) | data | remove the entry |
| 8 | Dead code and leftover files | cleanup | remove or keep as record |
| 9 | Repeated code | cleanup | low priority |
| 10 | Size of the repository | housekeeping | `git gc` (test fonts: done 2026-12-31) |

### 1. The data check misses the newer tables

`patch_data_check.py` reads `PLACE`, `SHIFT`, `SHIFT_AS`, `LEVEL`, `FOOT`, `TOP` and `NESTED_DOT`. It does not read any `BESIDE_*` table, `JOINED`, `GRAVE_BY_SEMIBOLD`, `HORNED_DRAWING`, `NESTED_ACUTE` or `SHIFT_UNFOUND`. It also passes over the curated mark anchors.

*Verified:* with five deliberately wrong entries, one in each of five of these tables, the check reported nothing. Such entries would surface only during the build, or not at all.

The order of `BESIDE_AS` matters too (a letter used as a model must come before the letters that go by it), and nothing checks that.

### 2. "Do not run it again" is only a comment

`SCRIPTS.md` marks 37 sheet scripts as records that must not be run again, because they would compare the patch with itself. None of them, nor the module each one calls, has a guard. Running one rewrites its test sheet, and in many cases its test fonts. Git would have the old files, if the damage is noticed.

*Verified:* by searching each script and its module for an exit; the scripts were not run.

### 3. Statements that are no longer true

| Where | It says | Now |
|---|---|---|
| `PATCH-PIPELINE.md`, stage 4 and "Mark anchors" (last item) | curated `.cap` anchors: one in regular and italic, two in each semibold style; semibold's `dieresis.cap` is one | regular 3 (diaeresis, hook, dot), italic 3 (circumflex, hook, dot), semibold 2 (hook, dot), semibold italic 2 (hook, dot). `CAPITAL-ALTERNATES.md` has semibold right |
| `PATCH-PIPELINE.md`, stage 7c | closed letters, with a above only in the italics | since 2026-12-30 also roman a above, s below, n u above, and roman v y above. `CLAUDE.md` has them |
| `PATCH-PIPELINE.md`, stage 3c | `TOUCHING` raises regular Ẳ Ẵ, italic Ẩ Ố, semibold italic ố | only regular Ẳ still shows it (finding 4) |
| `PATCH-PIPELINE.md`, stage 12 | 32, 67, 176 and 405 glyphs hinted | 451, 540, 629 and 695 |
| `PATCH-PIPELINE.md`, "Report tables" | list of provenance owners | `attached` is missing. The comment in `font_patching.py` lacks `corner` and `above_right` |
| `PATCH-PIPELINE.md`, "Report tables", and `CLAUDE.md`, "Data flow" | `combo_matrix.py` produces the base x mark grids | `run_print_combo_matrix.py` does, with both modules (corrected: this row first said that `combo_matrix.py` is unused) |
| `ANCHOR-HEURISTICS.md`, section 5 | the marks tables use `get_mark_anchor_candidate` | nothing calls it; the tables show no mark candidate |
| `ANCHOR-HEURISTICS.md`, "Rounded letters" | list of closed letters | s below is missing |
| `CAPITAL-ALTERNATES.md`, table of who set each A–Z anchor | dated 2026-12-29 | 24 entries differ, e.g. regular K M N above are now candidates. `LATIN-ANCHORS.md` is generated and current; a pointer to it could replace the table |

`font_patching_addglyphs`, `_anchors`, `_checkdeletions` and `_gsub` are not named in `PATCH-PIPELINE.md`, though what they do is described. `SCRIPTS.md` has every `run_*` script.

*Verified:* against the code, the data files, the rebuild log and the provenance files. Every code name and path in backticks in the main docs was also searched for; nothing else of importance was missing.

### 4. Accent entries that later entries override

In `data/precomposed_redraw.py`, unless noted:

- `BESIDE_AS`, italic: Ấ (`JOINED` already places it by Ế) and ổ (already where ể puts it).
- `NESTED_DOT`, italic Ṧ ṧ: `BESIDE_OVER` puts the dot on the axis afterwards.
- `GRAVE_BY_SEMIBOLD`: ề ồ, which `BESIDE_AS` then sets by ầ. Ầ Ề Ồ ầ are still needed.
- `TOUCHING` in `font_patching_capaccents.py`: regular Ẵ, italic Ẩ Ố, semibold italic ố.

*Verified:* removed all together, with the anchors of finding 5, and the whole patch run. No glyph outline changed in any style.

### 5. Curated anchors that the stages reproduce within 2 units

The rule in `CLAUDE.md` is that such an anchor leaves the file.

| Style | Anchors |
|---|---|
| regular | Ʃ below, Ƶ above, ȷ above, ʎ below |
| italic | Ƣ above and below, ȷ above, ɭ above, ʎ below, ʑ above, ʓ below |
| semibold | Ƣ above, ʎ below, ʓ below |
| semibold italic | Ƣ above, ȷ above, ʍ below, ʓ above and below |

*Verified:* removed all together with finding 4. Regular is then identical in every table but `head`. In the other styles only eight of these same anchors move, by 1 or 2 units, and no other anchor moves. No new `DELETE` entry is needed.

ʓ below differs by 2 in three styles in the same way, so its value may be deliberate.

### 6. Curated anchors reproduced within 3 to 10 units

Your rule says "about 10", so these are candidates, not errors. Several look like choices by eye.

- **Regular:** A above; f r below; į above; Ʃ above; ʳ ʷ ʸ ᵐ ᵖ above.
- **Italic:** ɨ above; ʉ above and below.
- **Semibold:** V below; Ʃ above and below; Ƶ above and below; ɟ below; ɨ above; ɮ below; ɶ above and below; ʀ above; ʓ above.
- **Semibold italic:** æ ŋ ƈ above; Ƣ ɜ below; ɭ ʀ ʑ ʒ above.

*Verified less strictly than finding 5:* every curated base anchor was removed at once, so each one should be tested alone before it goes.

### 7. A deletion with a wrong reason

`DELETE`, semibold italic ɜ above, (194, 645), "off the letter's centre": stage 6 puts the candidate at exactly (194, 645). The designer's anchor was right by the model.

One entry in regular still has the reason `UNREVIEWED`: c below. The rounded letter rule sets it in any case.

### 8. Dead code and leftover files

- **Modules nothing uses:** `font_patching_legacy.py`, `legacy-geometry.py`, `implied_cap_marks_fontforge.py`. (Corrected: `combo_matrix.py` was listed here by mistake; `run_print_combo_matrix.py` uses it.)
- **Data nothing uses:** `data/vertical_data.py`, `data/legacy-fontdata/`, `data/fontsemantics/`.
- **Functions nothing calls:**
  - `fontmetrics_helpers.py`: `get_outline_center_and_width`, `get_bbox_mid_x`, `get_mark_anchor_candidate`
  - `font_patching_accents.py`: `changes_from_released`
  - `derived_anchors_report.py`: `make_derived_anchors_tables`
  - `anchor_copy_analysis.py`: `analyze_union_all_styles`
  - `anchor_audit.py`: `audit_placement`
  - `fontmetrics_report.py`: `extract_anchor_xy`
  - `fontmetrics_loader.py`: `get_glyph`
  - `precomposed_redraw_report.py`: `_tex_number`
  - `missing_glyphs.py`: 12 functions, 9 of them draft recipes (such as `draft_y_loop_v1`), and 8 constants
- **Unused imports** in about 25 files.
- **Tracked files nothing refers to:** `anchor_analysis.txt`, `log_precomposed.txt`, and `src/libertinus_analysis.egg-info/`, which `.gitignore` lists but git still tracks.
- **Generated fragments no `.tex` file inputs:** `copied_anchors.tex` and `precomposed_existing.tex` (both also out of date), and `small_capital.tex`.

*Verified:* by following imports from every `run_*` script and counting each name in all the Python files. A name built at run time would be missed.

### 9. Repeated code

- `implied_anchors.py` and `implied_cap_marks.py` share three identical functions.
- `missing_glyphs.py` has four helper functions written out twice.
- `_moments`, `_rect`, `_recording`, `_sample`, `_signed` and `fam_files` are each copied between two or three modules.
- "Split a letter into its first and second accent" exists in three versions (`_two` in `font_patching_besideaccents.py` and `font_patching_gravecircumflex.py`, `_split` in `font_patching_joinedaccents.py`), and "raise until the gap is wide enough" is a loop written out at least six times. If one thing is simplified in the patch, this is the best candidate.

The four `ccmp.fea` files differ only in comments, order and which comment block lists a capital. The class lists hold the same letters, so one shared file might do. That was not tested.

### 10. Size

- `.git` is 697 MB, of which 667 MB is loose objects; the packed part is 28 MB. `git gc` should shrink it a good deal and changes no history.
- Done 2026-12-31: the test fonts of closed sheets are deleted from `fonts/` (79 sets, 294 files, 107 MB; still in git history). Four sets stay, for two sheets still in use: `draft`, `draft-merged`, `patch-cand`, `patch-nocur`. The rule is in `CLAUDE.md`, "Test fonts".

## 2. Lists checked and found in step

- `@capitals` with `BASE_CAP`, and `@ascenders` with `BASE_ASCENDER`. The 63 precomposed capitals that only `@capitals` has are intended.
- `@accented_capitals` and `@accented_ascenders` with `capital_letters()` and `ascender_letters()` in `font_patching_stacking.py`.
- `@ascenders_dot` with the dot lookup: no letter in both, no ascender in neither.
- Every Latin capital with an above anchor is in one of the capital classes, and no glyph named in the main classes is missing from a font.
- Every letter of `BASE_LATIN` and `BASE_IPA` that takes marks has an anchor above and below.
- `ANCHOR-HEURISTICS.md`, section 2, with the tables in `fontmetrics_helpers.py`.
- `LATIN-ANCHORS.md`, `DERIVED-LETTERS.md`, `COMBO-COUNTS.md`, the anchor audit files and the report's tables: regenerated, no difference.

## Probably deliberate; no action suggested

- **72 deletions in `DELETE` that change nothing,** because a later stage sets the anchor anyway. Most give that as their reason (`STEM_AXIS`, `INHERITED`); the others record a defect. They also guard against a change upstream.
- **`SHIFT`, `FOOT` and `TOP` entries with a move of 0** in some styles. They hold the decision for every style, and `SHIFT` is checked again on the finished font.
- **Letters not on their anchors:** À Ȁ ì (`SHIFT_AS`), è ò Ṥ ṥ Ṧ ṧ (`LEFT`), Ů (`LEVEL`), and Å and ģ, which are drawn differently.
- **ɠ ʠ** are in the dot lookup but not in `@ascenders`: they have a hook, not an ascender.
- **ð θ ʃ ʄ ʆ ɖ ſ ẜ ẝ** are in `@ascenders`, though in some styles their above anchor is not at 885 or 890.
- **Unused draft recipes** in `missing_glyphs.py`, if they are kept as a record of rejected drawings.

## Not covered

- How anything looks: spacing, weight, or whether a decision was right.
- Kerning values, hint quality, Greek, Cyrillic and Hebrew.
- The older test sheets, whether their claims still hold, and the dates and measurements in `ANCHOR-MODEL-HISTORY.md` and `TODO-ARCHIVE.md`.
- `PATCH-PIPELINE.md` was read in full, but only the claims that could be tested by a script or a direct look at the code were checked, not every measurement in it.
