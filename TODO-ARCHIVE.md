# To do: archive

Closed sections and decided items moved out of `TODO.md` (first on 2026-12-26), newest work first, with their text little changed, so "above" and "below" in a reference to another section may no longer hold. Nothing here is waiting to be done: what a section lists as "left" was left by decision or as minor, and what it calls pending is in `TODO.md`.

# Closed sections

## The top quarter rule (opened and closed 2027-01-01)

- [x] No rule is to cut a letter at a fixed fraction. In the patch: A above by its apex, H above by its stroke axes, æ z above by their upper part, down to the first extreme on each side. Nothing moved by more than 3. `ANCHOR-MODEL-HISTORY.md`, "Curated anchors made into rules".

## Curated anchors, section 1 of the third sheet (closed 2027-01-01)

- [x] A H æ z U Ʊ ɝ ɚ ƈ above, a A ʌ ƈ ɮ Ʊ below, and anchors for ȿ: by rules, as proposed (`tex/curated_part3_test_sheet.pdf`). Not D above. `ANCHOR-MODEL-HISTORY.md`, "Curated anchors made into rules".

## Curated anchors, parts A and B of the second sheet (closed 2027-01-01)

- [x] Part A, visible changes: ȴ ɭ æ β below, ʗ above, regular t above.
- [x] Part B, rules that change little: the digraphs (the shared stroke: Æ Œ œ ɶ), V W and italic y below (the vertex), W above.
  - Decided: all as proposed (`tex/curated_part2_test_sheet.pdf`), as letter rules in stage 7b2; regular t takes the metric candidate. `ANCHOR-MODEL-HISTORY.md`, "Curated anchors made into rules". Part C is still in `TODO.md`.

## Repeated code (`AUDIT.md`, finding 9; closed 2026-12-31)

- [x] One `data/fea/ccmp.fea` for the four styles, and one module, `accent_pairs.py`, for splitting a letter into its two accents and raising the upper one until the gap is wide enough. The patched fonts are unchanged.
  - Left by decision: the small helpers copied between sheet modules (most sheets are records), the three functions shared by `implied_anchors.py` and `implied_cap_marks.py`, and `bent`, `bend`, `top_y` in two recipes of `missing_glyphs.py` (merge them when the recipes are next edited).

## q below (opened and closed 2026-12-31)

- [x] Marks below q stood on its stem, those below p under the middle of the letter. The comparison fonts treat the two alike.
  - Decided: q takes the metric candidate, as p (`tex/q_below_test_sheet.pdf`). p unchanged.

## Small X adjustments in regular (closed 2026-12-31)

- [x] Regular small X adjustments of 4–10 units on designer anchors (r below 140, superscripts ʳ ʷ ʸ ᵐ ᵖ above): deliberate, or only rounding?
  - Deliberate: r is on its stem's axis, the superscripts over the middle of the letter, as every other superscript. Kept (`tex/curated_trim_test_sheet.pdf`).

## Tilde of ỡ and of semibold italic ữ (opened and closed 2026-12-31)

- [x] **Tilde of ỡ, and of semibold italic ữ** (found 2026-12-31): the designer's narrower and taller tilde. ỡ: 250 × 116, 265 × 106, 260 × 130, 266 × 126 (regular, italic, semibold, semibold italic) against 278 × 106, 295 × 96, 289 × 118, 295 × 114 on õ; probably to make room for the horn, so perhaps to be left. Semibold italic ữ has it too, though ữ of the other styles has the tilde of ũ; give it that (`HORNED_DRAWING`)?
  - Decided: ữ gets the tilde of ũ; ỡ stays, since with the tilde of õ it would have to stand 9 to 24 further left, off the middle of the o.

## Tilde of semibold italic Ỡ (opened and closed 2026-12-31)

- [x] **Tilde of semibold italic Ỡ** (found 2026-12-31): 266 × 126 with its foot at 683, against 295 × 114 at 687 to 691 on the other capitals. Give it the drawing of Õ?
  - Decided: the drawing and height of Õ's (`HORNED_DRAWING`), 4 further left than on Õ, to stay 30 from the horn.

## First accent lower than alone (opened and closed 2026-12-31)

- [x] **First accent lower than alone** (found 2026-12-31; approved the same day from `tex/first_accent_test_sheet.pdf`, `run_first_accent_sheet.py`; it reopens the decision of 2026-12-26 to leave them, `LEFT`): in letters with two accents the first stands where it does alone, except the circumflex of Ẫ Ễ Ỗ (26 lower; italic 32), the breve of Ẵ (19) and, in semibold italic only, the breve of Ẳ (19). The designer's, to save height: Ẫ keeps 6 between the letter and the circumflex, against 32 on Â (italic 38). Raise both accents, so that the first is as on Â Ă? Also the acute of semibold italic Ṥ, 7 higher than on Ś.
  - Decided: raise both accents, so that the first is as on Â Ê Ô Ă; the acute of Ṥ as on Ś (`BESIDE_FIRST`).

## Gaps of the stacked accents (opened and closed 2026-12-31)

- [x] **Gaps of the stacked accents** (opened 2026-12-31; approved the same day from `tex/second_marks_test_sheet.pdf`, `run_second_marks_sheet.py`): "Stacked by the designer too" and "Changed to stacked" (`tex/precomposed_redraw_sheet.pdf`) are set by the stacking rule and had not been compared between styles. Gap between the two marks, regular, italic, semibold, semibold italic:
  - Macron second: ȱ ȭ ǟ ȫ ǡ ǖ 43, 63, 60, 61; Ȱ Ȭ Ǟ Ȫ Ǡ Ǖ 63, 83, 80, 81. Regular's macron hangs lower from its anchor, as it does over a letter. The same after other letters (ɔ̇̄). Proposed: raise it in regular as a second mark only, by 17 to 20.
  - Diaeresis second: ṻ ṏ 53 to 55, 52, 43 to 46, 43; Ṻ Ṏ 50 to 53, 36, 34 to 37, 35: regular's capital form is 14 to 19 higher.
  - Acute, grave and caron second: within 10 or so between the styles; nothing proposed.
  - Decided: in regular, as second marks only, the macron 18 higher and the capital diaeresis 16 lower (`SECOND_RAISE`, stage 9d).

## Clearance of accents side by side and nested (opened 2026-12-30, closed 2026-12-31)

- [x] All 28 letters in the four styles recorded as checked (`data/beside_checked.json`), after `tex/beside_test_sheet.pdf`, `tex/sisters_test_sheet.pdf` and `tex/nested_test_sheet.pdf`.

## Audit of the above anchors of the vowels (opened 2026-11-07, closed 2026-12-31)

- [x] The audit asked where the vowels' anchors disagreed with the designer's precomposed accents. Those accents have since been snapped to the anchors, so they are no evidence any more, and most of the anchors come from a rule: the metric candidate, the stem-axis rule or the rounded letter rule (o O e a u). Those set by hand or kept from the designer are within 15 of the metric candidate on A E U Y; Æ Œ æ œ Ɔ Ə ɨ ʉ are further off, most of them curated. What is still marked "not reviewed" in `LATIN-ANCHORS.md` belongs to "Check the curated anchors". Measured again (`run_measure_two_marks.py`): two marks on a vowel are within 15 of their places alone in 5032 of 5040 combinations; the other 8 were ā ū in regular (next item).
- [x] **The anchor on the other side of precomposed letters.** Regular ā ū ò ó ô … ơ, italic ò ó ô …, semibold italic Ò Ó Ô … Ơ and ĉ ċ č kept the designer's below anchor, 9 to 32 off the plain letter's, which had moved; so did ṳ above (regular 10, semibold italic 6). Stage 9 fills gaps only, so the designer's are deleted (`DELETE`, `INHERITED`). The dots of regular ợ and semibold italic Ợ moved with them, 10 and 13 right. Now within 15 in all 5040. ą above inherits from a too: in regular the designer's anchor is deleted (24 left); in semibold, where ą is redrawn, a's anchor plus 12, its upper part's shift (the curated anchor was a's old one plus 12, 23 left by now).

## Stacked accents as a font feature, and the report on CGJ (opened and closed 2026-12-31)

- [x] `cv02` stacks the two accents of the 32 Vietnamese letters with circumflex or breve, off by default (`libertinus_features.stacked_accents`); the report has a section on it, and "Combining grapheme joiner" and "When to use CGJ with two marks" are revised: level marks and ǘ no longer need a CGJ. `ANCHOR-MODEL-HISTORY.md`, "The same two accents on other letters".

## Second accents on the slant axis (proposed and closed 2026-12-31)

- [x] Every nested pair and the tilde above breve and circumflex, in every style: Ắ Ằ ằ, the dot of Ṧ ṧ, and the place, drawing and heights of the tilde of Ẵ Ẫ Ễ Ỗ and lowercase. Approved on `tex/nested_test_sheet.pdf`, all six parts, and in the patch; `ANCHOR-MODEL-HISTORY.md`, same title.

## Second accents: one place on a, e and o (proposed and closed 2026-12-30)

- [x] The groups of sister letters where one was 8 or more off, the tilde of semibold italic Ễ Ỗ ễ ỗ, and nested Ắ (semibold italic) and ṧ (regular). Approved on `tex/sisters_test_sheet.pdf` and in the patch (`BESIDE_AS`, `BESIDE_OVER`, `BESIDE_RISE`); `ANCHOR-MODEL-HISTORY.md`, same title.

## The second accent beside the first (proposed and closed 2026-12-30)

`tex/beside_test_sheet.pdf`: the dot of Ṥ ṥ, the weight of the small acute and grave on the semibold capitals, and Ấ Ố ố Ể (semibold italic) and Ầ (italic) by their sisters. In the patch (`font_patching_besideaccents.py`); see `ANCHOR-MODEL-HISTORY.md`, same title.

## One height per accent (proposed and closed 2026-12-30)

- [x] The last height differences of the Latin letters, 4 to 9: drawn accents out of line (italic í, Ĉ ĉ …, Ẽ, ȁ, ǧ ǰ, Ŝ) and combining marks (circumflex and tilde in italic, acute in semibold italic, semibold's double acute, the hook). Approved on `tex/accent_level_test_sheet.pdf` and in the patch (stage 9-, `FOOT` and `TOP`; curated marks); evidence in `ANCHOR-MODEL-HISTORY.md`, "One height per accent".

## The last letters with one accent per side (proposed and closed 2026-12-30)

- [x] 55 accents to the anchors, uneven heights levelled (stage 9-), and five base anchors: v y above in the romans between the arms (stage 7c), N above in regular and H below in italic the metric candidate, æ above curated in three styles. Approved on `tex/accent_final_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "The last letters with one accent per side".

## ǘ ǜ ǚ ḯ stacked (found and closed 2026-12-30)

- [x] Split in `ccmp` in every style, as their capitals are; they had been kept nested on 2026-12-27. The other side-by-side, nested and stacked letters reviewed against the comparison fonts and confirmed. `ANCHOR-MODEL-HISTORY.md`, "u and i with a diaeresis and a second accent".

## ë, Ä and Š: the height of the diaeresis (proposed and closed 2026-12-30)

- [x] One height per style for the diaeresis, drawn and combining (stage 9-, `FOOT`; curated marks); the e of semibold ë 4 lower (stage 2); S above in italic curated; Š's caron at the anchor. Approved on `tex/diaeresis_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "The diaeresis, ë and Š".

## The accents of ź ž ẑ (proposed and closed 2026-12-30)

- [x] Snapped to z's above anchor, which stays (stage 9-, `SHIFT`). Approved on `tex/z_above_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "Above z, and the accents of ź ž ẑ".

## The height of the breve above (found and closed 2026-12-30)

- [x] ă and ẵ differed from the anchors by 7 to 10 in height: U+0306 stood lower than the designer's breves, which are even. The mark raised to them (curated, y 674 in every style); no letter redrawn. `ANCHOR-MODEL-HISTORY.md`, "The height of the breve above".

## Below s, and the dots of ṣ ṩ ṭ Ṭ (proposed and closed 2026-12-30)

- [x] s below on its ink centroid in every style (stage 7c); the dots snapped to the anchors (stage 9-, `SHIFT`); t's anchors stay. Approved on `tex/s_t_below_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "Below s, and the dots of ṣ ṭ".

## The height of the ring above (proposed and closed 2026-12-30)

- [x] Its foot at 500 on å ů ẘ ẙ ǻ and for U+030A in every style (stage 9-, `FOOT`; curated marks). Approved on `tex/ring_height_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "The height of the ring above".

## The commas of Ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ, snapped sideways (found and closed 2026-12-30)

- [x] Snapped to the below anchors, as Ș ș Ț ț, by up to 95 (italic Ŗ; Ņ 91). Approved on `tex/comma_test_sheet.pdf` and in the patch (stage 9-, `SHIFT`); evidence in `ANCHOR-MODEL-HISTORY.md`, "The commas that Unicode calls cedillas".

## Above n, with its accents (proposed and closed 2026-12-30)

- [x] Halfway between its stems in every style, as u (stage 7c); ñ ń ň snapped to it (stage 9-, `SHIFT`). Approved on `tex/n_above_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "Above n".

## Above a and u, with their accents (proposed and closed 2026-12-30)

- [x] a in the romans at the ink centroid, u halfway between its stems in every style (stage 7c); 33 accents snapped to them (stage 9-, `SHIFT`). Approved on `tex/a_u_above_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "Above a and u".

## Common letters 5 to 19 off an anchor with a geometric rule (proposed and closed 2026-12-30)

- [x] 24 accents snapped sideways to the anchors: š ć ě ē ĕ ǒ ŏ ȏ Ö Ô Ǒ Ŏ Ȏ Ố Ồ Ổ Ỗ Ộ above and ẹ ệ ṇ below in every style, ň in all but regular, ž in regular, ḥ in the romans. Approved on `tex/accent_common_test_sheet.pdf` and in the patch (stage 9-, `SHIFT`).
- [x] è stays, as ò (`LEFT`): the comparison fonts have the grave left of the middle.

## Italic Ǣ, and the letters "not compared" (found and closed 2026-12-30)

- [x] **Italic Ǣ** had an Æ of its own, 41 wider than that of Æ and Ǽ (advance 873, not 829). Rebuilt in stage 2b (`REBUILD`) from Æ, its macron at the patched anchor.
- [x] **Ǣ in the semibold styles:** the macron snapped to the anchor, 15 and 18 left (stage 9-, `SHIFT`). Regular was within 3; snapped too on 2026-12-31, with Ḳ (2 to 4 off), the last open differences on `tex/precomposed_redraw_sheet.pdf`.
- [x] **`tex/precomposed_redraw_sheet.pdf`, "Not compared":** no longer lists the letters that `ccmp` splits (Ǖ Ṍ Ṓ …), whose own glyph is not used. Left there: Ấ ấ Ẳ in italic and ế in semibold italic, whose two accents are one outline; the lower one is within 1 of the anchor sideways. Since separated (below, "Joined accents").

## Joined accents of italic Ấ ấ Ẳ and semibold italic ế (found and closed 2026-12-30)

- [x] The two accents, one outline in the designer's drawing, separated. Approved on `tex/joined_accents_test_sheet.pdf` and in the patch (stage 9-, `JOINED`); `ANCHOR-MODEL-HISTORY.md`, "Joined accents".

## The grave of Ầ Ề Ồ ầ ề ồ in semibold italic (proposed and closed 2026-12-30)

- [x] Left of the circumflex, as in the other three styles, at semibold's distance; on the capitals semibold's low grave, slanted, instead of the lowercase one. Approved on `tex/grave_circumflex_test_sheet.pdf` and in the patch (stage 9-, `GRAVE_BY_SEMIBOLD`); evidence in `ANCHOR-MODEL-HISTORY.md`, "The grave beside the circumflex".

## ǻ, and the circumflex below (proposed and closed 2026-12-30)

Approved on `tex/ring_circumflex_test_sheet.pdf` and in the patch (stage 9-); evidence in `ANCHOR-MODEL-HISTORY.md`, "ǻ, and the circumflex below".

- [x] **ǻ:** its ring where å has it, the acute 14 right of the ring's middle in every style (`NESTED_ACUTE`).
- [x] **Circumflex below:** its top at −59 on Ḓ ḓ Ḙ ḙ Ḽ ḽ Ṋ ṋ Ṱ ṱ Ṷ ṷ in every style (`TOP`), as U+032D.

## Small capitals with a comma below (closed 2026-12-30)

- [x] ș ț ķ ļ ņ ŗ ģ ḑ: the top of the comma at −54 in every style, as on the full-size letters (stage 9g, `COMMA_TOP`); before, −41, −62, −46, −51.

With this the section "Snap the other precomposed letters to the anchors" (opened 2026-12-26) is closed for Latin: all the letters with one accent per side are within 20 units of the anchors but regular Ů, level with Û by the decision of 2026-12-27. Greek and Cyrillic are in `TODO.md`.

## Apostrophe carons and horned letters: widths, kerning, accents, hook (proposed and closed 2026-12-30)

Approved on `tex/horn_caron_test_sheet.pdf` and in the patch (stages 2b, 7, 9- and 9e); evidence in `ANCHOR-MODEL-HISTORY.md`, "Horned letters, and the hook above of the capitals".

- [x] **Widths:** semibold ơ ư Ư and their accented forms, semibold italic Ľ ơ ư Ư, regular ť.
- [x] **Kerning:** ď ľ ť before b h k l, š and closing punctuation, to a gap of 30.
- [x] **Accents:** those of the horned letters where the plain letters have them, clear of the horn.
- [x] **Hook above:** Ả Ẻ Ỉ Ỏ Ủ Ỷ Ở Ử and the combining capital form 24 higher, at 690 (semibold italic's precomposed letters were set from the designer's 698).

## Heights of the comma below, ȉ, ḹ (proposed and closed 2026-12-30)

Approved on `tex/accent_heights_test_sheet.pdf` and in the patch (stages 7 and 9-); evidence in `ANCHOR-MODEL-HISTORY.md`, "Heights of the comma below, ȉ, ḹ".

- [x] **Comma below:** its top at −54 in every style, on ș ț ķ ļ ņ ŗ ḑ and their capitals and Ģ (`TOP`), and for U+0326.
- [x] **ȉ:** the double grave 27 lower, level with ȅ ȍ (`FOOT`).
- [x] **ḹ:** the macron where the combining one stands on l (`FOOT`).

## The last 30 letters, ẗ, the comma below (proposed and closed 2026-12-30)

Approved on `tex/accent_last_test_sheet.pdf` and in the patch (stages 1, 6, 7 and 9-); evidence in `ANCHOR-MODEL-HISTORY.md`, "The last accents, and the comma below".

- [x] **Accents:** 40 snapped sideways (`SHIFT`): the last 30 letters, the rest of U's in the roman styles, and ș. This includes Ḁ in the italics.
- [x] **ẗ:** the diaeresis redrawn at t's anchor (`PLACE`). Since 2026-12-31 snapped there with the designer's own diaeresis (`SHIFT` + `FOOT`).
- [x] **Comma below U+0326:** 20 to the left in every style.
- [x] **Base anchors:** U above in semibold curated; X above in both italic styles and v above in semibold italic, the metric candidate.

## Italic Ḉ without its acute (found and closed 2026-12-30)

- [x] The released italic draws Ḉ U+1E08 exactly as Ç, so the text shows the wrong letter; the other styles are right. Repaired in stage 2 (`add_ccedilla_acute` in `font_patching_sourceerrors.py`): the acute of Ć, at the same place on C. It is the only glyph the repair changes in the four fonts.

## Seven accents to the anchors, and 29 base anchors (proposed and closed 2026-12-30)

Approved on `tex/accent_rest_test_sheet.pdf` and in the patch (stages 1, 6, 7 and 9-); evidence in `ANCHOR-MODEL-HISTORY.md`, "29 base anchors, and the accents still off".

- [x] **Base anchors:** the metric candidate for 19 (K M s y Z z Ʒ above, K n S u Z z below, in some styles), curated for 10 (D g R z above, a t below).
- [x] **Accents:** 124 snapped sideways in every style (`SHIFT`): dot below, acute, circumflex, caron, macron, macron below, grave, and ṳ ṵ ṷ ḁ ț ỹ ẙ ỷ ğ, whose letter's anchor moved.
- Left as drawn: ò; the nested accents of Ṥ ṥ.

## Macron heights, E above, ó (proposed and closed 2026-12-30)

Approved on `tex/accent_snap_test_sheet.pdf` and in the patch (stages 1, 6 and 9-); evidence in `ANCHOR-MODEL-HISTORY.md`, "Macron heights, E above, ó".

- [x] **Macron:** one foot for the capitals (723, 743, 740, 741) and one for the lowercase (518, 538, 535, 536) in each style, that of the combining macron (`FOOT`). Not ḹ.
- [x] **E above** in the italic styles: the metric candidate; in every style the accents of E, and of Ế Ề Ể Ễ Ệ, snapped to the anchor (`SHIFT`).
- [x] **ó:** the acute snapped to o's anchor in every style. ò stays.

## Anchors fitted to the precomposed letters (opened 2026-12-29, closed 2026-12-30)

Where an anchor was fitted to the designer's accents and stage 9- then snapped those accents to it. The list is in `ANCHOR-MODEL-HISTORY.md`, "What has authority".

- [x] **Changed:** the capital acute, grave and their doubles; the ordinary double acute and double grave; the italic letters a N U V Y (sections below).
- **Kept by decision:** the dots of b d h y, the height of the capital accents, semibold a. The ordinary acute and grave are alike in every style and stay.
- The double grave after tall letters, which was listed in this section, is kerning: `TODO.md`, "Kerning before a double grave".

## Attach the hooks and solidus overlays (closed 2026-12-29)

Approved on `tex/attached_test_sheet.pdf`, sections 1 to 7 (stage 9a2; evidence in `ANCHOR-MODEL-HISTORY.md`, "Ogonek, hooks, cedilla and overlays").

- [x] **Ogonek and hooks U+0328 U+0321 U+0322**, and **overlays U+0334–U+0338:** the designer's anchors, mostly copied, are deleted and a chosen set of letters gets new ones, in every style. ʌ and ž approved as they are. Left: p̨ and the doubled ogoneks of the books, typing errors.
- [x] **Corrections**, approved the same day: the ogonek on V (tip inside the point) and ʉ ɯ ɑ (on the stem), the overlays on ɐ a g (in the bowl).
- [x] **Cedilla U+0327**, section 8 of the sheet, approved the same day: under the middle of the foot; m M under the middle stem or point; A under the left foot, as the designer had it.

## Mark-to-mark positioning: tight second marks on lowercase (closed 2026-12-29)

The last item of "Long term: add mark-to-mark positioning" (two above marks: 2026-12-24 and 2026-12-27; two below: 2026-12-28; sections below).

- [x] **Double acute U+030B and double grave U+030F** as second marks on lowercase: the gap to the first mark goes from 2–7 (semibold double acute −6, touching) to 29–36, with the foot where the single acute or grave has it (stage 9d; `ANCHOR-MODEL-HISTORY.md`, "Double acute and double grave as second marks").
- Left as they are: the breve (gap 18, 18, 9, 15) and the hook above (17). They do not touch; in the books the breve is a second mark 28 times and the hook never.

## Accents scaled down in precomposed letters, and the degree sign (closed 2026-12-29)

Every accent of the precomposed Latin letters was compared with its combining mark (either form, `.cap` or not) in the four patched fonts. Not compared: accents that touch the letter (ỡ), the apostrophe carons, and letters that ccmp splits.

- [x] **Diaereses, rings, single dots:** exact copies in every style, except the ring of Å, merged with the apex and accepted. The dots of Ṥ Ṧ ṥ ṧ are 90%, decided 2026-12-27.
- [x] **ĩ ī ĭ ȋ:** the accent is the mark at 90% across and full height in all four styles, the designer's rule for the narrow i. Kept.
- [x] **Second accents of stacks** (ǘ ḯ ǻ ấ …) are smaller, the designer's compositions. Kept.
- [x] **Regular's circumflex below:** Ḓ ḓ Ḙ ḙ Ḽ ḽ Ṋ ṋ Ṱ ṱ Ṷ ṷ have U+0302, but U+032D was another drawing (143 high against 159, 13% less ink). It is U+0302 now, with the top it had (stage 3b), as in semibold.
- [x] **° in the semibold styles:** the stroke is 1.25 and 1.20 × the light style's °, the factors of the rings, and ℃ ℉ and semibold ∘, which have the same ring, follow (stage 2). Semibold italic's ∘ was another drawing, a leaning o, and is replaced by the ring of °, advance 366 → 341, as in the other styles.

## Capital acute, grave and their doubles (closed 2026-12-29)

- [x] One distance from the letter's anchor in every style: acute 12, grave −31, double acute 40, double grave −40, on every capital and every letter with an ascender (stage 4). Approved on `tex/cap_accent_offset_test_sheet.pdf`. Evidence: `ANCHOR-MODEL-HISTORY.md`, "Stage 4: capital forms".

## Above marks on italic U Y V, and semibold italic Ő Ű Ȅ Ȍ Ȑ Ȕ (closed 2026-12-29)

- [x] U (italic), Y and V (both italic styles) at the metric candidate, and the accents of their precomposed letters snapped to the anchors. Approved on `tex/italic_above_test_sheet.pdf`; `ANCHOR-MODEL-HISTORY.md`, "U Y V above in the italic styles".
- [x] The accents of semibold italic Ő Ű Ȅ Ȍ Ȑ Ȕ snapped to the anchors (same sheet).
- [x] Italic's capital circumflex, breve, inverted breve and caron on their own axis (same sheet; `ANCHOR-MODEL-HISTORY.md`, "Stage 4: capital forms").

## Ordinary double grave and double acute (closed 2026-12-29)

- [x] Both marks by the feet rule in every style, and the accents of ȁ ȅ ȉ ȍ ȑ ȕ ő ű snapped to the anchors. Approved on `tex/double_grave_test_sheet.pdf`; `ANCHOR-MODEL-HISTORY.md`, "Ordinary double grave and double acute".
- [x] Space after f, ff, ʃ, ʄ before a vowel, r or z with the double grave (stage 9e2). Left: T V W Y (`TODO.md`).

## Above marks on italic a and N, and the ring of Ů (closed 2026-12-29)

`tex/italic_a_test_sheet.pdf`; `ANCHOR-MODEL-HISTORY.md`, "a and N above in the italic styles".

- [x] **a, both italic styles:** the rounded letter rule (356 → 383, 251 → 262), with the accents of all its precomposed letters, á à ȁ included.
- [x] **N, italic:** the metric candidate (476 → 514), with Ń Ǹ Ň Ñ Ṅ.
- [x] **Ů, both italic styles:** the ring on U's anchor.

## Dots, in letters and marks (closed 2026-12-29)

Approved on `tex/dot_reconcile_test_sheet.pdf`, all four parts, with ḟ ẛ Ḃ as proposed; the diaeresis added at the same time. Evidence: `ANCHOR-MODEL-HISTORY.md`, "One dot in each style".

- [x] **Shape:** in the italic styles every dot above and below, and every diaeresis, is round (stage 2, `round_dots`).
- [x] **Height:** U+0307 on lowercase is level with i's dot (curated mark anchors), as the precomposed letters are (stage 9-, `FOOT`).
- [x] **Sideways:** the dots of the precomposed letters are snapped to where the anchors put U+0307 (stage 9-, `SHIFT`); Ṥ Ṧ ṥ ṧ keep their own places.
- [x] **Semibold į ɨ ʝ і ј:** the dot 19 to 21 up, level with i's (stage 2, `STEM_DOTS`).
- Left: the dots of the punctuation, which are leaning ovals in the italics; the larger diaeresis dots of italic Ǖ Ǘ Ǚ Ǜ Ǟ Ȫ (94 and 96 wide) and the small ones of Ṻ (82), all round; semibold's dots of 124 against i's and j's 120, and regular's capital dots of 104 against 100.

## The dot of semibold j (opened 2026-11-12, in the patch 2026-12-29)

- [x] The dot of semibold j stood 14 units left of the stem's axis (i 1, regular j 3.5). It is on the axis now, in the eight glyphs with that drawing (j ɉ ϳ ǉ ǋ ǌ ĳ and the ligature of i j), and so is Cyrillic ј's, which was 12 left (stage 2, `font_patching_sourceerrors.py`, `STEM_DOTS`). The above anchor of j, on the stem by the stem-axis rule, is therefore over the dot and did not change. Chosen over moving the anchor to the dot, which would have left the flaw in the letter. One stage that measures the ink follows: a letter with U+0315 before j ɉ needs up to 20 units less extra width (stage 9c).
- [x] The dots of ʝ and semibold Cyrillic і (same day): regular ʝ 13 right, from 16.5 to 3.5 left of the stem, as regular j; semibold ʝ 6 and і 7 right, onto the stem. In Gentium Plus, Noto Serif, STIX Two, Junicode and Brill ʝ's dot has the offset of j's. Regular і is as i (1.5 left). The italic styles: next item.
- [x] The dot of ʝ in the italic styles (same day): it was a skewed oval, 101 × 99 in italic and a flattened 140 × 102 in semibold italic, and stood 10 and 13 to the right of j's place over the stem. It is j's dot now, at j's distance from the stem (`TAIL_J_DOT`), as in Gentium Plus, Noto Serif, STIX Two, Junicode and Brill. Cyrillic і is left: in italic it is i, in semibold italic its dot is 3 units off i's.

## Capitals whose anchor disagreed between styles (opened 2026-12-25, in the patch 2026-12-29)

- [x] V W P F below, A P above: `ANCHOR-MODEL-HISTORY.md`, "V W P F below, A P above"; `tex/cap_anchors_test_sheet.pdf`.
- [x] W F above, with the accents of Ŵ Ẅ Ẇ Ẃ Ẁ Ḟ: `ANCHOR-MODEL-HISTORY.md`, "W F above"; `tex/cap_above_test_sheet.pdf`.

## Two marks below, side bearings, errors of the SFDs (in the patch 2026-12-28; review closed 2026-12-29)

- [x] **Two marks below a letter** (d̪̥ ḏ̣ ç̣ ǫ̱): stages 9a and 9d (`ANCHOR-MODEL-HISTORY.md`, "Two marks below"; `tex/below_stacks_test_sheet.pdf`). Of the 52 combinations in the books, 48 overlapped or lacked an anchor in regular. Left: a doubled ogonek (į̨ ǫ̨ ę̨, typing errors), and the low line under ǫ in regular and italic (ǫ̲, once), which has a fixed height and crosses the ogonek; `COMBO-COUNTS.md` still calls the doubled low lines unanchored, but they stack by mark-to-mark. The gap (`BELOW_CLEARANCE` 100: 38 to 77 units, x below 17 to 21) is approved.
- [x] **Side bearings of semibold italic's accented letters:** stage 2b, 137 letters, including those at other offsets (+5, +7, +10, +14, +20, +24, +28, −6, −12), since every one is at the plain letter's place in the other styles (`tex/source_fixes_test_sheet.pdf`). ǽ Ǣ Ǽ Ǯ Ǿ ẛ also have the plain letter's width now. Left: ư, another drawing than u; offsets of 1 or 2. Approved 2026-12-28.
- [x] **Specks** in ℵ, ₨, β, Ⅽ, `f_t`, `uniE3ED` and also `uniE3EB` (regular), removed in stage 2. Approved 2026-12-28.
- [x] **ƌ, semibold styles:** the jogs of the counter and the square foot (stage 2). Decided 2026-12-28 on `tex/source_fixes_test_sheet.pdf`: semibold italic keeps the serif foot, as light italic's ƌ has one, and does not get d's exit stroke (kept as an opportunity in `TODO.md`, "italic letters with roman feet"). Semibold ƌ has d's side bearings, 37 and 17, instead of 15 and −1 (stage 2b).
- [x] **`dotaccent.cap`,** regular and semibold: advance 291 → 0. Shaping is the same.
- [x] **∦ (semibold italic) and ṇ (regular) were no errors:** the second slash and the second dot are in FontForge's background layer, which is not built. The released glyphs have one slash and one dot.

## The descender of ⱨ ⱪ ⱬ (opened and closed 2026-12-28)

Letters of the Uyghur and Kazakh Latin alphabets used in China (1960s to 1980s). The form is right: a short stroke from the right foot, as in Cyrillic қ ң, which Libertinus draws the same way. But it is short. Depth in % of the x-height, regular / bold: Libertinus 30 / 25, Gentium Plus 41 / 41, Noto Serif 39 / 39, Brill 43 / 44, Tinos 42 / 38. In semibold its foot is also twice as wide as in regular (14% against 6%; the others 9–13% in bold).

- [x] Left as it is, in every style (Elliott, 2026-12-28), so it still agrees with the Cyrillic letters. None of these letters is in LangSci's books.

## Revise the heuristic anchors of letters with a hook, tail or stroke (closed 2026-12-28)

- [x] Marks below that hung too low under ⱨ ⱪ Ɲ ɲ ɳ ɖ Ƒ ɭ ȵ brought up (24 anchors, `tail_y`); the others left. Reasons, and the rules considered, in `ANCHOR-MODEL-HISTORY.md`, "Tails below"; before and now in `tex/hook_decisions_sheet.pdf`.
- [x] Hooks above the x-height: next section.

## Hooks that rise above the x-height: ʠ ɠ ƥ ƭ ʛ ẚ ɚ ƈ ɝ ƴ (opened 2026-12-17, decided and in the patch 2026-12-28)

Part of "Revise the heuristic anchors of letters with a hook, tail or stroke" (above). Reasons in `ANCHOR-MODEL-HISTORY.md`, "Hooks above the x-height".

- [x] ʠ ɠ above lowered to just clear the hook, and out of `@ascenders`; ƥ ƭ stay at the ascender reference.
- [x] ʛ ẚ left as they are: no above mark on them is attested.
- [x] ɚ above: the metric candidate without its hook; below unchanged. ƈ above and below: c's halfway rule without its hook.
- [x] ɝ above: ɜ's X, Y just clear of the hook. Semibold ƴ above: y's X, at the x-height reference.

## Weight of the semibold marks (opened 2026-12-26, approved and in the patch 2026-12-28)

Approved on `tex/mark_weight_test_sheet.pdf`; stage 3b (`PATCH-PIPELINE.md`; reasons in `ANCHOR-MODEL-HISTORY.md`, "Weight of the marks in the semibold styles").

- [x] Tie bar and the other double marks; U+032C U+032D in semibold; half rings, x, arrowheads, left angle, grave and acute below; U+0334, U+033A; U+030E in semibold italic; the tildes of semibold italic.
- [x] The commas of Ș ș Ț ț Ģ ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ and of the small capitals; Ũ in semibold italic.
- [x] **Capital accents** (approved on `tex/capital_accents_test_sheet.pdf`, stage 3c): as heavy, against the light style, as the same lowercase accents, and in semibold italic at 11.5°.
- [x] **Touching accents in Vietnamese letters:** regular Ẳ Ẵ, italic Ẩ Ố, semibold italic ố; the upper accent raised 3 to 18 to a gap of 14, as in the semibold capitals (stage 3c).
- [x] **The last small drawings** (approved on `tex/small_marks_test_sheet.pdf`, 2026-12-28), semibold styles: hooks U+0321 U+0322 at 1.12, the stroke of ɖ's hook; ˬ U+02EC at the caron's ratio; U+0338 the light style's long solidus.
- **Dot below U+0323 of the italics:** left. It leans by 2 units, and it is the designer's dot of ạ ọ ṇ.
- **Horns:** the horn is at regular weight in semibold (U+031B and Ơ ơ Ư ư). Fine as it is (Elliott, 2026-12-28).
- Not a fault: Ȫ Ǟ Ǖ of semibold italic have the macron drawn on the dots, but `ccmp` splits them, so the drawing is never shown.

## Left angle above U+031A, "no audible release" (opened 2026-12-23, closed 2026-12-27)

Approved on `tex/corner_test_sheet.pdf`: the mark goes after the letter, like the release marks ʰ ⁿ ˡ, with a width of its own (stages 7d and 9c). Evidence and what was rejected: `ANCHOR-MODEL-HISTORY.md`, "U+031A after the letter, like the release marks".

- [x] **Which letters:** the stops and m n ŋ only. No use on a capital, small capital or vowel is known; there the mark stands at the same place without a width.
- [x] **The designer's anchors on the other letters** are deleted, with their outliers (ʞ and Ⅎ near the origin, Ь Ė R.alt).
- Not taken up: a longer bar, as in Junicode and Gentium Plus.

## An anchor for a second above mark on the precomposed letters with an ascender (opened 2026-12-24, closed 2026-12-27)

Done in stage 9a and `ccmp` (`@accented_ascenders`), in every style; shown on the last page of `tex/capital_stacks_test_sheet.pdf`. Closed by Claude at Elliott's request to use judgement; the sheet has not been reviewed by Elliott.

- ĥ ĺ ǩ ȟ ḧ ḱ ḹ ḟ ẛ: the rule of the capitals (190 above the top, on the accent's axis, the second mark flat). ḃ ḋ ḣ: the same height, at the plain letter's X, since the dot stands beside the ascender. ṫ ẗ: the lowercase rule (170, ordinary mark).
- **Left out for good: ď ľ ť Ľ.** Reasons: `ANCHOR-MODEL-HISTORY.md`, "Second marks on letters with an ascender".
- Letters with two above marks already are left out of stage 9a, as before.

## The height of the dot below and the macron below (proposed and closed 2026-12-27)

Approved on `tex/dot_macron_below_test_sheet.pdf`: the dot at −70 (not −87, which the sheet recommended), the macron at −87, in every style, precomposed (stage 9-, `TOP`) and combining (curated); Ṳ ṳ follow the dot. With it the baseline band of −20 in every style. Evidence: `ANCHOR-MODEL-HISTORY.md`, "The height of the dot below and the macron below". The dot beside tails and curls (ȵ ƴ ȶ ɕ …) was settled the same day: pushed clear at its new height in the semibold styles, left in regular and italic.

## Dots with a second accent, and other pairs of accents (opened and closed 2026-12-27)

Approved on `tex/stacked_dot_test_sheet.pdf`: the dot of Ṥ Ṧ ṥ ṧ at 90% in the semibold styles and on the caron's axis in the italics (stage 9-, `NESTED_DOT`); ḗ ḕ ṓ ṑ ṍ ṏ ṹ ṻ ǟ ȫ ǖ ȭ ǡ ȱ split in `ccmp` and stacked, in every style. Evidence and what was left: `ANCHOR-MODEL-HISTORY.md`, "The designer's double-accented lowercase, and nested dots".

## The clearance under the dot above (proposed and closed 2026-12-27)

Approved on `tex/dot_above_test_sheet.pdf`, with 712 for the capitals, and italic ḟ added (`font_patching_accents.py`, stage 9-, `FOOT`; `dotaccent.cap` curated). What moved and why: `ANCHOR-MODEL-HISTORY.md`, "Decided: left as they are", the dot above. Letters with a second accent beside the dot were not moved; their dots were settled the same day (above).

## The hook above on capitals (proposed and closed 2026-12-27)

Approved on `tex/hook_above_test_sheet.pdf` (`font_patching_accents.py`, stage 9-, `FOOT`). The combining capital hook of semibold italic had been lowered 32 on 2026-12-17, but not the precomposed letters, which are what text shows. Semibold italic's Ả Ẻ Ỉ Ủ Ỷ Ở Ử are lowered 32, to the height of the other styles, and Ỏ is level with Ở in every style (24 lower; semibold italic 32).

- Ẩ Ể Ổ Ẳ and the lowercase stay the designer's: they agree between the styles, and the hook packed beside the circumflex is what Brill, STIX Two and Junicode have too.
- No kerning or width changed.

## One stage for the accents of precomposed letters (closed 2026-12-27)

`font_patching_accents.py` (stage 9-) replaces three modules: the redraw of stage 11b, the accent shifts of 9- and the capital accents after them. The redraw ran after the stages that measure the accents (9c, 9e), so each new letter had to be checked by hand; now it runs before them. The lists are `PLACE` (before: `REDRAW`), `SHIFT` and `LEVEL` in `data/precomposed_redraw.py`. The patched fonts came out identical. Two checks are new: `run_patch_font.py --check` finds a letter in two lists, and the patch stops if a later stage would have an accent elsewhere.

## The ring of Ů, the diaeresis of Ÿ Ẅ (proposed and closed 2026-12-27)

Approved on `tex/capital_ring_test_sheet.pdf` (`font_patching_accents.py`, stage 9-). The ring of Ů dipped 6 to 9 below the top of the U, between its serifs; it is raised 50 to 56, its foot level with the circumflex of Û (43 to 49 above U; 35 to 84 in the comparison fonts). Not to where the anchors put the combining ring, which is 16 to 20 higher, and with no `ring.cap`. Ÿ Ẅ had the lowercase diaeresis in all four styles; they have `dieresis.cap` now, level with Ü's.
- Å keeps the ring merged with its apex (`data/precomposed_fine.py`).
- No kerning or width changed. Left: where the accents of Y and W stand sideways in semibold italic (`TODO.md`, "Snap the other precomposed letters to the anchors").

## Accents snapped sideways (proposed 2026-12-26, closed 2026-12-27)

Approved on `tex/accent_shift_test_sheet.pdf`, sections 1 to 4: Ḛ Ỵ Ṭ Ẓ Ụ Ự and ĺ in semibold italic; I above and below, i above and ḓ in every style; Ḓ in the roman styles (`font_patching_accents.py`, stage 9-). Only sideways: the designer's drawing and height stay (Ī level with Ā Ē Ō Ū). The comparison fonts centre I's accents on the stem; the designer's accents on i in the roman styles were 12 to 23 left of it.
- The anchors for a second above mark (stage 9a) follow the moved accents.
- Kerns for the pairs that came too close (stage 9e, `MOVED_ACCENTS`), to a nearest distance of 30: in semibold i with an accent before ] ʔ ʕ ? b (10 to 35); in semibold italic f ʃ ʄ ʔ before ï ḯ ǐ ỉ (20 to 85; f ʃ ʄ already ran into ï in the release).
- Italic Ḭ before j and ʃ touches, as in the release; left.
- i and l with an accent below followed the same day in the italics, with the below anchors of i ı l under the middle of the foot (`ANCHOR-MODEL-HISTORY.md`, "i ı l below in the italic styles").

## Marks below R and other letters on two feet (opened and closed 2026-12-27)

Approved on `tex/feet_below_test_sheet.pdf`; evidence in `ANCHOR-MODEL-HISTORY.md`, "R and other letters on two feet, below".
- The italic styles keep their below anchors for R K A h k n, along the slant; the marks are not put straight below the feet.
- Ṟ in italic (46 left) and Ṛ Ṝ Ṟ in semibold italic (44, 44, 49 left): the designer's accent below snapped sideways to the patched anchor, drawing and height kept (`SHIFT` in `data/precomposed_redraw.py`). Regular Ṛ Ṝ (17 left) and Ṟ (40 left) followed the same day, to R's new anchor.
- Regular R below: curated, X 301 to 276.
- N below in the italics, at the middle between its two stems: italic X 328 to 310 (the designer's deleted, the metric candidate), semibold italic 348 to 375 (curated; the candidate is 361). The accents of Ṇ Ṉ snapped to it (`SHIFT`): italic 21 and 24 left, semibold italic Ṇ 17 right, Ṉ 1 or 2. Italic Ṋ followed the same day, 27 left; semibold italic's is redrawn there (stage 11b).
- X below in semibold: 318 to 354, the middle (the designer's deleted, the metric candidate).

## Below anchors of U, Y and semibold D (opened and closed 2026-12-26)

In the patch: U by the peak rule of O C G Q (X 328 → 326, 308 → 284, 339 → 336, 328 → 336), Y on its stem (295 → 294, 270 → 258, 316 → 315, 277 → 290), semibold D 27 left of the middle (352 → 325). The letters that inherit from them moved too, the small capitals included, and with U the circumflex of Ṷ, which the patch redraws in semibold italic (8 right). T was already on its stem in all four styles. Evidence: `ANCHOR-MODEL-HISTORY.md`, "U, Y and semibold D below".

## Hints of P and R (opened and closed 2026-12-26)

A fault of the release in all four styles, in P R and the letters built on them (Ŕ Ř Ŗ Ȑ Ȓ Ṙ Ṛ Ṝ Ṟ Ṕ Ṗ Ƥ Ᵽ Ɍ Ɽ, Ρ, Р). Fixed in stage 12 (`fix_bowl_hints` in `font_hinting.py`); sheet `tex/cap_hint_test_sheet.pdf`.
- The bowl is drawn 5 to 8 units above H's flat top, and its hint ended at the bowl's top. From about 38 pixels per em (29 pt at 100 % zoom) a rasterizer gives such an overshoot at least a pixel. In regular and italic the bowl stood a pixel above the upper left serif (drawn: a third of a pixel at 40); in the semibold styles the whole top stood about 0.7 pixel above H's.
- The hint now ends at H's flat top. Measured with FreeType at 10 to 120 pixels per em, P and R follow H within 0.03 pixel. The outlines are the same. Below 38 pixels the bowl's top row gets a faint gray that was suppressed before.
- Left as they are: E F in regular and D E F N in semibold round differently from H at a few sizes, because their flat tops are 1 or 2 units lower than H's.

## Apostrophe carons and horn letters: fine as they are (decided 2026-12-26; reopened and changed 2026-12-30, above)

- **ď Ľ ľ ť:** custom drawings, not a letter with the ordinary caron. They could be built with a comma above right, which is not worth a redraw.
- **Ơ ơ Ư ư with an accent above** (Ớ … ữ): the designer's own compositions for Vietnamese, left as they are. No above anchor is added to Ơ ơ ư.
  - LangSci's sources give no reason for one: every mark on a horn letter there is Vietnamese and has a precomposed letter, except one ơ̆ (Bahnar, in a title in the bibliography of volume 48), which collides with the horn.
  - Why the redraw sheet showed numbers for Ứ: its base letter Ư has an above anchor, inherited from U in stage 9. The overlap test left out Ơ ơ ư Ợ ợ ự (1 to 12 marks ran into the horn), but on Ư it found none. The anchor stays.
- Both groups are listed in `data/precomposed_fine.py`, which keeps them out of the measurements of `tex/precomposed_redraw_sheet.pdf`; they are shown there under "Fine as they are".

## Redraw Ḓ Ḙ Ḽ Ṋ Ṱ Ṷ and Ḍ in semibold italic (closed 2026-12-26)

Since 2026-12-31 the seven letters are snapped like the rest, with the designer's own accent (`SHIFT` + `TOP`, no longer `PLACE`): the result is the same within 1 unit, and Ḍ's dot is at −70 like the others.

Done in stage 11b (since 2026-12-27 stage 9-), in this style only: the accent below moves to where the patched below anchors put it (`data/precomposed_redraw.py`; `tex/precomposed_redraw_sheet.pdf`, "Accents below"). The letters and their widths stay, and the kerning (9e) and the space after overhangs (9c) are the same with the new accents.

- **Why:** the designer set the accent too far right of the letter's middle, by a different amount under each (across the slant): circumflex +115, +79, +41, +50, +48, +24 (Ḓ Ḙ Ḽ Ṋ Ṱ Ṷ), dot of Ḍ +144, though the macron of Ḏ is at −23. Now −35, +29, −4, +1, +11, −4, and −36 for Ḍ. The designer's italic has the circumflexes at −37 to +31, Brill bold italic at −30 to +26.
- The mark was not the cause (within 27 on the lowercase), nor the below anchors, which are the designer's own on D E N U. The SFD of this style builds these letters from the spacing circumflex, placed letter by letter; the other three styles use U+0302 at a nearly constant height.
- **Ḍ's dot keeps the designer's height:** its top is at −60, as in Ḅ Ḥ Ḳ Ḷ Ṃ Ṇ Ṛ Ṣ Ṭ Ẓ, which are not redrawn (`EDGE`); the patched anchor would have put it 27 lower than theirs. It was at −48.
- In the LangSci sources (any style): Ḍ in volume 235, Ḽ in 236, none of the others.

## L's below anchor in the italic styles (closed 2026-12-26)

Done: the designer's below anchor of L is deleted in italic (252, −110) and semibold italic (260, −110), and stage 6 sets the metric candidate: 236 and 277. Regular keeps the designer's (262; the candidate is 260.5), and semibold has the candidate (267). Ł Ƚ Ɫ Ⱡ Ŀ Ĺ Ľ and the small capitals l and ł follow L; nothing else in the fonts changed.

- A mark's distance from the middle of the letter's ink, across the slant (regular / italic / semibold / semibold italic): before +1 / +35 / 0 / −21, now +1 / +19 / 0 / −4. Small capital: before +1 / +27 / 0 / −20, now +1 / +14 / 0 / −4.
- The middle of the ink is the middle of the whole bottom stroke, foot serif to tip (within 11). The comparison fonts put marks at or near it: Gentium Plus and Noto Serif's combining marks within 5, Brill −2 to 0 in roman and +16 to +21 in italic, STIX Two about −13 in roman and +7 to +18 in italic, Junicode +12 to +23 in roman and −12 to −36 in italic.
- Not chosen: the middle of the arm alone (about 90 to 105 further right) and a point halfway to the stem (about 55 left), which no comparison font uses; the stem's axis, where only TeX Gyre Pagella's combining marks go (its own Ḷ has the dot in the middle).

## A nested ǩ as an alternate (opened and closed 2026-12-30)

Done: `uni01E9.nested` behind `cv01`, with the ordinary caron (stage 9h; `tex/nested_k_caron_test_sheet.pdf`). The default ǩ (U+01E9) keeps its caron above the ascender.

- Why ǩ only: Skolt Sami is said to use the caron above the k or nested on it (Denis Moyogo Jacquerye, TypeDrawers, 2023; no preference given). No such use was found for ĥ ȟ ḧ ḱ.
- The ordinary caron rather than the flat one, to match č š beside it.
- No PUA code, which would break searching and copying. A character variant rather than a stylistic set, since it concerns one letter. Not by language tag (`locl`), since no preference of Skolt readers is known.

## Redraw the precomposed letters on h and k (decided 2026-12-19, closed 2026-12-26)

Done: ḱ ǩ ȟ ḧ ĥ have their accent where the patched above anchors of h and k put it, above the ascender, in its capital form, in all four styles (stage 11b, since 2026-12-27 stage 9-, `src/libertinus_analysis/font_patching_accents.py`; list in `data/precomposed_redraw.py`; `tex/precomposed_redraw_sheet.pdf`). ĥ outside regular was added on 2026-12-26, to be consistent with the others. Only the accent is replaced; the letter and its width stay. The test fonts from before the stage (`-patch-redrawn`) were deleted on 2026-12-26; the sheet compares the released fonts with the patch. The decision is for these letters only; there is no wholesale redraw of precomposed letters.

- The kerning (9e) and the space after overhangs (9c) are computed before the redraw; run again on the redrawn fonts they gave the same values, and no pair got tighter (2026-12-26).
- Left as it is: in semibold italic the letter in ȟ ḧ ḱ ǩ stands 12 further right than in h, k and ĥ. It is one case of about 90 (`TODO.md`, "Normalize the side bearings").
- In the LangSci corpus (2026-12-26): ḱ in 15 books (Proto-Indo-European, Macedonian, single uses), ȟ mainly in 446, 94 and 495/496 (Lakota, Dakota, Nakoda), ǩ in 173 (Skolt Sami), ḧ in 235 (Kurdish).

Why:
- The designer put these accents in the space right of the ascender, at uneven heights. Bottom of the accent in regular (ascender top 698; the same for italic except ĥ): ḱ 511, ĥ 499, ḧ 527, ǩ and ȟ 644. Exceptions: ĥ is above the ascender (717) in italic, semibold and semibold italic, and semibold italic ḧ is just at it (699).
- The regular and italic of Brill, Gentium Plus, Noto Serif, STIX Two, Junicode and TeX Gyre Pagella put the accent above the ascender on every one of these letters they have, mostly near the middle of the letter (Gentium's ĥ is over the stem).
- No orthography was found that requires the low placement. In Laz the caron of ǩ is sometimes a stroke, as on ď, which is another form, not the low caron; none was found in the LangSci corpus. For Esperanto ĥ designers disagree between the stem and the full width; for Skolt Sami ǩ a caron nested on the k is an accepted variant.
- Not included: ď ľ ť (the apostrophe form of the caron is the Czech and Slovak norm), and ḣ, which the dot lookup keeps low with ḃ ḋ on purpose.
- Capital form: the designer uses it on ĺ (all four styles) and ĥ (all but regular), and in the comparison fonts that have flatter capital accents (all but Noto) ĥ ȟ ḱ ǩ ĺ take them, or in roman Junicode's carons a flat form of their own. In composed text the patch does the same since 2026-12-19 (`CAPITAL-ALTERNATES.md`, "After letters with an ascender").

## Decide the remaining letters of the dot lookup (stage 9b, started 2026-11-20, closed 2026-12-26)

`data/dot_letters.py` lists the letters whose dot above / below is placed at the x-height / baseline reference (`ANCHOR-HEURISTICS.md` §3, "Dots"). Decided 2026-11-21 (`ANCHOR-MODEL-HISTORY.md`, "The dot lookup"): ȡ ɖ above and ʠ ƥ ỿ below added, a derived letter's inherited dot under MIN_GAP now pushed sideways like a model dot; excluded f ð ʄ ẜ ƀ ƙ ɓ ƥ ɮ above and ɉ ẜ ẝ below. Decided 2026-12-22: the open group below added (ø ȡ ȴ ȵ ȶ ȼ ɇ ɕ ɖ ɞ ɺ ɻ ʐ ʑ ʖ ⱥ ⱦ ⱨ ⱪ ⱬ), ʇ below and đ ħ ꝥ above excluded; the sheet's open group is empty (`tex/dot_lookup_test_sheet.pdf`, `run_dot_lookup_sheet.py`). Nothing is open.
- Decided 2026-12-26: U+0329 is left out of the dot lookup (`LINE_BELOW` off), with the other below marks; reasons and gaps in `ANCHOR-MODEL-HISTORY.md`, "The dot lookup".

## Write instructions for using CGJ (closed 2026-12-26)

Done: the report's sections "Combining grapheme joiner" (what CGJ does, where it goes, "When to use CGJ") and "When to use CGJ with two marks". Two statements of the old entry no longer hold in the patched fonts: ì + tilde below does not bring back the dot of i (dot removal, 2026-11-27), and a precomposed letter before CGJ has a below anchor (stage 9).

## Dot removal (closed 2026-12-25)

Dot removal is done (2026-11-27, `ccmp_dotless`, `font_patching_dotless.py`; report, "Dot removal"). Nothing is open.
- [x] **The above-right marks remove the dot** (decided 2026-12-25: `ccmp` left as it is). U+0315, U+031A and U+0358 (class 232) stay in `@accents`, as in the original fonts, Gentium Plus, Junicode and Brill; Unicode's Soft_Dotted rule (class 230 only) and Noto Serif keep the dot (STIX Two under U+0315). None of them has a use on i or j: U+0315 marks glottalized consonants, U+031A an unreleased stop, and U+0358 goes only on o, for Taiwanese. With no meaning at stake, removing the dot is tolerable.

Decided, recorded for reference:
- x above U+033D and turned tilde U+034B remove the dot (2026-11-27); the original fonts did not.
- Left with the dot on purpose: overline U+0305 and double overline U+033F (set above the dot, not in its place); the double marks U+035D U+035E U+0360 U+0361 (class 234, spanning two letters; Unicode's rule covers class 230 only); U+0342 and U+0483 (not used on Latin i); the modifier letters ʲ ⁱ ᵢ. These marks clear the dot by 55–122 units in every style. Most comparison fonts remove it under the overline (Gentium Plus, Noto, Junicode, STIX Two) and under the double marks (Gentium Plus, Noto, Junicode, Brill), so this is a choice, not a fix.
- Closed as a misunderstanding: "a base + mark doublet or triplet should be turned into the precomposed letter by GSUB". The shaper does that, not GSUB: HarfBuzz reorders the marks canonically and composes the base with as many marks as Unicode composition allows, wherever the font has the precomposed glyph, before GSUB runs. Two above marks in the other order are not canonically equivalent and are not meant to compose (u + ̀ + ̈ is not ǜ).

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

# Closed items of sections still open in `TODO.md`

## Check the curated anchors in all styles

The example that opened the section, regular p below at (120, −319) under the stem and the other styles not, was settled on 2026-11-18: p takes the candidate in every style.

Semibold italic designer anchors far from the candidate:

- Above: Decided on the far-anchor test sheet (2026-11-18, `tex/far_anchor_test_sheet.pdf`): R and q kept, Q and y take the candidate (Q's is O's anchor). Since then stage 7c (2026-12-17) sets q and c (+39) by the rounded letter rule and Q by the peak rule.
- Below: decided 2026-11-18: r kept, t and p take the candidate, Ƣ ƣ curated (as in all styles). Since then: Æ (+123) under the stroke shared by A and E (2026-12-25), q (+115) curated on its stem (2026-11-18), j (−60) at the counter apex (2026-12-22), C (55 off) and d (−47) by stage 7c (2026-12-17), A (−41) the candidate.
- p and q below (decided 2026-11-18; on 2026-11-20 the dot below of p and q moved to the dot lookup, at the baseline, see "The dot lookup"): p takes the candidate in every style; q is on the stem's axis at the descender in every style (curated). A baseline anchor beside the descender (as in Gentium Plus and Charis SIL) was rejected: the bridge, tilde and macron below overlap the descender unless the anchor is pushed to the bowl's outer edge.
- Both italic styles, "the above-anchor of f is still the candidate and the below-anchor of j the designer's; check by eye": both are curated at the counter apex, f on 2026-12-03, j on 2026-12-22 (`ANCHOR-MODEL-HISTORY.md`, "Semibold italic").
- Regular f below 136: on the stem's midline, decided 2026-12-03.
- Regular d below (235, −110), against the designer's 221; semibold e above (249, 645), against the candidate's 232. Both settled by the rounded letter rule (stage 7c, 2026-12-17).

## Left angle above U+031A (class 3): the corner rule (replaced 2026-12-27)

Done 2026-12-23: the corner rule (stage 7d, `font_patching_corneranchors.py`; `ANCHOR-HEURISTICS.md`, "Top-right corner") gives the lowercase stops a corner anchor in all four styles, with regular's placement (foot on the x-height, ink 100 from the letter's); semibold has a corner class (5); semibold italic's mark anchor is curated (−279, 692).
- [x] `tex/above_right_test_sheet.pdf` (`run_above_right_sheet.py`): approved 2026-12-24 (U+0315 on the consonants, U+031A on the stops, the space before the next character, U+0358 on O o).
- [x] U+0315 on capitals (T̕ K̕ Č̕ …): the lowercase rule, in the patch since 2026-12-24 (`tex/comma_capitals_test_sheet.pdf`).
- [x] Semibold marks (stage 3b, 2026-12-24, `tex/semibold_marks_test_sheet.pdf`): commas U+0312–U+0315 U+0326 at 1.21 × the light style's ink, U+031A redrawn from the light style at 1.12 × its stroke.

## Mark-to-mark positioning: two above marks (2026-11-18 to 2026-12-24)

Add stacking for the common above-marks in all four styles: ring, dieresis, macron, acute, grave, circumflex, caron, tilde, breve. The designer's stacked precomposed glyphs (ḕ, ṏ, ẫ, …) could supply the mark-to-mark anchors, as the precomposed capitals do for stage 4.

The use case: a user types a letter and two above marks in a chosen order and wants them stacked as typed. Two paths: (1) HarfBuzz composes the letter and the first mark where a precomposed letter exists (a + U+0308 → ä), so the second mark attaches to a precomposed letter, by mark-to-base: it needs an above anchor at stacking height (regular ä ö ü and italic ā have one; italic and semibold ä ö ü do not, and the PDF scans found italic ö̀ and ä̀ crashing into the dots); (2) with CGJ, or a letter with no precomposed form (ŋ̈̀, ɛ̃́), the first mark stays a glyph and the second needs mark-to-mark, which the fonts barely have (regular: grave and breve as first marks; semibold italic: none). Where the whole triplet has a precomposed form (u + ̈ + ̀ → ǜ), normalization takes it and the designer's glyph decides; CGJ after the letter avoids that.

Started 2026-11-18: test sheet `tex/stack_test_sheet.pdf` (`run_stack_sheet.py`, `stack_drafts.py`; all deleted 2026-12-31 as superseded): the two paths in original and patched fonts and in draft fonts with two candidate stacking clearances. The clearance was settled by stages 9a and 9d (`ANCHOR-MODEL-HISTORY.md`, "Open decisions").

Path (1): done 2026-12-24 for lowercase letters and capitals (stage 9a, `font_patching_stacking.py`; `ANCHOR-HEURISTICS.md`, "A second above mark"; `tex/stacking_anchors_sheet.pdf`). Left out: Ľ, letters with an ascender (ď ĥ ḱ), letters with two above marks. On lowercase a double acute, breve, hook or double grave as the second mark is tight (medians 6–21; the double acute touches in semibold á, ẃ …).

Path (2): done 2026-12-24 (stage 9d, `font_patching_marktomark.py`; `ANCHOR-HEURISTICS.md`, "A second above mark on a first mark"; `tex/tilde_stacks_test_sheet.pdf`). Not covered: two below marks (d̪̥).

- [x] Kerning stops at a separate mark: done 2026-12-24 (stage 9e; "Kerning").

## SFD sources: dots, below and in ỵ

Fixed in the patch, not in the SFDs (stage 2, `font_patching_dotoutlines.py`, 2026-11-21; `ANCHOR-MODEL-HISTORY.md`, "Dot outlines"):
- The precomposed dot-below letters reference the dot above, moved below the letter (`uni0307` in regular and semibold, the spacing `dotaccent` in italic and semibold italic). The exceptions are ṃ (and regular ṇ), which reference the combining dot below `dotbelowcomb`, of another size: regular 100 against 108, italic 98 against 110, semibold 124 against 109, semibold italic 120 against 122. The patch gives U+0323 and ṃ's dot the outline of U+02D9, so composed and precomposed dots below now match in size and shape.
- The diaeresis below U+0324 is two `dotbelowcomb` 198 apart in every style, but the precomposed ṳ is built from a diaeresis (`uni0308`, or the spacing `dieresis` in italic), with smaller dots. The patch gives U+0324 the outline of U+0308.
- The dot of ỵ in the italics kept the roman offset from ạ's dot, leaving a gap of 14 to the italic tail. The patch moves it right (italic +52, semibold italic +12).

## SFD sources: combining commas

- Done 2026-12-24 (stage 3b) for U+0312–U+0315 and U+0326. In the designer's semibold and semibold italic the combining commas are drawn at the lighter style's weight. U+0312–U+0315 have 0.98 to 1.05 times the ink of regular's (or italic's), and semibold's comma below U+0326 has 0.91, where the designer's own semibold comma and quotes have 1.21 to 1.27.
- Of the options, the first was taken: embolden the combining commas (stage 3b), not derive them from the style's own comma.

## SFD sources: errors already fixed in the patch (stages 2 and 3)

- italic ɍ (U+024D): a stray reference to Ĳ and to two acutes
- semibold ɭ (U+026D): a regular-weight stem
- semibold U+0358–U+0363: copies of the capital accents
- U+0323, U+0324, ṃ: dots unlike the precomposed letters' dots; italic and semibold italic ỵ: the dot's position
- the rings of semibold and semibold italic: no heavier than the light style's

## Missing glyphs: phase 1, and the approved drafts of phase 2

- **Drafts in the patch** (stage 2, `data/draft_glyphs/`, approved 2026-11-14):
  - italic (16): Ʌ Ɇ Ɉ Ɋ ɋ Ɍ Ɏ ɏ Ỻ ỻ Ɱ Ɐ ꝥ ꞓ ꭒ Ⅎ;
  - semibold (17): the same without Ɉ, plus ẜ ẝ;
  - semibold italic (18): the same plus Ɉ ẜ ẝ.
- **Revised designer glyphs** (stage 2): semibold ɭ; ʅ (all styles); italic ɍ; U+E27F ɿ with descender; U+034F CGJ.
  - Since 2026-12-31 also the revisions on the sheet: regular ɋ and Ɋ (U+F630, U+F631), semibold Ɉ (U+F632), italic ẝ (U+F633).
- **Marks** (stage 3): about 45 in semibold, 63 in semibold italic, from U+0332–036F; semibold U+0358–0363 replaced.
- **Ʉ** (approved 2026-11-14): U with the style's own U+0336 across both stems, placed as in regular's Ʉ; the recipe reproduces regular's at 0.2% mismatch.
  - It is in `BASE_LATIN`, `BASE_CAP`, `@capitals` (all four styles) and `data/derived_letters.py` (from U, above and below).
  - It inherits U's anchors in every style. Regular's own Ʉ had no anchors before.
- **Phase 2 drafts of 2026-11-14.** None of these is in Langscitinus.
  - ꭤ (all four styles), approved: ɑ flipped top to bottom in de-slanted coordinates (`flipped()`). Gentium's ꭤ is its ɑ flipped (0.1% mismatch; rotated: 74%). In `BASE_LATIN`; stage 6 gives it the candidate (x-height).
  - ⱻ (all four styles), approved: `e.sc` turned (`turned()`). In `BASE_LATIN`; stage 6 gives it the candidate (small-capital height).
  - ˪ ˫ ˯–˸ (12, semibold and semibold italic), approved; ˹–˿ (7) approved 2026-12-31. The lighter style's outline, pushed outward as stage 3 pushes the above marks it copies (`draft_modifier()`).
    - ˹–˿ are slanted in semibold italic, as the designer's are in italic (as in Junicode; Noto Serif italic keeps all of them upright, Gentium Plus italic all but ˽ ˾).
  - ꭤ in the semibold styles inherits the fat foot serif of the designer's ɑ (see "Fat serifs in semibold ɑ ɒ ʊ ʠ" below).
    - The designer's own semibold modifiers have 1.0–1.25 times the ink of the lighter style's; this gives about 1.12.
    - `copied()`, which pushes out by the stems' difference, gave 1.7–2.9 times, so it is not used.
- The sheet's "All drafts in context" now lists, under "revised:", the designer's glyphs revised because of problems found while drafting: regular ɋ Ɋ, italic ẝ, semibold Ɉ. They are in the patch since 2026-12-31 (`"replaces"` in `data/draft_glyphs/`): ɋ and Ɋ have the tail at g's depth, semibold Ɉ has its bar centred on the stem and an advance width of 462, J's + 82 as in the other styles (the designer's 380 is J's; with it the bar passed the right edge by 29), and italic ẝ has a blunt bar with regular's overhangs.
- **ᵜ ᵝ ᵞ ᵟ** (italic and both semibold styles, drafted 2026-11-22, approved 2026-12-31): ᵝ ᵞ ᵟ are the style's own β γ δ, de-slanted, reduced to the box of regular's modifier and brought to the weight of the style's ᵛ (`draft_reduced`). Not chosen: regular's modifier slanted and pushed outward (`draft_from_regular`), which would give the italics a slanted roman design. ᵜ, a superscript ᴥ that no style has, is made that way. They have no mark anchors: they are outside `BASE_LATIN` and `BASE_IPA`.
- **Ɍ ⱻ in the semibold styles** (2026-12-31): the approved outlines were brought up to date with the patched letters they are built from (R's rounded counter corner; ᴇ, whose advance width is 20 smaller with the outline unchanged).
- ỿ was drawn by hand, approved and put in the patch on 2026-12-26 (`y_loop_sheet.py`, `tex/y_loop_test_sheet.pdf`): each style's own y with a loop of few points, regular's teardrop counter with its tip on the descender's left edge, heaviest at the left. Splicing regular's loop and sweeping a nib of fixed angle (2026-11-14) had both failed. Ỿ is still to be drawn, in the same way.

## Capital J forms in the italics

Found 2026-11-15, in the review of the report's "Precomposed characters" section: stage 9 cannot fit Ĵ to J in the italics (italic 65%, semibold italic 64%). In both italics, J (U+004A) has a tilde-like flag at the top and a short crossbar on the stem. `J.alt` has a flat top serif, and so does the J of the ligature Ĳ (U+0132, also `I_J` and `IJacute`).

| | J | Ĵ | Ɉ (draft) | Ĳ |
|---|---|---|---|---|
| italic | flag, tail to −200 | flag, J moved 47 left, tail only to −166 | flag (J's) | flat (`J.alt`) |
| semibold italic | flag, tail to −164 | **flat**: Ĳ's J, tail to −196, no crossbar | flag (J's) | flat |

- Ɉ already follows J: the draft keeps J's flag, and the candidate made from Ĳ's J was rejected (`draft_J_bar_ij`, removed from `missing_glyphs.py` on 2026-12-31).
- Italic Ĵ: done 2026-12-24 (stage 2b, rebuilt from J; it inherits J's below anchor). Semibold italic Ĵ: done the same day (stage 2b, J with `circumflex.cap`; `tex/odd_letters_test_sheet.pdf`). The table shows the released fonts.
- Leave Ĳ as it is: a ligature, with its own J.
