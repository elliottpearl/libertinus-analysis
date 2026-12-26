# To do

The report's "To do" section (`tex/libertinus-analysis.tex`) is the short list; this file holds the details. Keep the headings here in step with the items there.

## Small capitals (opened 2026-12-24, closed 2026-12-25)

Done: stage 9g (`font_patching_smallcapaccents.py`) and `small_cap_accents` in `libertinus_features.py`: 188 of the 189 missing letters, and their capitals under `c2sc`; `tex/small_cap_accents_test_sheet.pdf`. Model: `ANCHOR-HEURISTICS.md`, "Small capitals". ǯ is left (ʒ has no small capital; nor have ɔ ə ɛ).
- Decided 2026-12-24: ż is z + dot (the designer's dot was 52 higher in the semibold styles, 14 higher in regular, 28 lower in italic). The horns of ơ ư are the designer's capitals' horns, grafted into the outline.
- Decided 2026-12-25: left as it is, possibly to fix later: the top of A. In the semibold styles the capital is round and the small capital notched; regular is notched and italic round in both (sheet, page 10).
- Decided 2026-12-25: the top edge of P, R and B is left as the designer drew it, in every style (`tex/bowl_outlines_sheet.pdf`); neither lowered nor made one curve.
- Done 2026-12-25: the left serifs of semibold italic small-cap D (and Ð Đ Ď Ḑ) are P's (stage 2, `round_d_serifs`; `tex/small_cap_d_test_sheet.pdf`).
- Done 2026-12-25: the upper left serif of semibold italic small-cap B and R, squeezed on screen by a hinting fault of the release (stage 12, `fix_serif_hints`: one hint for serif and bowl). Confirmed on screen by the user.
- **Slant of the small caps, outliers** (measured 2026-12-25 on the straight stems; O Q and the diagonal letters by the axis of the ink, against the roman). Norms: italic declared 12, capitals 11.0, small capitals 12.0; semibold italic declared 11.5, capitals 10.0, small capitals 12.0. Outliers, worst first: semibold italic small-cap H I K U Þ 10.2 (and their accented forms, Ĳ's I, the left stem of Ŋ; Ŋ's right stem 11.6); the right stem of semibold italic capital Ŋ 12.2 (left 9.9); italic capital J 9.5; italic small-cap Æ 13.0; semibold italic small-cap Æ Œ 11.1. T's left edge is 11.3, its right 12.0. C G S Z not measured reliably. Semibold italic small-cap stems: E F 101-104, R 107, B L P 110, D J T 117, I 118, H K U 123. Decided: semibold italic small-cap H I K U Þ Ŋ to 12 (stage 2, `slant.py`; `tex/slant_test_sheet.pdf`); Æ Œ in both styles left, and italic J, whose wavy stem has no clear slant.
- Decided 2026-12-25: semibold italic capital Ŋ (left stem 9.9, right 12.2; the set leans 10) is left as the designer drew it (`tex/slant_test_sheet.pdf`, page 3).
- Decided 2026-12-25: Ḑ ḑ have the comma in every style (stage 2, `comma_below_d`); the horn of italic and semibold italic Ư and its accented forms is nearer the stem (stage 2, `move_u_horn`).
- Seen, left: regular has an `A.alt` with a flagged top, which no feature reaches.
- Seen, left: in the semibold styles the designer's è é ê ò ó ô have the accent about 25-40 higher than ć ń ś.

## Small-cap kerning (opened and closed 2026-12-24)

Done: stage 9f (`font_patching_smallcaps.py`), the widths of D E Æ Œ in stage 2b, the bowl of P in stage 2; `tex/small_caps_test_sheet.pdf`. Left: Ą Ę before J touch (rare).

## Kerning (opened and closed 2026-12-24)

Done: stages 2b (`font_patching_widths.py`) and 9e (`font_patching_kerning.py`), described in `CLAUDE.md`; `tex/kerning_test_sheet.pdf`, `tex/spacing_test_sheet.pdf`, `tex/odd_letters_test_sheet.pdf`. Left as they are, by decision or as minor:
- Greek and Cyrillic kerning (decided: left for now).
- J is not spread before any capital; T T is +55 in regular and italic, +24 in the semibold styles.
- A wide mark on a lowercase letter before a capital can touch it (italic ḛ̃V; à̤A), rare.
- Letters without a decomposition that the designer did not class (ɓ ɗ ƙ …) have no kerning.
- The ink of g f touches in the italic styles, of g j in all but regular.
- Widths of ď ľ ť Ľ and the horn letters, which need their own.
- An italic letter beside an upright bracket: kerning does not cross fonts. `\textit` adds the italic correction after it (ʃ] then has a gap of 33), but nothing before: upright [ and italic ʃ overlap by 68, so write `[\kern.1em\textit{ʃ}]` or set the brackets in italic.

## Check the curated anchors in all styles, especially A–Z and a–z

(2026-11-12) Curated anchors were made style by style and at different times, and some disagree between styles about where an anchor belongs. For example, regular p has its below anchor (120, −319) under the stem, but the other styles do not. For each letter, compare the four styles' curated anchors (and the scripted ones they overrule) against the anchor model and the test sheets, and make them agree, or note why they differ.

Part of it is curation that the stem-axis rule leaves to a human (report, "Stem-axis rule" under "Patch j regular, above-anchor"):
- In italic and semibold italic, the below anchors of i, ı and l and the above anchor of m, where a curl moves the optical centre off the stem (the curled foot of i ı l, right; the arches of m). None of the existing values (the designer's i, ı and m, the curated l) is known to be reliable.
- Evidence from the precomposed glyphs, composed minus precomposed with the anchor on the stem: italic ị −14, ḷ +4 (median of the other dot-below letters +11); semibold italic ị −33, ḷ −22 (median −19, spread about ±30); italic ṁ +7, semibold italic −21.
- The ink-area centroid of the bottom zone (baseline to 100 above the stem's straight part) came within 4 units of ị and ḷ in three of four cases.
- Test sheets: `tex/stem_axis_test_sheet.pdf`, `tex/stem_angle_test_sheet.pdf`.

Semibold j: the stem-axis rule puts its above anchor on the stem, because the dot rules apply only in the italic styles, but its dot is 14 units left of the stem (see "Dots, in letters and marks" below). An above anchor of dotted j should be over the dot, as in the italic styles, unless the dot is moved. ȷ, and so ĵ and ǰ, keep the stem.

Semibold italic designer anchors still far from the candidate (moved here from the report's "Semibold italic anchor model", 2026-11-14; `ANCHOR-MODEL-HISTORY.md`, "Semibold italic"):
- Above: the bowl capitals D, B, W, 40 to 60 left of the candidate; A and X about 30 left, P 32 right; ȵ (−63), c (+39). Curate one by one. Decided on the far-anchor test sheet (2026-11-18, `tex/far_anchor_test_sheet.pdf`): R and q kept, Q and y take the candidate (Q's is O's anchor).
- Below: Æ (+123), q (+115), j (−60), C and D (±55), d (−47), A (−41). Decided 2026-11-18: r kept, t and p take the candidate, Ƣ ƣ curated (as in all styles).
- p and q below (decided 2026-11-18; on 2026-11-20 the dot below of p and q moved to the dot lookup, at the baseline, see "The dot lookup"): p takes the candidate in every style; q is on the stem's axis at the descender in every style (curated). A baseline anchor beside the descender (as in Gentium Plus and Charis SIL) was rejected: the bridge, tilde and macron below overlap the descender unless the anchor is pushed to the bowl's outer edge.
- Both italic styles: the above-anchor of f is still the candidate and the below-anchor of j the designer's; check by eye.

Left over from the curated-anchor reviews of 2026-10-29 and 2026-11-07 (the rest of those reviews has been resolved in `data/fontanchors_human/`):
- Semibold italic Ƶ U+01B5: above (312, 850) is italic's 462 − 150; the model gives (332, 873), because Ƶ's top is about 23 above the capline. Below (267, −110) matches the old bbox-centre slide; the model gives 299.
- Semibold italic below anchors without K below (−12): Y (277, −110) against the designer's 295, and others about 12 off. Invisible in practice, but adding 12 would make them consistent.
- Regular small X adjustments of 4–10 units on designer anchors (f below 136, r below 140, superscripts ʳ ʷ ʸ ᵐ ᵖ above): deliberate, or only rounding?
- Regular d below (235, −110), against the designer's 221; œ below (408, −110), against the candidate's 388; semibold e above (249, 645), against the candidate's 232.

Capitals whose anchor disagrees between styles (2026-12-25, `tex/anchor_grid_test_sheet.pdf`, page 1): the anchor's distance from the middle of the letter's ink, across the slant, K taken out; regular / italic / semibold / semibold italic. The outlier is in bold; each has the designer's own X. Semibold's zeros here are metric candidates (no designer anchor). Start with P F below in italic and V W below in semibold italic.
- [ ] P below: −20 / **−72** / 0 / +2
- [ ] F below: −35 / **−65** / 0 / −30
- [ ] V below: −7 / +3 / −16 / **+40**
- [ ] W below: +6 / +9 / −19 / **+37**
- [ ] L below: +1 / **+34** / 0 / −21
- [ ] P above: +17 / +9 / 0 / **+45**
- [ ] A above: +15 / −9 / 0 / **−30**

## Decide the remaining letters of the dot lookup (stage 9b, started 2026-11-20)

`data/dot_letters.py` lists the letters whose dot above / below is placed at the x-height / baseline reference (`ANCHOR-HEURISTICS.md` §3, "Dots"). Decided 2026-11-21 (`ANCHOR-MODEL-HISTORY.md`, "The dot lookup"): ȡ ɖ above and ʠ ƥ ỿ below added, a derived letter's inherited dot under MIN_GAP now pushed sideways like a model dot; excluded f ð ʄ ẜ ƀ ƙ ɓ ƥ ɮ above and ɉ ẜ ẝ below. Decided 2026-12-22: the open group below added (ø ȡ ȴ ȵ ȶ ȼ ɇ ɕ ɖ ɞ ɺ ɻ ʐ ʑ ʖ ⱥ ⱦ ⱨ ⱪ ⱬ), ʇ below and đ ħ ꝥ above excluded; the sheet's open group is empty. Still to decide on `tex/dot_lookup_test_sheet.pdf` (`run_dot_lookup_sheet.py`):
- ỿ in the other styles: it inherits from y once drafted (see "ỿ (U+1EFF) and Ỿ" under the missing glyphs).
- U+0329 in the dot lookup (`LINE_BELOW`): free except the italic y family and semibold p q þ ƴ ꝥ; a separate class for the line, without those letters, would allow it.

## Audit the above anchors of the vowels against their precomposed glyphs

The precomposed glyphs are many and good evidence (survey of 2026-11-07). Where the patched anchor differs from the median mark centre of the precomposed glyphs by more than 15:
- italic o +20, O +22, E −20, Y −17;
- semibold y −19, Æ −16;
- semibold italic y +29 (regular's anchor, copied), Y −58, a +18, A −15, Æ −19.

Regular O is within 12, but its marks land 16–19 left of the centre line of O.

Two cautions:
- Italic and semibold italic Y and U were curated so that shaped marks land on their axes, and their precomposed glyphs disagree by 14–58.
- The semibold italic precomposed glyphs also run 30–40 right of the anchor model for g and E.

The vowel base anchors have not changed since. With the symmetric marks on their axes (2026-11-09), the median offset of composed marks from the precomposed glyphs per letter confirms the lowercase figures (italic o +19, semibold y −18, semibold italic y +30, a +22). It also adds i: marks on ı land 12–18 right of ì í î ï in every style (regular +16, italic +18, semibold +18, semibold italic +12). The capitals were not remeasured.

O and o lean to the left, unlike most of the other humanist letters, so their optical centre at the top may lie right of the bbox midpoint. That is a reason to move their above anchors right, to weigh in the audit.

## Revise the heuristic anchors of letters with a hook, tail or stroke (clear the mark zone, not the extreme point)

This is how stage 8 moves Y away from an added part (the hook, tail or stroke of a derived letter). Now the anchor moves by how much further the added part reaches than the base letter within 120 units of the mark's axis, and a tail at the bottom takes the candidate's Y, from the letter's lowest point. Both use the extreme point, not where the marks actually come close, so most anchors get more clearance than they need and a few too little (ʛ above overlaps one mark).

Alternatives measured on 2026-11-11 with every IPA mark:
- (A) The tightest mark on the derived letter gets the base letter's tightest gap. This removes over-clearance on 83 of 148 anchors but adds clearance on 43.
- (B) The same, but only toward the glyph, with a floor of about 20, so that only over-clearance and near-collisions change.

Test sheet opened 2026-12-17 (`tex/hook_clearance_test_sheet.pdf`) for the above anchors of hooks that rise above the x-height, with o's clearance as the target: ʠ and ɠ can come down from the ascender reference to about 805–833; ƥ ƭ stay there (the hook stands over the axis); ʛ collides now (needs 693–725); ƈ ƴ ɚ ɝ are mostly over-cleared; ẚ's ring is in the zone in regular and semibold. For ɚ and ƈ a proposal with Y at the reference (a few units' tighter gap tolerated): `tex/hooked_letters_test_sheet.pdf` (ɚ the metric candidate without its hook; ƈ c's halfway rule on its hookless outline, since italic ƈ is slanted roman ƈ, not italic c).

## Write instructions for using CGJ

These are general instructions for using CGJ U+034F to block unwanted normalization. A below-mark typed after a precomposed letter that already has an above-mark is reordered and recomposed by normalization:
- ì + tilde below becomes ḭ + grave, which brings back the dot of i;
- Ǻ + dot below becomes Ạ + ring + acute.

(The ì case no longer brings back the dot: since 2026-11-27, ccmp's dot removal also covers ḭ, ị, į, which take their dotless forms before an above mark.)

There are 130 such cases among the precomposed letters. It is a decomposition problem, to be avoided with a CGJ (or a dotless base) whether or not the font has mark-to-mark positioning. The report's sections "Lowercase i with tilde below and grave above, in italic and semibold italic" and following explore it, and "Floating tones" uses CGJ for a similar reason.

The instructions should say when CGJ is needed, where it goes, and its cost: a precomposed glyph before CGJ has no below-anchor, so the below-mark falls back to a default position.

## Dot removal: decide the above-right marks (opened 2026-12-23)

Dot removal is done (2026-11-27, `ccmp_dotless`, `font_patching_dotless.py`; report, "Dot removal"). One decision is open:
- [ ] **Do the above-right marks remove the dot?** U+0315 (comma above right), U+031A (left angle above, IPA unreleased) and U+0358 (dot above right) are of combining class 232 and are in `@accents`, so they remove the dot of i and j, as in the original fonts, Gentium Plus, Junicode and Brill. Unicode's Soft_Dotted rule (SpecialCasing, `More_Above`) covers class 230 only, and Noto Serif keeps the dot under all three (STIX Two under U+0315). They sit beside the top of the letter, not over the dot, so keeping it is arguably right for linguistics notation (Americanist ejective/glottalized i̕, IPA i̚). To keep it: take `uni0315 uni031A uni0358` out of `@accents` in the four `data/fea/{style}/ccmp.fea`; they would then be skipped by the mark filtering set, so a class-230 mark after them still removes the dot. Check first where each lands on dotted i (clear of the dot?), in all four styles; U+031A: see the next section.

Decided, recorded for reference:
- x above U+033D and turned tilde U+034B remove the dot (2026-11-27); the original fonts did not.
- Left with the dot on purpose: overline U+0305 and double overline U+033F (set above the dot, not in its place); the double marks U+035D U+035E U+0360 U+0361 (class 234, spanning two letters; Unicode's rule covers class 230 only); U+0342 and U+0483 (not used on Latin i); the modifier letters ʲ ⁱ ᵢ. These marks clear the dot by 55–122 units in every style. Most comparison fonts remove it under the overline (Gentium Plus, Noto, Junicode, STIX Two) and under the double marks (Gentium Plus, Noto, Junicode, Brill), so this is a choice, not a fix.
- Closed as a misunderstanding: "a base + mark doublet or triplet should be turned into the precomposed letter by GSUB". The shaper does that, not GSUB: HarfBuzz reorders the marks canonically and composes the base with as many marks as Unicode composition allows, wherever the font has the precomposed glyph, before GSUB runs. Two above marks in the other order are not canonically equivalent and are not meant to compose (u + ̀ + ̈ is not ǜ).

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

## Left angle above U+031A (class 3): review the corner rule (opened 2026-12-03, rule 2026-12-23)

Done 2026-12-23: the corner rule (stage 7d, `font_patching_corneranchors.py`; `ANCHOR-HEURISTICS.md`, "Top-right corner") gives the lowercase stops a corner anchor in all four styles, with regular's placement (foot on the x-height, ink 100 from the letter's); semibold has a corner class (5); semibold italic's mark anchor is curated (−279, 692).
- [x] `tex/above_right_test_sheet.pdf` (`run_above_right_sheet.py`): approved 2026-12-24 (U+0315 on the consonants, U+031A on the stops, the space before the next character, U+0358 on O o).
- [x] U+0315 on capitals (T̕ K̕ Č̕ …): the lowercase rule, in the patch since 2026-12-24 (`tex/comma_capitals_test_sheet.pdf`).
- [x] Semibold marks (stage 3b, 2026-12-24, `tex/semibold_marks_test_sheet.pdf`): commas U+0312–U+0315 U+0326 at 1.21 × the light style's ink, U+031A redrawn from the light style at 1.12 × its stroke.
- [ ] Review `tex/corner_test_sheet.pdf` (`run_corner_sheet.py`): the stops against the original fonts and Gentium Plus, and the other letters in regular, semibold and semibold italic.
- [ ] The other letters: italic has corner anchors only on f and w, semibold none (U+031A is unpositioned there, as it is after any letter without an anchor). Decide whether the rule should cover more than the stops (capitals? every letter?), or whether unreleased stops are the only use worth supporting.
- [ ] Regular's designer anchors on the other letters are kept, with their outliers: ʞ (−7, 0) and Ⅎ (−22, −85) near the origin; Ь (509, 418) at x-height on a capital-height letter; Ė (519, 732), E's, puts the mark through the dot; R.alt is 200 inside the letter.

## Long term: add mark-to-mark positioning (started 2026-11-18)

Add stacking for the common above-marks in all four styles: ring, dieresis, macron, acute, grave, circumflex, caron, tilde, breve. The designer's stacked precomposed glyphs (ḕ, ṏ, ẫ, …) could supply the mark-to-mark anchors, as the precomposed capitals do for stage 4.

The use case: a user types a letter and two above marks in a chosen order and wants them stacked as typed. Two paths: (1) HarfBuzz composes the letter and the first mark where a precomposed letter exists (a + U+0308 → ä), so the second mark attaches to a precomposed letter, by mark-to-base: it needs an above anchor at stacking height (regular ä ö ü and italic ā have one; italic and semibold ä ö ü do not, and the PDF scans found italic ö̀ and ä̀ crashing into the dots); (2) with CGJ, or a letter with no precomposed form (ŋ̈̀, ɛ̃́), the first mark stays a glyph and the second needs mark-to-mark, which the fonts barely have (regular: grave and breve as first marks; semibold italic: none). Where the whole triplet has a precomposed form (u + ̈ + ̀ → ǜ), normalization takes it and the designer's glyph decides; CGJ after the letter avoids that.

Started 2026-11-18: test sheet `tex/stack_test_sheet.pdf` (`run_stack_sheet.py`, `stack_drafts.py`): the two paths in original and patched fonts and in draft fonts with two candidate stacking clearances. Open decision (clearance, per mark or not) in `ANCHOR-MODEL-HISTORY.md`, "Open decisions".

Path (1): done 2026-12-24 for lowercase letters and capitals (stage 9a, `font_patching_stacking.py`; `ANCHOR-HEURISTICS.md`, "A second above mark"; `tex/stacking_anchors_sheet.pdf`). Left out: Ľ, letters with an ascender (ď ĥ ḱ), letters with two above marks. On lowercase a double acute, breve, hook or double grave as the second mark is tight (medians 6–21; the double acute touches in semibold á, ẃ …).

Path (2): done 2026-12-24 (stage 9d, `font_patching_marktomark.py`; `ANCHOR-HEURISTICS.md`, "A second above mark on a first mark"; `tex/tilde_stacks_test_sheet.pdf`). Not covered: two below marks (d̪̥).

- [x] Kerning stops at a separate mark: done 2026-12-24 (stage 9e; "Kerning").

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

## Redraw the precomposed letters on h and k (decided 2026-12-19; sheet to be reviewed before it enters the patch)

Decided: redraw ḱ ǩ ȟ ḧ in all four styles, and regular ĥ, with the accent where the patched above anchors of h and k put it, above the ascender, in its capital form (which composed text now takes there too, see below). The decision is for these letters only; there is no wholesale redraw of precomposed letters. The list is `data/precomposed_redraw.py`.

Built, not in the patch: `src/libertinus_analysis/precomposed_redraw.py`, which `run_precomposed_redraw_report.py` uses to write the test fonts `fonts/*-patch-redrawn.otf`.

- [ ] **Elliott: review `tex/precomposed_redraw_sheet.pdf`, section 1.** It asks:
  1. Accept the redraw into the patch?
  2. Add italic ĥ? Its circumflex is above the ascender already, but 37 left of h's anchor and 14 lower, so it will not line up with the redrawn ȟ.
  3. Semibold italic ḧ ḱ ǩ are narrower than h and k (542 against 600, 552 against 570), with the letter 12 further right. Give them the width and position of h and k?
- [ ] After that, add it as a patch stage: after stage 10 (it shapes with the final anchors and ccmp) and before stage 12 (the redrawn glyphs need hints). None of these letters has an above anchor of its own, so no anchor moves.
- [ ] **In the same stage: a second above mark on the precomposed letters with an ascender** (to be fixed, Elliott 2026-12-24). ĥ + acute, ĺ + tilde, ḱ + macron have no anchor for the second mark, which collides (shown on `tex/capital_stacks_test_sheet.pdf`, page 4). Stage 9a left out ď ĥ ĺ ľ ť ǩ ȟ ḃ ḋ ḟ ḣ ḧ ḱ ḹ ṫ ẗ (and ẛ was not in its list) because many of the accents stand beside the ascender. Once ḱ ǩ ȟ ḧ ĥ are redrawn above it, give them, ĺ and ḹ the anchor by stage 9a's rule (190 above the top, on the accent's axis; the second mark flat, so add them to `ccmp`'s rule for `@accented_capitals`). To look at separately: the dot letters ḃ ḋ ḣ ḟ ṫ ẛ and ẗ, and the apostrophe carons ď ľ ť (Ľ). None occurs in the 330 LangSci books, so it can wait for the redraw.
- [ ] The other precomposed letters (sections 2 to 4 of the sheet): 271 of the 387 with one accent per side are 20 or more units off the patched anchors in some style. Undecided. Most differ by a rule (the patterns table).

Why:
- The designer put these accents in the space right of the ascender, at uneven heights. Bottom of the accent in regular (ascender top 698; the same for italic except ĥ): ḱ 511, ĥ 499, ḧ 527, ǩ and ȟ 644. Exceptions: ĥ is above the ascender (717) in italic, semibold and semibold italic, and semibold italic ḧ is just at it (699).
- The regular and italic of Brill, Gentium Plus, Noto Serif, STIX Two, Junicode and TeX Gyre Pagella put the accent above the ascender on every one of these letters they have, mostly near the middle of the letter (Gentium's ĥ is over the stem).
- No orthography was found that requires the low placement. For Esperanto ĥ designers disagree between the stem and the full width; for Skolt Sami ǩ a caron nested on the k is an accepted variant.
- Not included: ď ľ ť (the apostrophe form of the caron is the Czech and Slovak norm), and ḣ, which the dot lookup keeps low with ḃ ḋ on purpose.
- Capital form: the designer uses it on ĺ (all four styles) and ĥ (all but regular), and in the comparison fonts that have flatter capital accents (all but Noto) ĥ ȟ ḱ ǩ ĺ take them, or in roman Junicode's carons a flat form of their own. In composed text the patch does the same since 2026-12-19 (`CAPITAL-ALTERNATES.md`, "After letters with an ascender").

## Long term: audit the SFD sources for consistent component references

Do this across the four styles, and perhaps redraw or redefine components for consistency.

### Copies that could be references

These are glyphs that copy another glyph's splines: a derived letter drawn as a copy of its base, or a precomposed letter drawn as a copy of base and mark. As references, a correction to the base would reach every glyph built on it, and the derived and precomposed stages would not need to find the base in the outline again.

### Dots, in letters and marks

Fixed in the patch, not in the SFDs (stage 2, `font_patching_dotoutlines.py`, 2026-11-21; `ANCHOR-MODEL-HISTORY.md`, "Dot outlines"):
- The precomposed dot-below letters reference the dot above, moved below the letter (`uni0307` in regular and semibold, the spacing `dotaccent` in italic and semibold italic). The exceptions are ṃ (and regular ṇ), which reference the combining dot below `dotbelowcomb`, of another size: regular 100 against 108, italic 98 against 110, semibold 124 against 109, semibold italic 120 against 122. The patch gives U+0323 and ṃ's dot the outline of U+02D9, so composed and precomposed dots below now match in size and shape.
- The diaeresis below U+0324 is two `dotbelowcomb` 198 apart in every style, but the precomposed ṳ is built from a diaeresis (`uni0308`, or the spacing `dieresis` in italic), with smaller dots. The patch gives U+0324 the outline of U+0308.
- The dot of ỵ in the italics kept the roman offset from ạ's dot, leaving a gap of 14 to the italic tail. The patch moves it right (italic +52, semibold italic +12).

Still open:
- The shapes of the dots above differ within a style: in italic `uni0307` is a circle, but `dotaccent` is a skewed oval; in semibold italic `dotaccent` is a four-point skewed oval (regular and semibold: four-point circles throughout).
- The dot of semibold j is 14 units left of its stem (regular −3), a flaw in the drawing of j; ĵ and ǰ put the accent on the stem (+2). Options: move the dot onto the stem, or leave it and put j's above anchor over the dot (see "Check the curated anchors" above).
- Regular ṇ references both dots and n twice, so its two dots overlap.

### Accents scaled down in precomposed letters (2026-12-18)

Some precomposed letters draw their accent as a scaled copy of the combining mark (found on `tex/precomposed_redraw_sheet.pdf`, where the composed letter beside them looks heavier): ȋ's inverted breve is U+0311 at 90% across, at full height, in all four styles (the SFD draws it in the glyph; ȏ ȓ ȗ reference U+0311 unscaled), so its legs are 10% thinner; ṧ's dot is U+0307 at 90% both ways (smaller in the italics, 96 × 86 in italic). Composed text gets the full-size marks. Find the others (the ≈ rows of `tex/precomposed_redraw_sheet.pdf` are where to start: there the accent is not an exact copy) and decide per letter: keep the designer's smaller accent, or make the precomposed letter use the combining mark.

### Rings (heavier semibold rings in the patch, 2026-11-21)

Every ring of semibold and semibold italic is redrawn in stage 2 (`font_patching_rings.py`) at 1.25 and 1.20 × the light style's stroke (`ANCHOR-MODEL-HISTORY.md`, "Heavier rings in the semibold styles"; sheet `tex/ring_draft_sheet.pdf`). Left:
- The redrawn semibold italic rings have their on-curve points at the de-slanted extremes (sheared); the designer's have them at the horizontal extrema. Decide whether to add points there.
- The degree sign ° (U+00B0) and the ring operator ∘ (U+2218) are as light as the old rings in both semibold styles (ink 1.05–1.06 × the light style's). They are not marks, but they sit beside the redrawn rings: redraw them at the same factors, or leave them.

### Commas and horns, in letters and marks (2026-11-11)

- Done 2026-12-24 (stage 3b) for U+0312–U+0315 and U+0326; the rest of this list is open. In the designer's semibold and semibold italic the combining commas are drawn at the lighter style's weight. U+0312–U+0315 have 0.98 to 1.05 times the ink of regular's (or italic's), and semibold's comma below U+0326 has 0.91, where the designer's own semibold comma and quotes have 1.21 to 1.27.
- The horn U+031B is regular weight in semibold (1.00).
- The koronis U+0343 is a reference to `uni0313` in regular and italic, a reference to the horn in semibold (which had no mark anchor), and a horn-sized outline of its own in semibold italic. The patch curates both anchors (report, "Greek koronis U+0343" under "Comma-style marks").
- The spacing Greek and modifier signs are bolded only in part:
  - U+02BC, U+02BB, psili U+1FBF and koronis U+1FBD are about 1.11 in semibold;
  - U+1FBF and U+1FBD are 1.00 in semibold italic;
  - reversed comma U+02BD, dasia U+1FFE and varia U+1FEF are 1.00 (varia is regular's outline).
- The precomposed Greek letters reference neither combining mark: ἀ ἐ Ἀ ῤ reference U+02BC (U+1FBD in semibold italic ἀ), and italic draws its own.
- After a base letter, HarfBuzz shapes U+0343 as U+0313, its canonical equivalent, so a koronis on a letter shows the style's comma above. That comma's weight matters more than the koronis glyph.
- Options: embolden the combining commas (as stage 3's `embolden()` does for the marks it copies), or derive them from the style's own comma; make U+0343 the style's U+0313.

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
- [ ] **ṇ (U+1E47), regular:** references n twice and both the dot above (lowered) and the combining dot below, so its two dots overlap (also under "Dots, in letters and marks" above).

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

Already fixed in the patch (stages 2 and 3):
- italic ɍ (U+024D): a stray reference to Ĳ and to two acutes
- semibold ɭ (U+026D): a regular-weight stem
- semibold U+0358–U+0363: copies of the capital accents
- U+0323, U+0324, ṃ: dots unlike the precomposed letters' dots; italic and semibold italic ỵ: the dot's position
- the rings of semibold and semibold italic: no heavier than the light style's

## Missing glyphs, phase 2: coverage as broad as Langscitinus, toward Gentium Plus

Survey of 2026-11-14. Coverage was counted per Unicode block with Unicode 14 data (Python's `unicodedata`), so characters added in Unicode 15 and 16 are not counted.

### Done (phase 1)

- **Drafts in the patch** (stage 2, `data/draft_glyphs/`, approved 2026-11-14):
  - italic (16): Ʌ Ɇ Ɉ Ɋ ɋ Ɍ Ɏ ɏ Ỻ ỻ Ɱ Ɐ ꝥ ꞓ ꭒ Ⅎ;
  - semibold (17): the same without Ɉ, plus ẜ ẝ;
  - semibold italic (18): the same plus Ɉ ẜ ẝ.
- **Revised designer glyphs** (stage 2): semibold ɭ; ʅ (all styles); italic ɍ; U+E27F ɿ with descender; U+034F CGJ.
  - The sheet also carries revisions that are not in the patch: regular ɋ and Ɋ (U+F630, U+F631), semibold Ɉ (U+F632), italic ẝ (U+F633).
- **Marks** (stage 3): about 45 in semibold, 63 in semibold italic, from U+0332–036F; semibold U+0358–0363 replaced.
- **Ʉ** (approved 2026-11-14): U with the style's own U+0336 across both stems, placed as in regular's Ʉ; the recipe reproduces regular's at 0.2% mismatch.
  - It is in `BASE_LATIN`, `BASE_CAP`, `@capitals` (all four styles) and `data/derived_letters.py` (from U, above and below).
  - It inherits U's anchors in every style. Regular's own Ʉ had no anchors before.
- **Phase 2 drafts of 2026-11-14.** None of these is in Langscitinus.
  - ꭤ (all four styles), approved: ɑ flipped top to bottom in de-slanted coordinates (`flipped()`). Gentium's ꭤ is its ɑ flipped (0.1% mismatch; rotated: 74%). In `BASE_LATIN`; stage 6 gives it the candidate (x-height).
  - ⱻ (all four styles), approved: `e.sc` turned (`turned()`). In `BASE_LATIN`; stage 6 gives it the candidate (small-capital height).
  - ˪ ˫ ˯–˸ (12, semibold and semibold italic), approved; ˹–˿ (7) pending. The lighter style's outline, pushed outward as stage 3 pushes the above marks it copies (`draft_modifier()`).
    - ˹–˿ wait for the decision below ("Slant of the geometric modifiers in the italics").
  - ꭤ in the semibold styles inherits the fat foot serif of the designer's ɑ (see "Fat serifs in semibold ɑ ɒ ʊ ʠ" below).
    - The designer's own semibold modifiers have 1.0–1.25 times the ink of the lighter style's; this gives about 1.12.
    - `copied()`, which pushes out by the stems' difference, gave 1.7–2.9 times, so it is not used.
- The sheet's "All drafts in context" now lists, under "revised:", the designer's glyphs revised because of problems found while drafting: regular ɋ Ɋ, italic ẝ, semibold Ɉ. These revisions are only in the draft fonts (PUA U+F630–F633), not in the patch.

### Coverage per block

| Block | assigned | patched R / I / SB / SBI | Langscitinus R | Gentium Plus R | Noto Serif R |
|---|---|---|---|---|---|
| Basic Latin, Latin-1, Latin Extended-A | 319 | full | full | 318 | full |
| Latin Extended-B | 208 | 208 / 206 / 205 / 206 | 208 | 208 | 208 |
| IPA Extensions | 96 | full | full | full | full |
| Spacing Modifier Letters | 80 | 75 / 75 / 56 / 56 | 75 | 80 | 80 |
| Combining Diacritical Marks | 112 | 112 / 112 / 110 / 110 | 111 | 108 | 112 |
| Latin Extended Additional | 256 | 256 / 252 / 251 / 251 | 256 | 256 | 256 |
| Latin Extended-C | 32 | 19 | 19 | 32 | 32 |
| Phonetic Extensions | 128 | 37 / 19 / 20 / 19 | 39 | 128 | 128 |
| Phonetic Extensions Supplement | 64 | 5 / 6 / 5 / 5 | 9 | 64 | 64 |
| Combining Diacritical Marks Supplement | 64 | 0 | 4 | 15 | 63 |
| Combining Diacritical Marks Extended | 31 | 0 | 0 | 11 | 26 |
| Modifier Tone Letters | 32 | 3 | 3 | 32 | 32 |
| Latin Extended-D | 193 | 8 | 9 | 160 | 193 |
| Latin Extended-E | 60 | 1 | 3 | 6 | 60 |
| Latin Extended-F | 57 | 0 | 0 | 8 | 57 |
| Latin Extended-G | 31 | 0 | 0 | 31 | 31 |

- Charis SIL covers the same as Gentium Plus in these blocks.
- Gentium Plus has about 420 characters in these blocks that patched regular lacks: a reasonable ceiling for a linguistics font.
- Noto Serif fills whole blocks for completeness.
- Within Latin Extended-D, Gentium has: Egyptological (A722–A72F) 14/14, medievalist (A732–A76F) 62/62, modifiers/insular/saltillo (A770–A78A) 27/27, African/phonetic (A78B–A7AF) 31/37, newer (A7B0–) 22/49.

### Langscitinus over Libertinus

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
- Ʉ (I SB SBI): easy, approved and in the patch.
- ɂ (I SB SBI): easy to medium. Regular's is not a scaled ʔ (433 wide and 439 high, against ʔ's 429 and 656), so ʔ's stem has to be shortened.
- ɀ (SB): easy. z + ȿ's swash tail (semibold has ȿ).

**Spacing Modifier Letters**
- ˥ ˦ ˧ ˨ ˩: the glyphs are easy (a staff and a bar). The contour ligatures are medium: GSUB that joins sequences of tone letters into one contour, as Gentium and Charis do. Not in Langscitinus.
- ˪ ˫ ˯–˿ (SB SBI, 19): easy; ˪ ˫ ˯–˸ approved and in the patch, ˹–˿ pending (slant). They exist in regular and italic, drawn one by one (only ˳ ˲ ˵ ˷ repeat another glyph's outline), so the draft copies the lighter style's and emboldens it.

**Combining Diacritical Marks**
- ̈́ (SB SBI): easy. The dialytika tonos of the style's ΐ ΰ (as `dotaccent.cap` comes from İ).
- ͅ (SB SBI): easy. The iota subscript of the style's ᾳ.

**Latin Extended Additional**
- ẟ (SB SBI): easy to medium. Regular's ẟ is not δ: it is wider at the top (479 against 456), and italic's likewise, so the top stroke has to be fitted.
- Ỽ ỽ (I SB SBI): medium. Regular's shape has no ready part in the other styles.
- Ỿ ỿ (I SB SBI): hard. A broad-nib pen loop; see the ỿ notes below.

**Latin Extended-C** (13; in Gentium, not in Langscitinus)
- Easy:
  - ⱻ: `e.sc` turned (approved, in the patch);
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
- In Gentium (6):
  - easy: ꬰ (ɑ + bar), ꭤ (ɑ flipped; approved, in the patch), ꭞ (superscript ɫ), ꭜ (superscript ɧ);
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
- Matching regular in every style: 24 glyphs in italic, 46 each in the semibolds. These include the subscript and superscript modifier letters ᴕ ᵅ ᵆ ᵌ ᵎ ᵔ ᵕ ᵙ ᵜ–ᵧ (Phonetic Extensions), which regular has and the others lack.
- In every style: Latin Extended-C (13), tone (5 + 6 marks), Latin Extended-E (8) and Latin Extended-G (31).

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

### Capital J forms in the italics

Found 2026-11-15, in the review of the report's "Precomposed characters" section: stage 9 cannot fit Ĵ to J in the italics (italic 65%, semibold italic 64%). In both italics, J (U+004A) has a tilde-like flag at the top and a short crossbar on the stem. `J.alt` has a flat top serif, and so does the J of the ligature Ĳ (U+0132, also `I_J` and `IJacute`).

| | J | Ĵ | Ɉ (draft) | Ĳ |
|---|---|---|---|---|
| italic | flag, tail to −200 | flag, J moved 47 left, tail only to −166 | flag (J's) | flat (`J.alt`) |
| semibold italic | flag, tail to −164 | **flat**: Ĳ's J, tail to −196, no crossbar | flag (J's) | flat |

- Ɉ already follows J: the draft keeps J's flag, and the candidate made from Ĳ's J was rejected (`missing_glyphs.py`, `draft_J_bar`).
- Italic Ĵ: done 2026-12-24 (stage 2b, rebuilt from J; it inherits J's below anchor). Semibold italic Ĵ: done the same day (stage 2b, J with `circumflex.cap`; `tex/odd_letters_test_sheet.pdf`). The table shows the released fonts.
- Leave Ĳ as it is: a ligature, with its own J.
- Ʝ (U+A7B2, capital J with crossed-tail), not in any style yet: when drafted, give it J's flag in the italics.

### Later, beyond these blocks

- Phonetic Extensions and Supplement: about 150, mostly small capitals and superscript modifier letters. Needed for Uralic and phonetic notation.
- Modifier Tone Letters (29).
- Latin Extended-D: African/phonetic, saltillo and the modifiers, and the newer letters.
- Leave out: the medievalist (Junicode's field) and Egyptological letters, Combining Diacritical Marks Extended, and Latin Extended-F beyond Gentium's 8.

### ỿ (U+1EFF) and Ỿ, in italic, semibold and semibold italic

The loop should be drawn as a broad-nib pen stroke, as Noto Serif's and Junicode's are, while respecting the counter of regular's ỿ. Components, the method of the drafts, do not work for it.
- First attempts (2026-11-14, `pen_stroke.py`, `draft_y_pen` in `missing_glyphs.py`) show that no fixed nib angle fits. Libertinus's y descender is nearly a hairline (43 in regular, against o's 34 and 88), so a fixed nib draws either a nearly monoline loop or a heavy one.
- The pen has to turn along the stroke: steep where it leaves the descender, at o's stress round the bottom, and along the return stroke at the end.
- Open: that pen twist, and which part of regular's counter to keep (its teardrop shape, its size, or the loop's overall size).
