# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A diagnostic sandbox for combining-mark (GPOS mark-to-base) behavior in Libertinus Serif, aimed at IPA and linguistics notation. It measures the four original fonts, reports on them in a XeLaTeX PDF, and builds patched fonts (`fonts/*-patch.otf`) with corrected and added anchors. It is exploratory and unfinished; expect half-built stages.

Reference clones, all **read-only** (do not edit or commit in them):
- `../libertinus` (https://github.com/alerque/libertinus): upstream, with design docs in `documentation/` (e.g. `Design-Guidelines.md`), sources and full git history. The fonts and `.sfd` files in `fonts/` are release v7.051.
- `../langscitinus` (https://github.com/langsci/langscitinus): Language Science Press's patch of Libertinus 6.11. `fonts/LangscitinusSerif-*` are unmodified copies; update them only with `./update_langscitinus.sh`. Use its OTFs for what Langscitinus does, its SFDs for what LangSci edited (they differ).
- `../raw_texfiles` (https://github.com/langsci/raw_texfiles): TeX sources of LangSci's published books.

Comparison fonts in `fonts/` besides Libertinus: Gentium Plus, Noto Serif, Junicode Two Beta, TeX Gyre Pagella, STIX Two Text (OFL), and Brill (Brill EULA; `fonts/Brill*` is gitignored). **Brill must never be modified, patched, converted or committed**; it may only be measured in memory and subset-embedded in non-commercial, read-only PDFs, which may be distributed (detail and caveats in `README-FONTS.md`, "Font licenses"). Fonts built from Libertinus are OFL 1.1 Modified Versions: write them with `font_naming.save_renamed(ttfont, path)`, never `TTFont.save`, so that each gets its own internal family name from its file name ("Libertinus Serif Patch", …). Licenses of every font: `fonts/LICENSES.md`.

## Commands

There is no test suite and no linter. Work is driven by top-level `run_*` wrapper scripts, which are edited in place to choose inputs and then executed. **Always run them from the repo root**: several modules use paths relative to the working directory (`data/fea/...`, `data/fontmetrics/...`, `data/fontanchors_implied/...`), and `data/` is imported as a top-level package from the root.

```bash
.venv/bin/python run_patch_font.py                    # fonts/*.sfd -> fonts/*-patch.otf (the styles in parallel, about 45 s; needs .venv-psautohint), then the mark zone figures
.venv/bin/python run_patch_font.py italic semibold_italic   # only these styles; --check only checks the data files (deletions, curated anchors, accents to move), which every run does first
LIBERTINUS_SOURCE=otf .venv/bin/python run_patch_font.py   # the same, from the released OTFs instead of the SFDs
.venv/bin/python run_check_sfd_build.py               # fonts built from the SFDs vs the released OTFs; writes nothing
.venv/bin/python run_anchor_audit.py                  # bad/suspect designer anchors -> data/fontanchors_audit/{style}.py
.venv/bin/python run_print_report_fontmetrics_full.py # after a patch: fontmetrics -> tex/input/fontmetrics_*.tex
.venv/bin/python run_print_combo_matrix.py            # base x mark grids, original vs patched fonts
.venv/bin/python run_print_base_catalog.py            # after a patch: the report's "Bases" catalog
.venv/bin/python run_print_mark_catalog.py            # after a patch: the report's "Marks" catalog
.venv/bin/python run_latin_anchors_report.py          # after a patch: GENERATED blocks of LATIN-ANCHORS.md
.venv/bin/python run_count_combos.py                  # after a patch: base + mark combinations in LangSci books -> COMBO-COUNTS.md
./run_xelatex_report.sh                               # tex/libertinus-analysis.tex -> PDF
```

**`SCRIPTS.md` describes every script**, including the test sheets (`run_*_sheet.py`, one per design decision; most need the patched fonts, and their PDF is built with `cd tex && xelatex <name>.tex`). Read its entry before running or editing one, and add an entry for a new one. The sheets whose proposal is in the patch are records: their scripts stop unless given `--again` (`record_script.py`); do not run them again, and give a new sheet the same guard once it is approved. After changing an approved draft glyph recipe, run `run_missing_glyphs_sheet.py --accept` with the letters (without it the approved outlines are kept), then the patch.

**Test fonts** (`fonts/*-<name>.otf` made for a test sheet) are temporary. When a decision closes every issue on a sheet, record it at the top of the sheet, build the final PDF before the patch changes, commit the sheet, PDF and fonts, then delete the fonts in a later commit, unless an open sheet also uses them. The PDF is the record and is not rebuilt. If the issue is reopened, generate new test fonts from the current patch. A sheet that was only scratch is deleted whole: script, `.tex`, PDF and fonts. Never delete the originals, the `-patch` fonts or the comparison fonts under this rule.

Everything in `tex/proofreading/` is gitignored except `pdf_combos_*.tex`/`.pdf`: the proofreading PDFs must not be redistributed.

Scripts that `import fontforge` (`run_print_implied_anchors.py`, `run_print_implied_cap_marks.py`) run with `.venv-fontforge/bin/python` (Python 3.11). `.venv-psautohint` is called by the patch. Setup: `README-VENV.md`.

`test_build_fontmetrics.sh` is not a test; it counts semantic tags in the JSON dump.

## Architecture

Python modules live in `src/libertinus_analysis/` (package `libertinus_analysis`); module names below are relative to it.

### Style keys and the font registry

Everything is keyed by style: `regular`, `italic`, `semibold`, `semibold_italic` (plus `*_patch` variants). `FONTS` in `font_context.py` maps each key to a font path and the **GPOS lookup index of its mark-to-base lookup, which differs per font** (4, 4, 1, 2). Anchor classes in that lookup go by index: `0` above, `1` above-right, `2` below, `3` top-right corner (U+031A). In the fontmetrics these are string keys (`"0"`, `"2"`).

**Semibold differs:** in the original font class `1` is `top_punkt`, a second above class with lower base anchors, and `3` and `4` are ogonek/hooks and cedilla. The patch merges `top_punkt` into class 0 and adds class 5 for the corner; the fontmetrics, read from the original fonts, still have `top_punkt`.

### Data flow

1. **Extract** — `fontmetrics_extractor.py` reads the original fonts on demand and returns per-glyph bbox, anchors, width, sidebearings, tags (schema in `data/fontmetrics/SCHEMA.md`). Code gets this through `fontmetrics_loader.py` (`load_fontmetrics`, cached per run, read-only), so anything that needs outlines belongs in the extractor. The `data/fontmetrics/{style}.json` files are an optional dump from `run_build_fontmetrics.py`, for reading by eye; no code reads them, and they can be out of date.
2. **Derive** — `fontmetrics_helpers.py` holds the per-style reference tables (`VERTICAL_THRESHOLDS_OPT`, `ANCHOR_Y_REF_OPT`, `CLEARANCES_OPT`, `OPTICAL_CORRECTION`) and the candidate functions (`get_aya`, `get_bya`, and `get_anchor_candidate` for (X, Y)); see "Anchor model and candidates" below.
3. **Report** — `fontmetrics_report.py` builds LaTeX table bodies written to `tex/input/`, which `tex/libertinus-analysis.tex` `\input`s; `run_print_combo_matrix.py`, with `combo_matrix.py` and `classifiers.py`, produces the base x mark grids. The tables read each base anchor's owner from `data/anchor_provenance/{style}.json`, which every patch run rewrites, so run the patch first. Generated `.tex` fragments and the PDF are committed.
4. **Patch** — `font_patching.py` orchestrates stages on the GPOS lookup and GSUB (see below).

Character sets (which bases, which marks) come from `data/ipa/ipa_unicode.py` as `unicode_groups[NAME]["items"]`, e.g. `BASE_LATIN`, `BASE_IPA`, `MARK_ABOVE`, `MARK_BELOW`.

### Anchor model and candidates

**Read `ANCHOR-HEURISTICS.md` before calculating, auditing or patching any anchor.** It has the model with every number and formula needed to compute a candidate: aspect bands, anchor Y references, clearances, overshoots, the per-style X formulas and K shifts, mark anchors, and which parts the code implements. The derivations, evidence, dates and rejected alternatives (base and mark anchors) are in `ANCHOR-MODEL-HISTORY.md` (which subsumed `MARK-ANCHOR-HISTORY.md` on 2026-11-14). The report's anchor model sections (pages 1–6 of the PDF: "Anchor model" through "Mark anchor model") are brief statements of the current model for a human reader, by the user's preference: no derivations, measurements, stage detail or history there. The decisions per letter of A–Z a–z, grouped by letterform (decision, date, test sheet, what is open), are in `LATIN-ANCHORS.md`; record a new decision for a Latin letter there. When the understanding changes, update `ANCHOR-HEURISTICS.md` and the history, and the report's brief text only if it is no longer true. Keep the model in those files, not here.

In short: the base anchor is where the mark goes, so the clearance lives in the base anchor. Y is the glyph's vertical aspect plus that aspect's clearance, the same in every style. X is the bbox midpoint in roman. In italic it is the midline of the slanted advance-width lane at the anchor's own height. Semibold italic keeps the designer's model: the italic position minus a shift K (150 above, −12 below).

Standing rules:
- **The geometric model is the default** (direction set 2026-12-29). Other well-designed fonts guide it where it leaves a choice. Normally precomposed accents are snapped to the anchors (stage 9-), not anchors fitted to the accents. But some continuity with the designer is wanted: a consistent convention of the designer's may be kept as a recorded choice, if the accents it comes from are not then snapped to it (the dots of b d h y). Agreement between an anchor and accents snapped to it is not evidence. See `ANCHOR-HEURISTICS.md`, "What decides an anchor", and `ANCHOR-MODEL-HISTORY.md`, "What has authority".
- Candidates are geometric centres computable from metrics. They are not optical centres; a human curates where they fail.
- Stage 6's candidate is the **metric candidate**: it reads only the glyph's metrics, never its contours. The rules that override it for groups of letterforms read the contours and are **outline rules**: the stem-axis rule, the rounded letter rule, the counter apex, the peak rule. In code the candidate is `get_anchor_candidate`, provenance owner `heuristic`.
- Designer anchors are inconsistent (wrong, copied between glyphs or styles, not snapped to references). Trust them only in aggregate, never as evidence of intent for a single glyph. The patch is meant to normalize them.
- **Never move semibold italic to the italic model** (decided 2026-10-12). Patch only anchors that do not conform to its own model.

### Patch pipeline (`font_patching.patch_font`)

**Read the stage's entry in `PATCH-PIPELINE.md` before changing it**; the summary below omits the reasons, exceptions and per-style cases. Record changes there, and here only if the summary is no longer true.

The originals are read through `open_original(style)` (`font_source.py`): by default built from the SFDs with upstream's unmodified `build.py`, and kept in `.cache/source_fonts/` under a hash of all that the build reads (`LIBERTINUS_CACHE=off` builds anew). Glyph edits are made on the compiled font, not in the SFDs. Reports, sheets and the audit still read the OTFs by path. Do not swap psautohint for otfautohint: it gives other hints for over half the glyphs.

Stages, in order (modules are `font_patching_*.py` unless named in full). Each overrules the earlier ones except where noted.

| Stage | Module | What it does |
|---|---|---|
| 1 | `mergeclasses`, `glyphclasses`, `deleteanchors` | Merges semibold's `top_punkt` into class 0, fixes GDEF classes, deletes the bad anchors listed in `data/anchor_deletions.py` |
| 2 | `drafts`, `redraw`, `sourceerrors`, `dotoutlines`, `rings`, `dotless` | Adds approved drafts of missing letters (`data/draft_glyphs/`), dotless forms and U+034F; fixes outlines |
| 2b | `widths` | Advance widths (also of ť Ľ and the horned letters), and the left side of semibold italic's accented letters; before the anchor stages, since italic candidates use the width |
| 3, 3b, 3c | `addmarks`, `semibold_marks`, `capaccents` | Adds missing combining marks; redraws semibold commas and U+031A, and makes semibold marks (tie bar, U+032C …) as heavy as their twins; heavier capital accents in the semibold styles |
| 4 | `capmarks`, `markaxis` | `.cap` mark anchors from the precomposed capitals; the mark-axis rule |
| 5 | `normalizeanchors` | Snaps designer anchor Y to the reference lines (capitals to 850) |
| 6 | `heuristicanchors` | Metric candidate for each Latin/IPA base without an anchor, and the letters in `EXTRA_BASES`; fills gaps only |
| 7 | (`data/fontanchors_human/{style}.py`) | Human-curated anchors; overwrite or create |
| 7b | `stemaxis` | X on the stem's axis (i ı j l m I T Y …; below only, the one-foot letters r ɾ F and upright f) |
| 7b2 | `letterrules` | X and Y of letters whose place a feature of the outline gives: counter apex (j ȷ f ſ ƒ ʄ …), stem (L ʟ ɹ ɺ ɼ ʃ …), between the stems (ŋ Ŋ …), foot (P ʎ), shared stroke of digraphs (Æ œ …), vertices (V W), stroke axes (A ʌ below, H U above), apex (A above), upper part (æ z above), superscripts, no-break space |
| 7c | `roundedletters` | X of rounded letters (o b d p q c e …, a above, s below), of n u above and roman v y (between the stems), and round capitals (peak rule: O C G Q, U below) |
| 7d, 7e | `corneranchors`, `aboveright` | U+031A (no audible release) after the stops and m n ŋ, like ʰ; U+0315 on consonants and U+0358 on O o |
| 8 | `derivedanchors` | Letters in `data/derived_letters.py` inherit their base letter's final anchor; never over a curated one |
| 9 | `precomposed_anchors` | Letters in `data/precomposed_letters.py` inherit from their base; fills gaps only |
| 9- | `accents`, `horns` | Snaps the accents of precomposed letters to the patched anchors (`data/precomposed_redraw.py`): `SHIFT` moves the designer's accent sideways to the anchor, `FOOT` sets its height where it was off, to the combining mark's, one per accent and style (hook, dot, macron, circumflex …), `TOP` the same below (dot and diaeresis −70, macron −87, comma −54, circumflex −59); `PLACE` replaces the accent by the mark at the anchors (ḱ ĥ …). Not fully snapped, on purpose: `LEVEL`, height by another letter's (Ů Ÿ Ẅ), `SHIFT_AS` (roman ì À Ȁ) and `LEFT`. Second accents and the rest: `NESTED_DOT` size and axis of the dot of Ṥ Ṧ ṥ ṧ, `NESTED_ACUTE` ring and acute of ǻ, `JOINED` separates two accents drawn as one outline (italic Ấ ấ Ẳ, semibold italic ế); `BESIDE_WEIGHT`, `BESIDE_AS`, `BESIDE_OVER`, `BESIDE_DRAWING`, `BESIDE_LEVEL`, `BESIDE_FIRST` … the weight and place of a second accent by the first, the same on a, e and o (Ấ Ế Ố, Ễ, Ắ, Ṥ Ṧ), and the first as high as alone, the tilde and the italic dot of Ṧ on the first accent's slant axis; the accents of horned letters go where the plain letter has them (ớ as ó); before 9a, 9c and 9e, which measure them. Checked again on the finished font before stage 12 |
| 9a | `stacking` | Above anchor for a second mark on precomposed letters (č̓), and below anchor for a second mark below (ç̣) |
| 9a2 | `attached` | Ogonek and hooks, cedilla, and tilde, bar and solidus overlays: the three classes set anew on listed letters, the designer's deleted (small capitals keep their ogonek and cedilla anchors); adds semibold's overlay class (6) |
| 9b | `dotanchors` | Second mark-to-base lookup for dots (`data/dot_letters.py`), overriding the main one |
| 9c | `overhang` | Widens a letter whose U+0315 would run into the next glyph, and every letter with U+031A by the mark's width |
| 9d | `marktomark` | Mark-to-mark for uncomposed stacks, above (ɔ̃́) and below (d̪̥), and a higher double acute and double grave as second marks (also on ã), in regular also a higher macron and a lower capital diaeresis; must stay the last attachment lookup in GPOS |
| 9e, 9e2, 9f | `kerning`, `horns`, `gravekern`, `smallcaps` | Latin kerning, ď ľ ť before ascenders, space between f ʃ ʄ and a double grave, then small-cap kerning (needs the font's GSUB) |
| 9g | `smallcapaccents` | Anchors and glyphs for accented small capitals |
| 9h | `nestedcaron` | Adds `uni01E9.nested`, ǩ with the caron beside the ascender (Skolt Sami), reached by `cv01`; the default ǩ stays. Another opt-in feature, `cv02` (stage 10, no new glyphs), stacks the accents of ấ ế ắ … for texts that are not Vietnamese |
| 10 | `libertinus_features.py` | Rebuilds the whole GSUB from `data/fea/libertinus/` (unmodified) with `data/fea/ccmp.fea`, which also splits most double-accented letters (Ṓ ṍ ǡ) so that they stack |
| 11 | `sortcoverage` | Sorts BaseCoverage and MarkCoverage |
| 12 | `font_hinting.py` | Hints added or redrawn glyphs; repairs some of the release's hints |

Rules when changing the patch:
- **Fix a bad base anchor by deletion (stage 1) + candidate (stage 6)** wherever the candidate is right, or by a letter rule (stage 7b2) where a feature of the outline gives the place; curate only what the stages cannot get right. Remove from the file (do not comment out) a curated anchor that a stage reproduces within about 10 units; if the designer's anchor would then return, add it to `DELETE`. Delete a carelessly copied designer anchor even where the model gives the same place (decided 2026-12-31): the provenance must not credit the designer with an accident.
- In `data/anchor_deletions.py` each entry holds the designer's checked coordinates and a reason from the vocabulary at the top of the file: what is wrong with the anchor, or the later rule that sets it. Never record candidate coordinates. Why a curated anchor is right goes with it in `data/fontanchors_human/{style}.py`.
- `DELETE_BAD_ANCHORS` in `font_patching.py` stays off: the audit's own list is unreviewed. `data/fontanchors_audit/` is regenerated; human decisions go in `DELETE` / `KEEP`.
- Never compile `ccmp.fea` alone into a font that is to be used: feaLib replaces the whole GSUB. It also destroys GPOS and GDEF, which stage 10 saves and restores.
- Keep these lists in step: a new capital goes in `@capitals` (`ccmp.fea`) and `BASE_CAP` (`ipa_unicode.py`); a new letter with an ascender in `@ascenders` and `BASE_ASCENDER`; a letter added to `DOT_ABOVE` leaves `@ascenders_dot`.
- A test font made from the patch needs `fix_bowl_hints` if it hints an accented P or R anew.

### Mark anchors

Reviewed by hand, style by style; the only scripted stages are the `.cap` forms and the **mark-axis rule** (both stage 4): a mirror-symmetric mark (`SYMMETRIC_ABOVE`, `SYMMETRIC_BELOW`) has its anchor X on its own axis, plus K in semibold italic. A composed combination and the precomposed glyph, which HarfBuzz substitutes wherever it exists (authors do not use CGJ), should agree; the model says where, and the precomposed accent is snapped to it (`PATCH-PIPELINE.md`, "Criterion"). A mark sits at the same place in its mark zone in every style.

- Change mark anchors one at a time, as curated anchors in `marks` / `marks_by_name` of `data/fontanchors_human/{style}.py`, and check them by eye on the mark zone figures (`run_print_mark_zones.py`).
- A curated mark anchor must obey the mark-axis rule itself: stage 4 skips it and only reports a violation. In an italic style a vertical move of Δy also moves X by Δy·tan θ.
- Record findings and open decisions in `ANCHOR-MODEL-HISTORY.md` ("Mark anchors"); change the report only when what the patch does changes.

## LaTeX conventions

From `README-FONTS.md`: fonts are loaded with `fontspec` from `fonts/`; always use `Path = ../fonts/` and always include the file extension (`.otf`, `.ttf`). Semibold is the bold face. The patched family is `\LibertinusSerifPatch`. Table cells render sample glyphs as `\char"XXXX`, with `\cgj` between base and mark in the fontmetrics tables.
