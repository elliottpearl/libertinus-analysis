# To do

Open items only. What is closed or decided is in `TODO-ARCHIVE.md`; when an item closes, move it there with its date.

Every revision of this file updates both the section it concerns (the details) and "At a glance" (every open item once, by who acts next). The report has no to-do list since 2026-12-26.

## At a glance

Waiting for Elliott (a review or a decision):
- **Rules for the remaining hand-set base anchors** (Æ R ʀ S g t ʒ Ʒ ɮ …), and B P above to choose: `tex/anchor_rules_sheet.pdf` ("Check the curated anchors").
- **Anchors kept by hand** (g t ʀ ɽ ʐ Æ, Ƣ ƣ ƴ): agreed? (the same section)
- **References in the SFDs for copied letters:** which to use: exact copies (recommended: all), near copies, letters drawn differently in some styles, and semibold italic's widths ("Copies that could be references").
- **Tone letters ˥–˩:** separate bars only, or joined contours too ("Add/reconcile Langscitinus changes").
- **Missing glyphs:** the fat serifs of semibold ɑ ɒ ʊ ʠ (deferred) ("Missing glyphs, phase 2").

Ready to work on:
- **Curated anchors:** m above in the italics, ȵ above in semibold italic, and the small leftovers ("Check the curated anchors").
- **Langscitinus:** contour tone marks, a few letters, and its anchor and kerning changes to check ("Add/reconcile Langscitinus changes").
- **Shear of the italic marks:** the asymmetric marks ("Check the consistency of the shear").
- **SFD references as a check of `fit_base`** ("Read the designer's accent offsets from the SFD references"); low priority.

Deferred:
- **Greek and Cyrillic** after the Latin changes: macron heights, accents not snapped sideways, capital breve, missing anchors, widths ("Greek and Cyrillic: what the Latin decisions leave inconsistent").
- **Horned letters:** the semibold horn's place on Ơ ơ, and the wider o and u in italic; a redraw ("Horned letters: drawings").
- **Double grave after T V W Y and other tall letters:** kerning, until a pair turns up in a real text ("Kerning before a double grave").

Long term: component references in the SFD sources; what is left of the errors in the SFD sources; missing glyphs, phase 2; italic letters with roman feet (ƌ ʉ ƙ ɲ …), an opportunity to redraw them with cursive strokes.

## Horned letters: drawings

The widths, accents and hooks are done (2026-12-30, archive). Not on that sheet, since they need a redraw:

- The semibold horn of Ơ ơ is regular's, at regular's place, though the bowl is wider: 22 to 28 further in.
- The o and u of the italic horned letters are wider than the plain ones: ơ ư about 28, Ơ Ư about 20; semibold Ư 20, semibold italic ơ 10.

## Precomposed letters: what is left

Every letter: `tex/precomposed_redraw_sheet.pdf`. The accents are snapped to the anchors, and no difference from them is open since 2026-12-31 (Ḳ and Ǣ were the last); a new one would be listed first. A difference that stays on purpose goes in `LEFT` (`data/precomposed_redraw.py`).


## Greek and Cyrillic: what the Latin decisions leave inconsistent

Opened 2026-12-30. Elliott takes these scripts up separately; nothing here is decided. The patch has changed Latin letters, and the Greek and Cyrillic letters with the same form keep the release's drawing. Measured on the patched fonts against the Latin twin (dx from the middle of the letter, across the slant; plus is right of the twin's accent). The four figures are regular, italic, semibold, semibold italic.

- [ ] **Height of the macron.** Latin has one height per style since 2026-12-30: capitals 723, 743, 740, 741; lowercase 518, 538, 535, 536.
  - Ӣ 713, 718, 730, 716; Ӯ 713, 765, 730, 720.
  - Ᾱ 705, 725, 722, 723; Ῑ 708, 728, 725, 726; Ῡ 699, 719, 716, 717.
  - Lowercase: only italic is off, ӣ 499 and ӯ 570. ᾱ ῑ ῡ are within 4.
- [ ] **Accents not snapped sideways.** Latin accents were snapped to the anchors (2026-12-27 to 2026-12-31, `SHIFT`); their Cyrillic and Greek twins were not. Where they are 20 or more apart:
  - Ѐ, against È: 23, 25, 21 in regular, italic, semibold.
  - ё against ë: −22 in italic. It was the same as ë in every style of the release; now it differs by 5 to 22.
  - Ё against Ë: 45 in semibold italic (71 in the release).
  - ї against ï: −24 in semibold, 34 in semibold italic.
  - Ӑ against Ă: −30 in semibold italic; ӑ against ă: −24 in italic. Ӗ against Ĕ: −21 and −24 in italic and semibold italic. Ӓ against Ä: 20 in semibold.
  - Ϋ against Ÿ: 28 in semibold italic.
  - ӓ ӧ and ї were exact twins of ä ö ï in some styles and are now 1 to 13 apart there.
- [ ] **Weight and shape of the capital accents** in the semibold styles (stage 3c, 2026-12-28): done for Ѐ Ѓ Ќ Ѝ Ѷ Ӳ and Ᾰ Ῐ Ῠ, which have the Latin accents. Not for the Cyrillic breve, a drawing of its own (Ӑ Ӗ are the ones measured; Й Ў Ӂ to be checked), nor for the Greek tonos, varia and breathings.
- [ ] **No anchors on the lookalikes.** А В Е К М Н О Р С Т Х а е о р с у х and Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ ο ν have no above or below anchor in the release or the patch (exception: К in regular), so a combining mark on them is not placed: а́ е́ о́, as in Russian stress marks. Only 6 to 15 Cyrillic letters per style have an anchor in the main lookup. The Latin twins' anchors could be inherited, as stage 8 does for derived letters. К in regular has the release's anchors, 13 and 19 right of K's.
- [ ] **Widths and kerning.** Semibold italic's Latin letters had their widths and side bearings normalized (stage 2b); the twins keep the release's (Μ М, Ρ Р, Χ …: "Copies that could be references", item 4). Kerning of both scripts was left out on 2026-12-24 (archive, "Kerning").
- Checked, no difference: the round dots of the italic styles (2026-12-29) and the dots of ј and і follow Latin already; the comma below, the hook above and the horn occur only in Latin.

## Check the curated anchors in all styles, especially A–Z and a–z

Curated anchors were made style by style and at different times, and some disagree between styles about where an anchor belongs. For each letter, compare the four styles' curated anchors (and the scripted ones they overrule) against the anchor model and the test sheets (`tex/curated_latin_test_sheet.pdf`), and make them agree, or note why they differ.

### Test sheet of the curated anchors (opened 2026-12-31)

147 of the 283 curated anchors became rules (`ANCHOR-MODEL-HISTORY.md`, "Curated anchors made into rules"). The rest were on `tex/curated_check_test_sheet.pdf`; its part 1 is approved and in the patch (18 of 19 proposals; ʐ withdrawn), and since 2027-01-01 parts A and B of `tex/curated_part2_test_sheet.pdf` and section 1 of `tex/curated_part3_test_sheet.pdf` (not D above), which leaves 40.
- [ ] `tex/anchor_rules_sheet.pdf` (redone 2027-01-01: each rule as "which part, which centre", and tested on the outlines of six other fonts). Nothing of it is in the patch. If all is approved, 17 of the 40 curated base anchors stay. No rule is to cut a letter at a fixed fraction.
  - At most 12: ʀ above as R; Z ʐ above as z; g above, balance point; S above, storey halfway; t below, its foot; S below, middle of the ink.
  - Visible: Æ above, upper part (regular 10 left, the others 17 to 22 right); R above, upper storey, and below, balance point (italics); B below, middle of the ink; g ʒ Ʒ ɮ below, halfway to the lowest point (ɮ replaces the rule approved the same day); x X y below, the designer's anchors deleted for the metric rule.
  - To choose, B P above: the upper storey as R (recommended, for continuity), or the middle of the letter, which the other fonts have.
  - Italic Ʒ below and ɖ ʔ ʕ above: the height by a script. Nothing moves.
  - By hand: D; ɽ ƴ above; Ƣ ƣ below. ɽ italic is 28 right of the middle, where the other fonts are not: look at it next.
- [ ] The test fonts of part 2 and part 3 (`*-curatedpart2.otf`, `*-curatedpart3.otf`) are no longer needed: delete them once the sheets, PDFs and fonts are committed.
- [ ] `intervals` (`font_patching_inherit.py`) and `_crossings` (`font_patching_derivedanchors.py`) miss a stroke where the line passes exactly through a node (`< 0` instead of a half-open test). Not fixed, because the fix moves inherited anchors: regular Ƙ above 22 left (339 → 317, off the middle of the ink, where semibold Ƙ is on it), semibold italic ɲ below 24 right (224 → 248) and above +3, +6; regular ȡ ɕ, semibold Ƥ, semibold italic Ƶ by 1. Decide Ƙ and ɲ first (tested 2027-01-01).
- [ ] ɀ has no anchors, and no glyph in semibold.
- [ ] Mark anchors (112 curated, not checked): many comments give a fixed height of the mark's foot or top; a table of heights with the mark-axis rule might replace them.

### Letters the stem-axis rule leaves to a human

(Report, "Stem-axis rule" under "Patch j regular, above-anchor".)
- In italic and semibold italic, the above anchor of m, whose arches move the optical centre off the stem. The designer's value is not known to be reliable. (i ı l below: decided 2026-12-27, `ANCHOR-MODEL-HISTORY.md`.)
- Evidence from the precomposed glyphs, composed minus precomposed with the anchor on the stem: italic ṁ +7, semibold italic −21.
- Test sheets: `tex/stem_axis_test_sheet.pdf`, `tex/stem_angle_test_sheet.pdf`.

### Semibold italic designer anchors far from the candidate

(`ANCHOR-MODEL-HISTORY.md`, "Semibold italic".) Curate one by one. These still have the designer's X (checked 2026-12-26 in `data/anchor_provenance/`); the others that were listed here are decided and archived.
- [ ] Above: B, 52 left of the candidate; ȵ (−63).

### Left over from the curated-anchor reviews of 2026-10-29 and 2026-11-07

- [ ] Stem check of the derived letters (`DERIVED-LETTERS.md`, "Stem-midline check"), semibold italic: ɩ below is 44 right of its stem, more than i ı l (26 to 35); l and the letters on it above are 7 to 9 right, because stages 7b and 8 measure the stem differently. Neither has been looked into.
- Semibold italic Ƶ: proposed on the test sheet.
- [ ] Semibold italic below anchors without K below (−12): about 12 off (Y, listed here before, has the stem-axis rule since 2026-12-26). Invisible in practice, but adding 12 would make them consistent.

## Add/reconcile Langscitinus changes to patch: tone letters, contour tone marks, … (opened 2026-12-23)

Langscitinus (`../langscitinus`, copy in `fonts/LangscitinusSerif-*`, commit 4116197 of 2026-11-30) is Libertinus 6.11 patched book by book for Language Science Press. Go through its commit log and take over, or deliberately reject, each change that the patch does not already cover. Use the OTFs for what Langscitinus does and its SFDs for what LangSci edited (CLAUDE.md). Langscitinus is not a reference for anchoring behaviour; take its outlines and coverage, and give every added glyph anchors by the patch's own stages. Drafted glyphs go through the missing-glyphs sheet as usual (`run_missing_glyphs_sheet.py`).

Characters Langscitinus has and the patched fonts lack (cmap, 2026-12-23):
- [ ] **Chao tone letters ˥ ˦ ˧ ˨ ˩ (U+02E5–02E9)**: regular only (commit 4116197, "built the five IPA tone symbols", for Ponsonnet). None of the four patched styles has them. Langscitinus has no contour GSUB: ˥˩ is two separate bars. Gentium Plus, Noto Serif and Brill join sequences into one contour (Noto and Brill by ligature glyphs uni02E502E9 …, Gentium by segments uni02E5.1 compTnLtrSeg31 uni02E9.rstaff). To decide: draw the bars in all four styles, and whether to add the contour feature (which approach, which sequences: 2 and 3 levels at least) or leave contours to the separate bars. Also the left-stem tone letters U+A712–A716, which Gentium has.
- [ ] **Contour tone marks U+1DC4–1DC7** (macron-acute, grave-macron, macron-grave, acute-macron): all four Langscitinus styles (added 2025-12-16, anchor classes fixed 2026-11-30 for Pratchett). Also consider U+1DC8 U+1DC9 U+1DCB U+1DCC, which Gentium, Noto and Brill have. When added, put them in `@accents` of `data/fea/ccmp.fea` (dot removal) and decide their `.cap` forms.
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

- Done 2026-12-28 (stage 3c): the semibold italic capital forms of circumflex, caron, breve and inverted breve, and the other capital accents, lean 11.5° now; the 8.5–9.0 in the table are the release's.
- `dotaccent.cap` and the italic `dieresis.cap` are round since 2026-12-29 and have no shear (the table has the older drawings).
- Still to measure: the asymmetric marks (grave, acute, double acute, hook, commas), which need another method than mirror symmetry (e.g. the shear that maps the combining form onto the `.cap` form, or the stroke axis); the below marks; the spacing accents (U+02C6 …) and the modifier letters.
- Method (not in the repo): sample the outline, and for each shear s find the mirror asymmetry of x − s·y about the box's middle (mean nearest-point distance); the best s, as an angle. A round dot has no shear to measure.

## Kerning before a double grave (deferred 2026-12-29)

- [ ] The double grave U+030F on a short letter still touches T V W Y and other tall letters before it in some pairs (Vȉ, Tə̏, Yz̏). Left until they turn up in a real text; f ʃ ʄ are done (archive), and `font_patching_gravekern.py` takes other first letters in `FIRST`.

## Read the designer's accent offsets from the SFD references (opened 2026-11-21; low priority since 2026-12-29)

- [ ] The SFDs build most precomposed glyphs from references, which record the designer's exact placement of base and accent. They could check `fit_base`'s shifts (where the base stands inside the glyph). As evidence for stage 4 they matter less now that the model places the accents. Counts and cautions: `ANCHOR-MODEL-HISTORY.md`, "Open decisions".

## Long term: audit the SFD sources for consistent component references

Do this across the four styles, and perhaps redraw or redefine components for consistency.

### Copies that could be references

These are glyphs that copy another glyph's splines: a derived letter drawn as a copy of its base, or a precomposed letter drawn as a copy of base and mark. As references, a correction to the base would reach every glyph built on it, and the derived and precomposed stages would not need to find the base in the outline again.

Elliott is open to revising the SFDs for this (2026-12-28), above all where the glyph does not change its appearance.
- **Survey of 2026-12-28**, the 497 accented Latin letters (U+00C0–024F, U+1E00–1EFF) by their foreground layer:

  | | references only | references and an outline of their own | no reference |
  |---|---|---|---|
  | regular | 408 | 64 | 25 |
  | italic | 407 | 59 | 31 |
  | semibold | 418 | 60 | 19 |
  | semibold italic | 298 | 171 | 28 |

- **Where to start:** semibold italic, where about 110 more letters than in the other styles have an accent (or the letter: ñ ń ṅ ṫ …) drawn into the glyph. In all styles the double accents (Vietnamese, ḗ ṓ ǘ …) and ĩ ī ĭ ȋ. Those without any reference are mostly letters joined to a cedilla, ogonek or horn, which must stay outlines.
- **Not counted yet:** which of the drawn accents are exact copies of a mark (no change in appearance) and which differ a little.
- **Where it would go in the pipeline.** Now the patch builds the font from the unmodified SFD in memory and edits the compiled font, in which references are already resolved to outlines. A reference helps only edits made before the build, so it needs a new step: a reviewed list of references (glyph, base, offset, width), applied to a temporary copy of the SFD before `build.py` reads it. The release's SFDs stay as they are; where a `*-patch.sfd` is saved does not matter much (Elliott, 2026-12-29). What matters is which references to use.

**Letters of two scripts, or two letters of one form** (survey of 2026-12-29: Latin, Greek, Cyrillic and IPA lookalikes, and every pair of glyphs of nearly the same size, by the greatest distance between outlines, in units). Most are references already: in regular, Α А Β В С Η Н Ι І Κ Μ М Ν Ο О Ρ Р Τ Т Χ Х Υ Ү Ζ, а с е і ј о р ѕ х у. The rest:

- [ ] **1. Exact copies, no visible change: use a reference for all (recommended).**
  - regular: Ε from E, Ѕ from S, Ӕ from Æ, and the w in ŵ ẁ ẃ ẅ ẇ ẉ ẘ
  - italic: Α from A, Μ from M, п from n, and the letter in Ė Ḑ
  - semibold: the r in ɍ
  - semibold italic: Α from A, Ν from N (keep its width for now, see 4), Ɩ from l, ℎ from h, ǁ from ǀ, and the letter in ñ ń ņ ň ŉ ǹ ṅ ṇ ṉ ṋ ǌ, ť ț ṫ ṭ ṯ ṱ ẗ, ḿ ṁ
- [ ] **2. Nearly the same, probably drift: decide which drawing wins.** ϴ and Ɵ (7 to 8, every style); Ң and Ⱨ (8 regular, 6 italic); ε and ɛ (1 semibold, 3 semibold italic; a reference in regular, 14 apart in italic); ι and ɩ in semibold italic (12; references in the light styles); ə and ǝ in italic (14; references elsewhere).
- [ ] **3. A reference in some styles, another drawing in others: these would change visibly, so decide by eye on a sheet.**
  - semibold italic і ј р х (56 to 72 from i j p x) and semibold і ј р (22 to 23); all are references in the light styles
  - Ү (43 to 56 from Y) in all but regular; Ӏ in italic (70) and semibold italic (46); italic Г (24 from Γ)
  - Ð Đ Ɖ, the same form: Đ is a reference only in semibold, Ɖ only in regular
- [ ] **4. Semibold italic: references with another width.** 32 of 47 Greek, Cyrillic and Latin letters that are a single reference have another advance width than the letter they reference: Μ М 905 against M 837, Ρ Р 637 against P 522, Ζ 715 against Z 598, Χ 769 against X 679, Ѕ 504 against S 454, Ν (an outline) 809 against N 742. The light styles have none but Σ ϳ. So a reference does not carry the spacing. Probably old widths, as the accented Latin letters had (stage 2b); the offset of each reference is not checked yet.
- **Leave as they are:** К к Λ Л Φ Ф ν υ σ Ϲ α ɑ γ ɣ ɸ φ β ß are different drawings in every style; ʜ ʙ in italic are small capitals, where н в are not the same letterform.
- **Not letters, not reviewed:** superscript and subscript figures, marks with a spacing twin, and in italic the breathings and iota subscripts drawn into about 160 Greek letters (copies within 6 units).

### Rings (heavier semibold rings in the patch, 2026-11-21)

Every ring of semibold and semibold italic is redrawn in stage 2 (`font_patching_rings.py`) at 1.25 and 1.20 × the light style's stroke (`ANCHOR-MODEL-HISTORY.md`, "Heavier rings in the semibold styles"; sheet `tex/ring_draft_sheet.pdf`). Left:
- The redrawn semibold italic rings have their on-curve points at the de-slanted extremes (sheared); the designer's have them at the horizontal extrema. Decide whether to add points there.

### Commas and horns, in letters and marks (2026-11-11)

The combining commas U+0312–U+0315 and U+0326 are done (stage 3b, 2026-12-24; archive). Left:
- The koronis U+0343 is a reference to `uni0313` in regular and italic, a reference to the horn in semibold (which had no mark anchor), and a horn-sized outline of its own in semibold italic. The patch curates both anchors (report, "Greek koronis U+0343" under "Comma-style marks").
- The spacing Greek and modifier signs are bolded only in part:
  - U+02BC, U+02BB, psili U+1FBF and koronis U+1FBD are about 1.11 in semibold;
  - U+1FBF and U+1FBD are 1.00 in semibold italic;
  - reversed comma U+02BD, dasia U+1FFE and varia U+1FEF are 1.00 (varia is regular's outline).
- The precomposed Greek letters reference neither combining mark: ἀ ἐ Ἀ ῤ reference U+02BC (U+1FBD in semibold italic ἀ), and italic draws its own.
- After a base letter, HarfBuzz shapes U+0343 as U+0313, its canonical equivalent, so a koronis on a letter shows the style's comma above. That comma's weight matters more than the koronis glyph.
- Options: embolden the spacing signs, or derive them from the style's own comma; make U+0343 the style's U+0313.

## Long term: fix errors in the Libertinus SFD sources

Errors in the designers' SFDs (release 7.051) that the patch may fix even where they have nothing to do with anchors. Fixes go in the patch (stage 2), not in the SFDs. Found 2026-11-30 by a scan of the four SFDs for single-point contours, open contours, tiny contours (up to 4 × 4 units) and identical references, checked against the released fonts; it is not a full audit. No open contour was found. Consistency of components (dots, rings, commas, horns) is the section above.

Done 2026-12-28 (stage 2, `font_patching_sourceerrors.py`; archive): the specks, semibold ƌ, the advance of `dotaccent.cap`. ∦ and ṇ were no errors. Since 2026-12-29 also the dots of semibold j, Cyrillic ј and і, and of ʝ in every style; since 2026-12-30 the missing acute of italic Ḉ.

In the sources only (the build drops them, so the fonts do not show them; worth reporting upstream):
- [ ] **Stray single points** (a contour of one point).
  - semibold: `f_f_j` (757, 444), which is why the released font and the patch start one of its contours at different points; & (−33, −84)
  - italic: `longs_h`, `longs_i`, `longs_j`, `longs_l` (463, 698), `longs_longs_i`, `longs_longs_j` (721, 698), `longs_longs_l` (711, 698)
  - regular: `uniE3EB` (280, 447)
  - semibold italic: ↂ U+2182 (718, 412)
- [ ] **Tiny contours** that the build removes: regular `uniE13B` (1923, 282), `uniE3EA` (285, 453).

To check (not known to be errors):
- [ ] Alignment zones (BlueValues, used for hinting): italic's baseline zone ends at 1 in BlueValues but at 0 in FamilyBlues; semibold italic has a zone one unit tall (580–581), and its baseline zone is the only one that starts at −20 (−12 in the others).
- [ ] The SFDs' version fields are old (5.3.0, 5.1.6, 5.1.2), though the fonts are released as 7.051.

## Long term: italic letters with roman feet, which could be cursive (opened 2026-12-28)

An opportunity, not an error. In the italics the plain letters d h k l m n u end their stems in a cursive exit stroke or a plain rounded foot, but some letters built on them stand on the serif feet of the upright letter, slanted. They could be redrawn with the plain letter's strokes. Elliott declined this for ƌ on 2026-12-28 (it keeps its serif foot in both italics) and wants it kept in view together with the other examples.

Found by eye on the patched fonts, 2026-12-28; not a full audit, and Elliott has not reviewed the list:
- **Both italics:** ƌ (d), ʉ (u), ƙ ⱪ (k), ⱨ (h), ɲ (n, right foot), ɱ (m), ɮ (l).
- **Semibold italic only**, where light italic already has the cursive form: ɗ (d), ɦ ɧ ƕ (h), ƞ ȵ (n, left foot), ƚ ɫ ɬ (l). These are the strongest cases, since the light style shows the design to follow.
- **Less clear:** ɯ ɰ (m turned, so its feet are m's tops), and ɑ, whose straight foot in light italic helps to tell it from a.

If taken up:
- [ ] Check the list, and look at the same letters in the comparison fonts' italics and in upstream's `Design-Guidelines.md`.
- [ ] Decide by group (the same foot on every letter of a stem), and ƌ in both italics or neither.
- [ ] Afterwards review the anchors: the below anchors of ƚ ɫ ɬ go under the middle of the foot, and the fits of stage 8 change with the outlines.

## Missing glyphs, phase 2: coverage as broad as Langscitinus, toward Gentium Plus

Survey of 2026-11-14. Coverage was counted per Unicode block with Unicode 14 data (Python's `unicodedata`), so characters added in Unicode 15 and 16 are not counted. The patched columns were counted again on 2026-12-26 (the two blocks with the approved modifiers on 2026-12-31). Phase 1 and the approved drafts are in the archive.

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

### Coverage per block

| Block | assigned | patched R / I / SB / SBI | Langscitinus R | Gentium Plus R | Noto Serif R |
|---|---|---|---|---|---|
| Basic Latin, Latin-1, Latin Extended-A | 319 | full | full | 318 | full |
| Latin Extended-B | 208 | 208 / 207 / 206 / 207 | 208 | 208 | 208 |
| IPA Extensions | 96 | full | full | full | full |
| Spacing Modifier Letters | 80 | 75 / 75 / 75 / 75 | 75 | 80 | 80 |
| Combining Diacritical Marks | 112 | 112 / 112 / 110 / 110 | 111 | 108 | 112 |
| Latin Extended Additional | 256 | 256 / 253 / 252 / 252 | 256 | 256 | 256 |
| Latin Extended-C | 32 | 20 | 19 | 32 | 32 |
| Phonetic Extensions | 128 | 37 / 23 / 24 / 23 | 39 | 128 | 128 |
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
  - Add all of them to `@accents` in `data/fea/ccmp.fea`, so that they remove the dot of i (Soft_Dotted; `i + U+1DC4` is now `.notdef`).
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
- Matching regular in every style (counted 2026-12-26 over the blocks of the table, less those approved 2026-12-31): 18 glyphs in italic, 21 in each semibold style. These include the subscript and superscript modifier letters ᴕ ᵅ ᵆ ᵌ ᵎ ᵔ ᵕ ᵙ ᵢ–ᵧ (Phonetic Extensions), which regular has and the others lack (semibold has ᵅ).
- In every style: Latin Extended-C (12), tone (5 + 6 marks), Latin Extended-E (7) and Latin Extended-G (31).

### Later, beyond these blocks

- Phonetic Extensions and Supplement: about 150, mostly small capitals and superscript modifier letters. Needed for Uralic and phonetic notation.
- Modifier Tone Letters (29).
- Latin Extended-D: African/phonetic, saltillo and the modifiers, and the newer letters.
- Ʝ (U+A7B2, capital J with crossed-tail), not in any style yet: when drafted, give it J's flag in the italics. Its J, `J.alt` and Ĳ forms: archive, "Capital J forms in the italics".
- Leave out: the medievalist (Junicode's field) and Egyptological letters, Combining Diacritical Marks Extended, and Latin Extended-F beyond Gentium's 8.
