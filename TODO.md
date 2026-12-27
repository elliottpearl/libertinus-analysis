# To do

Open items only. What is closed or decided is in `TODO-ARCHIVE.md`; when an item closes, move it there with its date.

Every revision of this file updates both the section it concerns (the details) and "At a glance" (every open item once, by who acts next). The report has no to-do list since 2026-12-26.

## At a glance

Waiting for Elliott (a review or a decision):
- **Accents to move sideways** (`tex/accent_shift_test_sheet.pdf`): Ḛ Ỵ Ṭ Ẓ Ụ Ự Ṛ Ṝ Ṟ in semibold italic; I above and below; i above, with some kerning; ĺ in semibold italic; Ḓ ḓ. Recommended ("Decide whether to redraw other precomposed letters").
- **The rest of the precomposed letters:** redraw any? 260 of 367 are 20 or more units off (`tex/precomposed_redraw_sheet.pdf`) (same section).
- **U+031A:** review `tex/corner_test_sheet.pdf`; decide whether the corner rule covers more than the stops ("Left angle above").
- **Letters with a hook, tail or stroke:** rule A, rule B or no change for the letters stage 8 moves; the proposal for ɚ ƈ (`tex/hooked_letters_test_sheet.pdf`) and the lower anchors for ʠ ɠ ʛ … (`tex/hook_clearance_test_sheet.pdf`) ("Revise the heuristic anchors of letters with a hook").
- **Semibold j:** move the dot onto the stem, or put the above anchor over the dot ("Check the curated anchors"; "Dots, in letters and marks").
- **Tone letters ˥–˩:** separate bars only, or joined contours too ("Add/reconcile Langscitinus changes").
- **The SFD references as evidence for stages 4 and 9** ("Decide whether to read the designer's accent offsets from the SFD references").
- **° and ∘ in the semibold styles:** as heavy as the redrawn rings, or left ("Rings").
- **Missing glyphs:** the slant of ˹–˿ in the italics; the drafts of ᵜ ᵝ ᵞ ᵟ; the drafted revisions of regular ɋ Ɋ, semibold Ɉ and italic ẝ, to take or drop; the fat serifs of semibold ɑ ɒ ʊ ʠ (deferred) ("Missing glyphs, phase 2").

Ready to work on:
- **A second above mark on ĥ ḱ ǩ ȟ ḧ ĺ ḹ:** they need an anchor for it ("Add an anchor for a second above mark").
- **Side bearings of semibold italic's accented letters:** about 90 stand 12 too far right ("Normalize the side bearings").
- **Curated anchors, A–Z and a–z:** start with the capitals that disagree between styles (P F below in italic, V W below in semibold italic; then P A above in semibold italic); then i ı l below and m above in the italics, semibold italic's designer anchors far from the candidate, and the small leftovers ("Check the curated anchors").
- **Above anchors of the vowels:** measure again, then audit against the precomposed glyphs ("Audit the above anchors of the vowels").
- **Langscitinus:** contour tone marks, a few letters, and its anchor and kerning changes to check ("Add/reconcile Langscitinus changes").
- **Semibold U+032C and U+032D:** as light as regular's; make them as heavy as the other semibold below marks ("Semibold caron and circumflex below").
- **Shear of the italic marks:** the semibold italic capital forms lean about 3° too little; the asymmetric marks are not measured ("Check the consistency of the shear").

Long term: mark-to-mark for two marks below, and tight second marks on lowercase; component references in the SFD sources; errors in the SFD sources; missing glyphs, phase 2.

## Add an anchor for a second above mark to the precomposed letters with an ascender

- [ ] To be fixed (Elliott 2026-12-24). ĥ + acute, ĺ + tilde, ḱ + macron have no anchor for the second mark, which collides (shown on `tex/capital_stacks_test_sheet.pdf`, page 4). Stage 9a left out ď ĥ ĺ ľ ť ǩ ȟ ḃ ḋ ḟ ḣ ḧ ḱ ḹ ṫ ẗ (and ẛ was not in its list) because many of the accents stood beside the ascender. ḱ ǩ ȟ ḧ ĥ are now redrawn above it (stage 11b, 2026-12-26): give them, ĺ and ḹ the anchor by stage 9a's rule (190 above the top, on the accent's axis; the second mark flat, so add them to `ccmp`'s rule for `@accented_capitals`).
  - Stage 9a runs before the redraw and would measure the old accent, so for these five the anchor has to come after stage 11b or be computed from the new accent. Stage 11b raises if one of them already has an above anchor.
  - To look at separately: the dot letters ḃ ḋ ḣ ḟ ṫ ẛ and ẗ, and the apostrophe carons ď ľ ť (Ľ).
  - None occurs with a second mark in the 330 LangSci books.

## Decide whether to redraw other precomposed letters

Twelve are approved and in the patch (stage 11b, 2026-12-26; archive): ḱ ǩ ȟ ḧ ĥ in all four styles, and Ḓ Ḙ Ḽ Ṋ Ṱ Ṷ Ḍ in semibold italic. This is about the others.
- [ ] **Accents to move sideways** (proposed 2026-12-26; review `tex/accent_shift_test_sheet.pdf`, `run_accent_shift_sheet.py`). The designer's own accent moves to the patched anchor; its drawing and height stay (Ī level with Ā Ē Ō Ū, Ṭ with Ḥ Ṣ). This is not stage 11b's method, which replaces the accent by the combining mark.
  - **Ḛ Ỵ Ṭ Ẓ Ụ Ự Ṛ Ṝ Ṟ, semibold italic,** 33 to 56 left (Ụ Ự Ỵ to the anchors of U and Y as corrected 2026-12-26). Compared with Brill, Gentium Plus, Noto Serif, STIX Two, Junicode and Pagella, italic and bold italic: the patch's places are within the fonts' range (Ḛ at its edge); the designer's are further right than every font's, except Noto Serif's R letters.
  - **I, above and below, all styles.** Every comparison font centres the accents on the stem, as the patch does. Regular moves 6 or less; the largest are italic Ì (+41) and Ǐ (+25).
  - **i, above, all styles.** In the roman styles the designer's accents are mostly 12 to 23 left of the stem, though i's dot is on it; this follows the stem-axis decision for ı. ì and ȉ move only as far as î in the roman styles (the patch's grave would be right of the comparison fonts').
    - Needs kerning: fï would touch in semibold italic (ʃï does already), and ï] ĩ] í] come very close in semibold. So the move has to run before stages 9c and 9e, with kerns for these pairs.
  - **ĺ, semibold italic** (+28). No other l with an accent above is more than 8 off (ḹ is a stack).
  - **Ḓ (regular, semibold) and ḓ (all styles),** 27 to 47 right. The other letters with a circumflex below are within about 26 and stay, so there is no redraw of all of them for consistency. Semibold Ḓ goes to D's anchor as corrected 2026-12-26.
- [ ] **i and l with an accent below** (ị ḭ ḷ ḻ ḽ): wait for the below anchors of i ı l in the italics ("Letters the stem-axis rule leaves to a human"). In the roman styles all are within 7 of the stem except semibold ḻ (−20).
- [ ] **The rest:** decide from sections 2 to 4 of `tex/precomposed_redraw_sheet.pdf`. Of the 367 with one accent per side, 260 are 20 or more units off the patched anchors in some style. Horizontally (229 letters) they differ one by one: no group of letters with the same accent has a dx range under 20. Vertically (103 letters, 31 of them only vertically) most groups differ by a rule, so those are a few decisions. The apostrophe carons and the horn letters are fine as they are and are not counted (`data/precomposed_fine.py`; archive).

## Semibold caron and circumflex below (opened 2026-12-26)

- [ ] In semibold, U+032C and U+032D have the same ink as in regular (areas 12969 and 13205), while the style's other below marks are bolder. U+032C is the IPA voicing mark. Make them bolder, as stages 3 and 3b do for other marks. The precomposed letters with a circumflex below have the heavier one already (16781).

## Normalize the side bearings of the accented letters of semibold italic (opened 2026-12-26)

- [ ] In semibold italic the designer placed the letter 12 units further right in many precomposed glyphs than in the plain letter, so they have 12 more space at the left (h, ĥ: 83; ȟ ḧ: 95). Take the 12 off the left bearing and the advance width. The accent moves with the letter, so the glyph itself looks the same.
  - **Which:** 39 lowercase letters (ǩ ǽ ș ț ȟ ḟ ḣ ḥ ḧ ḱ ḳ ḵ ḷ ḻ ḽ ṕ ṗ ṡ ṣ ṥ ṧ ṫ ṭ ṯ ṽ ṿ ẁ ẃ ẅ ẇ ẉ ẋ ẍ ẓ ẕ ẖ ẗ ẘ ẛ) and 52 capitals (Ĥ Ĺ Ľ Ǒ Ǧ Ǩ Ǯ Ǵ Ǹ …) at +12. Also ṩ and Ǖ Ǘ Ǚ Ǜ Ḹ Ṝ Ṩ at +24, ḹ at +28, and a few at other offsets (Ỳ Ỵ Ỷ Ỹ ị +5, Ữ Ự +10, Ȫ +14, Ǡ Ḝ Ậ −12 …), to be looked at one by one. Of 408 letters whose plain letter is an exact copy, 289 are at 0.
  - **Only this style:** in regular, italic and semibold no letter is at +12.
  - Stage 2b (`font_patching_widths.py`) already gives these letters the plain letter's space at the right (2026-12-24); this is the left side, and belongs there, before the anchor stages. The designer's anchors on a moved glyph move with it, as stage 2b does for ṟ.
  - Fix all of them together: moving only some would make ȟ match h but not ḥ. The effect is small (0.12 pt at 10 pt).

## Left angle above U+031A (class 3): review the corner rule

The corner rule (stage 7d, 2026-12-23; `ANCHOR-HEURISTICS.md`, "Top-right corner") gives the lowercase stops a corner anchor in all four styles. What is approved is in the archive.
- [ ] Review `tex/corner_test_sheet.pdf` (`run_corner_sheet.py`): the stops against the original fonts and Gentium Plus, and the other letters in regular, semibold and semibold italic.
- [ ] The other letters: italic has corner anchors only on f and w, semibold none (U+031A is unpositioned there, as it is after any letter without an anchor). Decide whether the rule should cover more than the stops (capitals? every letter?), or whether unreleased stops are the only use worth supporting.
- [ ] Regular's designer anchors on the other letters are kept, with their outliers: ʞ (−7, 0) and Ⅎ (−22, −85) near the origin; Ь (509, 418) at x-height on a capital-height letter; Ė (519, 732), E's, puts the mark through the dot; R.alt is 200 inside the letter.

## Revise the heuristic anchors of letters with a hook, tail or stroke (clear the mark zone, not the extreme point)

This is how stage 8 moves Y away from an added part (the hook, tail or stroke of a derived letter). Now the anchor moves by how much further the added part reaches than the base letter within 120 units of the mark's axis, and a tail at the bottom takes the candidate's Y, from the letter's lowest point. Both use the extreme point, not where the marks actually come close, so most anchors get more clearance than they need and a few too little (ʛ above overlaps one mark).

Alternatives measured on 2026-11-11 with every IPA mark:
- (A) The tightest mark on the derived letter gets the base letter's tightest gap. This removes over-clearance on 83 of 148 anchors but adds clearance on 43.
- (B) The same, but only toward the glyph, with a floor of about 20, so that only over-clearance and near-collisions change.

To decide:
- [ ] For the letters that stage 8 moves: A, B, or as it is.
- [ ] The above anchors of hooks that rise above the x-height, with o's clearance as the target (test sheet of 2026-12-17, `tex/hook_clearance_test_sheet.pdf`): ʠ and ɠ can come down from the ascender reference to about 805–833; ƥ ƭ stay there (the hook stands over the axis); ʛ collides now (needs 693–725); ƈ ƴ ɚ ɝ are mostly over-cleared; ẚ's ring is in the zone in regular and semibold.
- [ ] ɚ and ƈ: accept the proposal with Y at the reference, a few units' tighter gap tolerated (`tex/hooked_letters_test_sheet.pdf`: ɚ the metric candidate without its hook; ƈ c's halfway rule on its hookless outline, since italic ƈ is slanted roman ƈ, not italic c).

## Check the curated anchors in all styles, especially A–Z and a–z

Curated anchors were made style by style and at different times, and some disagree between styles about where an anchor belongs. For each letter, compare the four styles' curated anchors (and the scripted ones they overrule) against the anchor model and the test sheets (`tex/curated_latin_test_sheet.pdf`), and make them agree, or note why they differ.

### Capitals whose anchor disagrees between styles

(2026-12-25, `tex/anchor_grid_test_sheet.pdf`, page 1.) The anchor's distance from the middle of the letter's ink, across the slant, K taken out; regular / italic / semibold / semibold italic. The outlier is in bold; each has the designer's own X. Semibold's zeros here are metric candidates (no designer anchor). Start with P F below in italic and V W below in semibold italic.
- [ ] P below: −20 / **−72** / 0 / +2
- [ ] F below: −35 / **−65** / 0 / −30
- [ ] V below: −7 / +3 / −16 / **+40**
- [ ] W below: +6 / +9 / −19 / **+37**
- [ ] P above: +17 / +9 / 0 / **+45**
- [ ] A above: +15 / −9 / 0 / **−30**

### Letters the stem-axis rule leaves to a human

(Report, "Stem-axis rule" under "Patch j regular, above-anchor".)
- In italic and semibold italic, the below anchors of i, ı and l and the above anchor of m, where a curl moves the optical centre off the stem (the curled foot of i ı l, right; the arches of m). None of the existing values (the designer's i, ı and m, the curated l) is known to be reliable.
- Evidence from other italics (2026-12-26, `tex/accent_shift_test_sheet.pdf`, last page): the designer's ị ḭ ḷ ḻ ḽ are 10 left to 28 right of the stem. Brill, STIX Two and Noto Serif (except ị) put them 32 to 80 right, under the middle of the foot; Gentium Plus 6 to 19 right.
- Evidence from the precomposed glyphs, composed minus precomposed with the anchor on the stem: italic ị −14, ḷ +4 (median of the other dot-below letters +11); semibold italic ị −33, ḷ −22 (median −19, spread about ±30); italic ṁ +7, semibold italic −21.
- The ink-area centroid of the bottom zone (baseline to 100 above the stem's straight part) came within 4 units of ị and ḷ in three of four cases.
- Test sheets: `tex/stem_axis_test_sheet.pdf`, `tex/stem_angle_test_sheet.pdf`.

Semibold j: the stem-axis rule puts its above anchor on the stem, because the dot rules apply only in the italic styles, but its dot is 14 units left of the stem (see "Dots, in letters and marks" below). An above anchor of dotted j should be over the dot, as in the italic styles, unless the dot is moved. ȷ, and so ĵ and ǰ, keep the stem.

### Semibold italic designer anchors far from the candidate

(`ANCHOR-MODEL-HISTORY.md`, "Semibold italic".) Curate one by one. These still have the designer's X (checked 2026-12-26 in `data/anchor_provenance/`); the others that were listed here are decided and archived.
- [ ] Above: the bowl capitals D, B, W, 40 to 60 left of the candidate; A and X about 30 left, P 32 right; ȵ (−63).
- [ ] Below: D (55 off).

### Left over from the curated-anchor reviews of 2026-10-29 and 2026-11-07

- [ ] Semibold italic Ƶ U+01B5: above (312, 850) is italic's 462 − 150; the model gives (332, 873), because Ƶ's top is about 23 above the capline. Below (267, −110) matches the old bbox-centre slide; the model gives 299.
- [ ] Semibold italic below anchors without K below (−12): Y (277, −110) against the designer's 295, and others about 12 off. Invisible in practice, but adding 12 would make them consistent.
- [ ] Regular small X adjustments of 4–10 units on designer anchors (r below 140, superscripts ʳ ʷ ʸ ᵐ ᵖ above): deliberate, or only rounding?

## Audit the above anchors of the vowels against their precomposed glyphs

- [ ] **Measure again first.** The figures below are of 2026-11-07 and 2026-11-09. Since then o O e have taken the rounded letter rule (stage 7c, 2026-12-17), and semibold italic y the candidate (2026-11-18).

The precomposed glyphs are many and good evidence (survey of 2026-11-07). Where the patched anchor differs from the median mark centre of the precomposed glyphs by more than 15:
- italic o +20, O +22, E −20, Y −17;
- semibold y −19, Æ −16;
- semibold italic y +29 (regular's anchor, copied), Y −58, a +18, A −15, Æ −19.

Regular O is within 12, but its marks land 16–19 left of the centre line of O.

Two cautions:
- Italic and semibold italic Y and U were curated so that shaped marks land on their axes, and their precomposed glyphs disagree by 14–58.
- The semibold italic precomposed glyphs also run 30–40 right of the anchor model for g and E.

With the symmetric marks on their axes (2026-11-09), the median offset of composed marks from the precomposed glyphs per letter confirms the lowercase figures (italic o +19, semibold y −18, semibold italic y +30, a +22). It also adds i: marks on ı land 12–18 right of ì í î ï in every style (regular +16, italic +18, semibold +18, semibold italic +12). The capitals were not remeasured.

O and o lean to the left, unlike most of the other humanist letters, so their optical centre at the top may lie right of the bbox midpoint. That is a reason to move their above anchors right, to weigh in the audit.

## Add/reconcile Langscitinus changes to patch: tone letters, contour tone marks, … (opened 2026-12-23)

Langscitinus (`../langscitinus`, copy in `fonts/LangscitinusSerif-*`, commit 4116197 of 2026-11-30) is Libertinus 6.11 patched book by book for Language Science Press. Go through its commit log and take over, or deliberately reject, each change that the patch does not already cover. Use the OTFs for what Langscitinus does and its SFDs for what LangSci edited (CLAUDE.md). Langscitinus is not a reference for anchoring behaviour; take its outlines and coverage, and give every added glyph anchors by the patch's own stages. Drafted glyphs go through the missing-glyphs sheet as usual (`run_missing_glyphs_sheet.py`).

Characters Langscitinus has and the patched fonts lack (cmap, 2026-12-23):
- [ ] **Chao tone letters ˥ ˦ ˧ ˨ ˩ (U+02E5–02E9)**: regular only (commit 4116197, "built the five IPA tone symbols", for Ponsonnet). None of the four patched styles has them. Langscitinus has no contour GSUB: ˥˩ is two separate bars. Gentium Plus, Noto Serif and Brill join sequences into one contour (Noto and Brill by ligature glyphs uni02E502E9 …, Gentium by segments uni02E5.1 compTnLtrSeg31 uni02E9.rstaff). To decide: draw the bars in all four styles, and whether to add the contour feature (which approach, which sequences: 2 and 3 levels at least) or leave contours to the separate bars. Also the left-stem tone letters U+A712–A716, which Gentium has.
- [ ] **Contour tone marks U+1DC4–1DC7** (macron-acute, grave-macron, macron-grave, acute-macron): all four Langscitinus styles (added 2025-12-16, anchor classes fixed 2026-11-30 for Pratchett). Also consider U+1DC8 U+1DC9 U+1DCB U+1DCC, which Gentium, Noto and Brill have. When added, put them in `@accents` of the four `ccmp.fea` (dot removal) and decide their `.cap` forms.
- [ ] Regular: Cyrillic Ӆ ӆ (U+04C5–04C6, El with tail, for Khanty; semibold too); modifier letters ᴺ ᴿ ᶑ ᶣ ᶮ ᶾ (U+1D3A U+1D3F U+1D91 U+1DA3 U+1DAE U+1DBE; ᶣ in italic too); ⅄ U+2144; insular d ꝺ U+A77A (italic too); ꭖ ꭗ U+AB56–AB57.
- [ ] Semibold: subscript ₘ ₙ (U+2098–2099).

Changes to anchors and positioning, to check against the patch's own decisions:
- [ ] Above anchors added or moved: italic lowercase consonants (Ingrian, 2026-09-24 and 09-29), upsilon ʊ and grave and other letters (Lesage, 2026-09-28; semibold italic), above anchor of the lateral click ǁ (Ponsonnet, 2026-11-06, all four styles), the Indo-European diacritic combinations (Grestenberger, 2026-04-02, 06-29, 07-16: stacked marks in italic and semibold italic). For each: does the patched font already place the mark well (the book's examples in the grids or in `run_pdf_combo_sheet.py`)?
- [ ] Kerning (2026-11-23, "preliminarily corrected kerning issues in all fonts", and a changed default value in one horizontal kerning lookup): find what was wrong and whether Libertinus 7.051 has the same problem.
- [ ] Bitonals and upstep/downstep (2025-12-18): ꜛ ꜜ (U+A71B–A71C) are in Libertinus 7.051 too; check what "bitonals" were (combining or spacing, which fonts) and whether the patch covers them.
- [ ] `sinf` (scientific inferiors): in Langscitinus (from 6.11), not in 7.051 or the patch. Probably dropped upstream on purpose; check upstream's history before restoring it.

## Check the consistency of the shear of the italic marks (opened 2026-12-18)

The marks of the italic styles are not all sheared alike. The shear that makes a mark mirror-symmetric (measured 2026-12-18 on the original and patched fonts, same values; design slant italic 12°, semibold italic 11.5°):

| | circumflex | caron | breve | inverted breve | dot above | diaeresis |
|---|---|---|---|---|---|---|
| italic, combining / `.cap` | 11.6 / 12.5 | 11.9 / 12.7 | 11.9 / 10.8 | 11.9 / 11.1 | round / 11.8 | round / oval dots, 10–12 |
| semibold italic, combining / `.cap` | 11.7 / 8.5 | 11.3 / 9.0 | 12.2 / 8.5 | 11.9 / 8.5 | round / 5.0 | round / round |

- The semibold italic capital forms of circumflex, caron, breve and inverted breve lean 8.5–9°, about 3° less than its combining marks and italic's capital forms. The precomposed capitals use the same outlines (Ĉ Ǎ Ă …), so a fix redraws them too.
- `dotaccent.cap` is the dot of the precomposed İ in both italic styles (stage 3): 11.8° in italic, 5.0° in semibold italic.
- Italic `dieresis.cap` has oval, sheared dots (19 points); its combining diaeresis, and every diaeresis of semibold italic, has round dots.
- Still to measure: the asymmetric marks (grave, acute, double acute, hook, commas), which need another method than mirror symmetry (e.g. the shear that maps the combining form onto the `.cap` form, or the stroke axis); the below marks; the spacing accents (U+02C6 …) and the modifier letters.
- Method (not in the repo): sample the outline, and for each shear s find the mirror asymmetry of x − s·y about the box's middle (mean nearest-point distance); the best s, as an angle. A round dot has no shear to measure.

## Decide whether to read the designer's accent offsets from the SFD references (opened 2026-11-21)

- [ ] The SFDs build most precomposed glyphs from references, which record the designer's exact placement of base and accent. Decide whether to read them as the evidence for stages 4 and 9 (keeping `fit_base` for glyphs drawn as outlines and for derived letters), or only to check `fit_base`'s shifts. Counts and cautions: `ANCHOR-MODEL-HISTORY.md`, "Open decisions".

## Long term: add mark-to-mark positioning (started 2026-11-18)

Two above marks are done (stages 9a and 9d, 2026-12-24; archive). Left:
- [ ] Two marks below a letter (d̪̥).
- [ ] A second above mark on precomposed letters with an ascender (ď ĥ ḱ …, Ľ): see "Add an anchor for a second above mark". Letters with two above marks already are also left out of stage 9a.
- [ ] On lowercase a double acute, breve, hook or double grave as the second mark is tight (medians 6–21; the double acute touches in semibold á, ẃ …).

## Long term: audit the SFD sources for consistent component references

Do this across the four styles, and perhaps redraw or redefine components for consistency.

### Copies that could be references

These are glyphs that copy another glyph's splines: a derived letter drawn as a copy of its base, or a precomposed letter drawn as a copy of base and mark. As references, a correction to the base would reach every glyph built on it, and the derived and precomposed stages would not need to find the base in the outline again.

### Dots, in letters and marks

The dots below, the diaeresis below and the dot of ỵ are fixed in the patch, not in the SFDs (archive). Still open:
- The shapes of the dots above differ within a style: in italic `uni0307` is a circle, but `dotaccent` is a skewed oval; in semibold italic `dotaccent` is a four-point skewed oval (regular and semibold: four-point circles throughout).
- The dot of semibold j is 14 units left of its stem (regular −3), a flaw in the drawing of j; ĵ and ǰ put the accent on the stem (+2). Options: move the dot onto the stem, or leave it and put j's above anchor over the dot (see "Check the curated anchors").
- Regular ṇ has two overlapping dots: see "Long term: fix errors in the Libertinus SFD sources".

### Accents scaled down in precomposed letters (2026-12-18)

Some precomposed letters draw their accent as a scaled copy of the combining mark (found on `tex/precomposed_redraw_sheet.pdf`, where the composed letter beside them looks heavier): ȋ's inverted breve is U+0311 at 90% across, at full height, in all four styles (the SFD draws it in the glyph; ȏ ȓ ȗ reference U+0311 unscaled), so its legs are 10% thinner; ṧ's dot is U+0307 at 90% both ways (smaller in the italics, 96 × 86 in italic). Composed text gets the full-size marks. Find the others (the ≈ rows of `tex/precomposed_redraw_sheet.pdf` are where to start: there the accent is not an exact copy) and decide per letter: keep the designer's smaller accent, or make the precomposed letter use the combining mark.

### Rings (heavier semibold rings in the patch, 2026-11-21)

Every ring of semibold and semibold italic is redrawn in stage 2 (`font_patching_rings.py`) at 1.25 and 1.20 × the light style's stroke (`ANCHOR-MODEL-HISTORY.md`, "Heavier rings in the semibold styles"; sheet `tex/ring_draft_sheet.pdf`). Left:
- The redrawn semibold italic rings have their on-curve points at the de-slanted extremes (sheared); the designer's have them at the horizontal extrema. Decide whether to add points there.
- The degree sign ° (U+00B0) and the ring operator ∘ (U+2218) are as light as the old rings in both semibold styles (ink 1.05–1.06 × the light style's). They are not marks, but they sit beside the redrawn rings: redraw them at the same factors, or leave them.

### Commas and horns, in letters and marks (2026-11-11)

The combining commas U+0312–U+0315 and U+0326 are done (stage 3b, 2026-12-24; archive). Left:
- The horn U+031B is regular weight in semibold (1.00).
- The koronis U+0343 is a reference to `uni0313` in regular and italic, a reference to the horn in semibold (which had no mark anchor), and a horn-sized outline of its own in semibold italic. The patch curates both anchors (report, "Greek koronis U+0343" under "Comma-style marks").
- The spacing Greek and modifier signs are bolded only in part:
  - U+02BC, U+02BB, psili U+1FBF and koronis U+1FBD are about 1.11 in semibold;
  - U+1FBF and U+1FBD are 1.00 in semibold italic;
  - reversed comma U+02BD, dasia U+1FFE and varia U+1FEF are 1.00 (varia is regular's outline).
- The precomposed Greek letters reference neither combining mark: ἀ ἐ Ἀ ῤ reference U+02BC (U+1FBD in semibold italic ἀ), and italic draws its own.
- After a base letter, HarfBuzz shapes U+0343 as U+0313, its canonical equivalent, so a koronis on a letter shows the style's comma above. That comma's weight matters more than the koronis glyph.
- Options: embolden the horn and the spacing signs, or derive them from the style's own comma; make U+0343 the style's U+0313.

## Long term: fix errors in the Libertinus SFD sources

Errors in the designers' SFDs (release 7.051) that the patch may fix even where they have nothing to do with anchors. Fixes go in the patch (stage 2), not in the SFDs. Found 2026-11-30 by a scan of the four SFDs for single-point contours, open contours, tiny contours (up to 4 × 4 units) and identical references, checked against the released fonts; it is not a full audit. No open contour was found. Consistency of components (dots, rings, commas, horns) is the section above.

Visible in the released fonts, if only just:
- [ ] **∦ (U+2226), semibold italic:** the slash is drawn twice, in two slightly different positions, so it is too long and heavy. The glyph also references ∥ twice (harmless). Keep one slash.
- [ ] **Specks:** a contour about 1–2 units across, which overlap removal did not delete. Remove it.
  - semibold italic: β (359, 402), ₨ U+20A8 (289, 550), Ⅽ U+216D (612, 542), `f_t` (457, 58)
  - semibold: ₨ U+20A8 (177, 550)
  - italic: ℵ U+2135 (403, 207)
  - regular: `uniE3ED` (188, 116)
- [ ] **ƌ (U+018C), semibold and semibold italic** (found 2026-12-03, for later consideration): (1) jogs in the counter where the stem meets the bowl: the counter's curve ends at (319, 95) and a line goes back to (312, 92), a spike about 7 units into the corner, visible as a notch at high zoom; near the top (312, 348) steps to (315, 346) (semibold italic: (341, 95)→(333, 92), (393, 348)→(396, 346)); d, and ƌ in regular and italic, close cleanly. (2) An unbracketed foot: d runs from stem to serif in one curve, (444, 115) to (508, 59); ƌ comes down almost to a square corner in two curves, the last going a unit back, (434, 64)→(433, 60), and the serif top rises from 60 to 65 toward its end, 73 past the stem (d: 64). (3) Semibold italic ƌ is semibold ƌ slanted, with the roman flat foot serif, where semibold italic d has a cursive exit stroke (so ƌ below fits d only 57%). The release hints of semibold ƌ have no hstem for the foot serif (d: 28–59), which matters only at small sizes. Possible fix (stage 2): clean the jogs and bracket the foot as d's; optionally give semibold italic ƌ d's exit stroke.
- [ ] **ṇ (U+1E47), regular:** references n twice and both the dot above (lowered) and the combining dot below, so its two dots overlap.

In the sources only (the build drops them, so the fonts do not show them; worth reporting upstream):
- [ ] **Stray single points** (a contour of one point).
  - semibold: `f_f_j` (757, 444), which is why the released font and the patch start one of its contours at different points; & (−33, −84)
  - italic: `longs_h`, `longs_i`, `longs_j`, `longs_l` (463, 698), `longs_longs_i`, `longs_longs_j` (721, 698), `longs_longs_l` (711, 698)
  - regular: `uniE3EB` (280, 447)
  - semibold italic: ↂ U+2182 (718, 412)
- [ ] **Tiny contours** that the build removes: regular `uniE13B` (1923, 282), `uniE3EA` (285, 453).

To check (not known to be errors):
- [ ] `dotaccent.cap` in regular and semibold has an advance of 291, though it is a mark; every other mark has none. HarfBuzz ignores a mark's advance, so shaping is not affected.
- [ ] Alignment zones (BlueValues, used for hinting): italic's baseline zone ends at 1 in BlueValues but at 0 in FamilyBlues; semibold italic has a zone one unit tall (580–581), and its baseline zone is the only one that starts at −20 (−12 in the others).
- [ ] The SFDs' version fields are old (5.3.0, 5.1.6, 5.1.2), though the fonts are released as 7.051.

## Missing glyphs, phase 2: coverage as broad as Langscitinus, toward Gentium Plus

Survey of 2026-11-14. Coverage was counted per Unicode block with Unicode 14 data (Python's `unicodedata`), so characters added in Unicode 15 and 16 are not counted. The patched columns were counted again on 2026-12-26. Phase 1 and the approved drafts are in the archive.

### Decision: slant of the geometric modifiers in the italics

Should the geometric spacing modifiers be upright in the italic styles?
- The tone corners ˹ ˺ ˻ ˼, the shelves ˽ ˾ and the arrow ˿ are at issue, and perhaps the other geometric ones: ˪ ˫ ˯–˲, and later the tone letters ˥–˩ and Modifier Tone Letters.
- Libertinus italic slants all its spacing modifiers (tan 11.5°), and the semibold italic drafts copy italic's, so they are slanted too.
- Gentium Plus italic keeps ˹ ˺ ˻ ˼ ˿ upright and slants ˽ ˾ (and ˥ ˪). Noto Serif italic keeps all upright. Junicode italic slants them.
- Upright in semibold italic would also mean revising italic's own: designer glyphs revised on the sheet, as ɋ Ɋ ẝ Ɉ are.

### Decision: the modifier letters ᵜ ᵝ ᵞ ᵟ (drafted 2026-11-22, pending)

ᵜ ᵝ ᵞ ᵟ (U+1D5C–1D5F, in `BASE_SUPERSCRIPT_CONSONANT`) exist only in regular. They are drafted in italic, semibold and semibold italic on `tex/missing_glyphs_test_sheet.pdf` (`missing_glyphs.py`, `draft_reduced` and `draft_from_regular`), pending.
- Regular's ᵝ ᵞ ᵟ are drawn apart from β γ δ, not reduced from them: the best scaled fits miss by 25%, 69% and 22% of the ink, and ᵞ's tail is a closed teardrop, not γ's loop. ᵜ is a superscript ᴥ (U+1D25), which no style has.
- The designer's own superscripts in the other styles: italic ᵛ is regular's ᵛ slanted; semibold ᵛ is semibold's own v reduced; semibold ˤ is regular's unchanged.
- Decide for ᵝ ᵞ ᵟ between:
  - **reduced** (the main row): the style's own β γ δ, de-slanted, scaled to the box of regular's modifier at its height and side bearings, and pushed outward or inward to regular's modifier weight times the style's ᵛ over regular's ᵛ (italic 0.89, semibold 1.13, semibold italic 1.12). The italics get their own β γ δ designs (italic γ's loop).
  - **regular's** (the second row, PUA U+F640–F642 in the draft fonts): regular's modifier slanted, and pushed outward in the semibold styles by stage 3's rule. The italics then have a slanted roman design (ᵞ's teardrop).
- ᵜ has only the second recipe (regular's, slanted, pushed outward in the semibold styles): accept or redraw.
- Neither recipe gives anchors: the letters are outside `BASE_LATIN` / `BASE_IPA`, so stage 6 does not see them.
- To approve: set their entries in `DECISIONS` to `"approved"` (and, if regular's is chosen for ᵝ ᵞ ᵟ, make `draft_from_regular` their recipe), then run `run_missing_glyphs_sheet.py` and `run_patch_font.py`.

### Fat serifs in semibold ɑ ɒ ʊ ʠ

Found 2026-11-14, because ꭤ (ɑ flipped) looked wrong in the semibold styles. In both semibold styles these four IPA letters have flat slab serifs about 100 units thick. The style's Latin letters and the same letters in the lighter styles have serifs of 32–54.

| | a foot | u foot | ɑ foot | ɒ head | ʊ heads | ʠ head |
|---|---|---|---|---|---|---|
| regular | 38 | 39 | 37 | 36 | 44 | 33 |
| semibold | 39 | 46 | 102 | 103 | 98 | 104 |
| italic | 54 | 54 | 42 | 42 | 44 | 34 |
| semibold italic | – | 48 | 102 | 103 | 98–99 | 102 |

How this was checked:
- Every flat slab in every Latin and IPA base letter was measured: ink runs from the baseline, or down from the x-height, cap height or ascender, flat over at least 15 units.
- Each slab was compared with the same slab on the same glyph in the lighter style. The median ratio is 1.11 (semibold against regular) and 1.21 (semibold italic against italic).
- Flagged at 1.9× or more:
  - ɑ ɒ ʊ ʠ in both semibold styles (2.2–3.2×);
  - T Ŧ Ʈ Ⱦ (bar-end serifs), X (apex), S (terminal), f ɍ ɠ Ƃ (terminals), ƴ ʗ. These look like design (terminals and beaks), not serifs.
- The four agree in both semibold styles, so semibold italic's are probably semibold's slanted. This is a designer inconsistency, not provably a mistake. But nothing else in either semibold style has it, and Gentium Plus Bold's ɑ has an ordinary foot serif.
- Fix (suggested, deferred 2026-11-14): revise the four in both semibold styles, giving them the style's own serif (the foot of semibold a or u, the head of semibold u or q). Show them on the sheet as revisions of the designer's glyphs. Then redraft ꭤ from the revised ɑ.

### Drafted revisions of the designer's glyphs, not in the patch

Regular ɋ and Ɋ (U+F630, U+F631), semibold Ɉ (U+F632) and italic ẝ (U+F633) were revised because of problems found while drafting. The revisions are only in the draft fonts and on `tex/missing_glyphs_test_sheet.pdf`, under "revised:". To take into the patch, or drop.

### Coverage per block

| Block | assigned | patched R / I / SB / SBI | Langscitinus R | Gentium Plus R | Noto Serif R |
|---|---|---|---|---|---|
| Basic Latin, Latin-1, Latin Extended-A | 319 | full | full | 318 | full |
| Latin Extended-B | 208 | 208 / 207 / 206 / 207 | 208 | 208 | 208 |
| IPA Extensions | 96 | full | full | full | full |
| Spacing Modifier Letters | 80 | 75 / 75 / 68 / 68 | 75 | 80 | 80 |
| Combining Diacritical Marks | 112 | 112 / 112 / 110 / 110 | 111 | 108 | 112 |
| Latin Extended Additional | 256 | 256 / 253 / 252 / 252 | 256 | 256 | 256 |
| Latin Extended-C | 32 | 20 | 19 | 32 | 32 |
| Phonetic Extensions | 128 | 37 / 19 / 20 / 19 | 39 | 128 | 128 |
| Phonetic Extensions Supplement | 64 | 5 / 6 / 5 / 5 | 9 | 64 | 64 |
| Combining Diacritical Marks Supplement | 64 | 0 | 4 | 15 | 63 |
| Combining Diacritical Marks Extended | 31 | 0 | 0 | 11 | 26 |
| Modifier Tone Letters | 32 | 3 | 3 | 32 | 32 |
| Latin Extended-D | 193 | 8 | 9 | 160 | 193 |
| Latin Extended-E | 60 | 2 | 3 | 6 | 60 |
| Latin Extended-F | 57 | 0 | 0 | 8 | 57 |
| Latin Extended-G | 31 | 0 | 0 | 31 | 31 |

- Charis SIL covers the same as Gentium Plus in these blocks.
- Gentium Plus has about 420 characters in these blocks that patched regular lacks: a reasonable ceiling for a linguistics font.
- Noto Serif fills whole blocks for completeness.
- Within Latin Extended-D, Gentium has: Egyptological (A722–A72F) 14/14, medievalist (A732–A76F) 62/62, modifiers/insular/saltillo (A770–A78A) 27/27, African/phonetic (A78B–A7AF) 31/37, newer (A7B0–) 22/49.

### Langscitinus over Libertinus

The list of what to check, with dates, is in "Add/reconcile Langscitinus changes to patch"; this is how to bring the glyphs in.

Langscitinus is built on Libertinus 6.11; these fonts are 7.051. Before importing, check that outlines, weights and anchors match the 7.051 glyphs they sit beside. Wherever the patch lacks a character in the core blocks, Langscitinus lacks it too; it only adds the characters below.

- **Contour tone marks ᷄ ᷅ ᷆ ᷇ (U+1DC4–1DC7), all four styles, with mark anchors.**
  - Regular and italic look sound (zero advance, above the x-height): import.
  - Semibold and semibold italic are broken (advances 397 and 366; semibold ᷇ at y 623–801): own recipe instead, from the style's macron and acute or grave.
  - Add ᷈ ᷉ (U+1DC8–1DC9, in Gentium) by the same recipe.
  - Add all of them to `@accents` in the four `ccmp.fea` files, so that they remove the dot of i (Soft_Dotted; `i + U+1DC4` is now `.notdef`).
- **Regular only:** ᴺ ᴿ ᶑ ᶣ ᶮ ᶾ ꝺ ꭖ ꭗ ⅄ (and ᶣ ꝺ in italic too).
  - Import into regular (and italic).
  - Use own recipes in the other styles: superscripts by the existing superscript recipe, ᶑ = ɗ + ɖ's tail, ⅄ = Y turned; ꝺ (insular d) and ꭖ ꭗ are medium.
- **ₘ ₙ in semibold:** the Langscitinus semibold glyphs sit at superscript height (y 365–697), a bug. Use own recipe in semibold and semibold italic, as the style's other subscripts.
- **Cyrillic Ӆ ӆ (regular, semibold):** outside the Latin scope. Import only if wanted.
- **◌ U+25CC:** already in Libertinus.

### The missing glyphs in the core blocks, sorted

These are Latin Extended-B, Spacing Modifier Letters, Combining Diacritical Marks, Latin Extended Additional, Latin Extended-C, Latin Extended-E and Latin Extended-G.

The kinds:
- **Easy:** built from the style's own glyphs (a component, mirror, turn, scale, or an existing bar, hook or overlay mark), as the phase-1 drafts.
- **Medium:** a part the style has, fitted with a new join or cut, or new GSUB.
- **Hard:** needs drawing.
- **Import:** from Langscitinus.
- **Leave out:** neither Gentium nor Langscitinus has it.

Styles in parentheses are those that lack the character; none means all four.

**Latin Extended-B**
- ɂ (I SB SBI): easy to medium. Regular's is not a scaled ʔ (433 wide and 439 high, against ʔ's 429 and 656), so ʔ's stem has to be shortened.
- ɀ (SB): easy. z + ȿ's swash tail (semibold has ȿ).

**Spacing Modifier Letters**
- ˥ ˦ ˧ ˨ ˩: the glyphs are easy (a staff and a bar). The contour ligatures are medium: GSUB that joins sequences of tone letters into one contour, as Gentium and Charis do. Not in Langscitinus.
- ˹–˿ (SB SBI, 7): easy, drafted, pending ("Decision: slant of the geometric modifiers in the italics"). They exist in regular and italic, drawn one by one, so the draft copies the lighter style's and emboldens it.

**Combining Diacritical Marks**
- ̈́ (SB SBI): easy. The dialytika tonos of the style's ΐ ΰ (as `dotaccent.cap` comes from İ).
- ͅ (SB SBI): easy. The iota subscript of the style's ᾳ.

**Latin Extended Additional**
- ẟ (SB SBI): easy to medium. Regular's ẟ is not δ: it is wider at the top (479 against 456), and italic's likewise, so the top stroke has to be fitted.
- Ỽ ỽ (I SB SBI): medium. Regular's shape has no ready part in the other styles.
- Ỿ (I SB SBI): hard. A broad-nib pen loop, to be drawn by hand in the way ỿ was (approved 2026-12-26; `y_loop_sheet.py`, `tex/y_loop_test_sheet.pdf`): each style's own Y with a loop of few points.

**Latin Extended-C** (12; in Gentium, not in Langscitinus)
- Easy:
  - ⱺ: o + a small ring;
  - ⱹ: ɹ + ɽ's tail;
  - ⱼ: subscript j, as ᵢ;
  - ⱽ: superscript V, as the existing superscript capitals;
  - Ⱳ ⱳ: W w + the top hook of ƙ / Ⱪ;
  - Ɒ: Ɑ turned, once Ɑ exists.
- Medium:
  - Ɑ: a capital alpha, from O's bowl and a stem;
  - ⱱ: v + a right hook;
  - ⱸ: e with a notch cut in the bar;
  - Ȿ Ɀ: S Z + the swash tails of ȿ ɀ, fitted to capitals.

**Latin Extended-E** (60)
- In Gentium (5 left):
  - easy: ꬰ (ɑ + bar), ꭞ (superscript ɫ), ꭜ (superscript ɧ);
  - medium: ꭓ (Latin chi, from χ with serifs), ꭥ (Ω at small-cap size).
- In Langscitinus regular (2): ꭖ ꭗ, import into regular, medium elsewhere.
- Leave out the other 52: Teuthonista, Sakha and Americanist letters that neither Gentium nor Langscitinus has.

**Latin Extended-G** (31, extIPA additions of Unicode 14; all in Gentium, none in Langscitinus). Low priority, after Phonetic Extensions.
- Easy (mirrors and turns): 𝼁 reversed script g, 𝼂 small-cap turned G, 𝼃 reversed k, 𝼇 reversed eng, 𝼐 small-cap turned K (`k.sc`).
- Medium:
  - with a retroflex hook (ɖ ʂ ʐ have one): 𝼅 𝼈 𝼉 𝼊 𝼙 𝼚 𝼛 𝼜 𝼝;
  - with a curl, belt, double bar or fishhook: 𝼀 𝼄 𝼆 𝼋 𝼌 𝼍 𝼎 𝼏 𝼑 𝼞.
- Hard: the palatal-hook letters 𝼒 𝼓 𝼔 𝼕 𝼖 𝼗 𝼘. Libertinus has no palatal hook. Drawing it once also unlocks ᶀ–ᶎ in Phonetic Extensions Supplement.

Totals:
- Matching regular in every style (counted 2026-12-26 over the blocks of the table): 22 glyphs in italic, 32 in each semibold style. These include the subscript and superscript modifier letters ᴕ ᵅ ᵆ ᵌ ᵎ ᵔ ᵕ ᵙ ᵜ–ᵧ (Phonetic Extensions), which regular has and the others lack (semibold has ᵅ).
- In every style: Latin Extended-C (12), tone (5 + 6 marks), Latin Extended-E (7) and Latin Extended-G (31).

### Later, beyond these blocks

- Phonetic Extensions and Supplement: about 150, mostly small capitals and superscript modifier letters. Needed for Uralic and phonetic notation.
- Modifier Tone Letters (29).
- Latin Extended-D: African/phonetic, saltillo and the modifiers, and the newer letters.
- Ʝ (U+A7B2, capital J with crossed-tail), not in any style yet: when drafted, give it J's flag in the italics. Its J, `J.alt` and Ĳ forms: archive, "Capital J forms in the italics".
- Leave out: the medievalist (Junicode's field) and Egyptological letters, Combining Diacritical Marks Extended, and Latin Extended-F beyond Gentium's 8.
