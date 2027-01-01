# Anchor model: history, evidence and decisions

This file keeps the detail behind the report's anchor model sections (`tex/libertinus-analysis.tex`: "Anchor model", "Italic anchor model", "Semibold italic anchor model", "Mark anchor model"): the derivations, measurements, figures, dates and rejected alternatives. The report states only the current model briefly; the numbers needed to compute anchors are in `ANCHOR-HEURISTICS.md`. Add new findings and open decisions here, and change the report only when its brief statement of the model is no longer true. It subsumes the former `MARK-ANCHOR-HISTORY.md` (2026-11-14).

## What has authority (direction set 2026-12-29)

The project began by trusting the designer's sane anchors and precomposed letters: candidates filled the gaps, and a mark anchor was right if the composed letter matched the precomposed one. It has moved step by step to geometric models: the mark-axis rule (2026-11-09), the stem-axis rule (2026-11-12), the rounded letter rule and the peak rule (2026-12-17), and, from 2026-12-26, precomposed accents snapped to the patched anchors (stage 9-). The direction is now stated: the model decides, other well-designed fonts guide it where it leaves a choice, and the accents of the precomposed letters are snapped to the anchors: put where the anchors put the combining mark, sideways (`SHIFT`) and, where it was off, in height (`FOOT`, `TOP`). The entries below that name only `SHIFT` are about the sideways part. The order is in `ANCHOR-HEURISTICS.md`, "What decides an anchor".

Entries below that argue "because the precomposed letters have it there" are the record of how a decision was made, not a rule for new ones. Settled decisions stand until they are looked at again.

**Softened the same day.** "The model decides" made every agreement with the designer look like work left over. Elliott wants to keep some continuity with the designer's precomposed letters, so the model is the default, and a consistent convention of the designer's may be kept as a recorded choice, if the accents it is taken from are not then snapped to it (`ANCHOR-HEURISTICS.md`, "What decides an anchor", 4).

**Fitted to the designer's precomposed letters** (list corrected 2026-12-29). The reasoning is circular only where stage 9- also snaps those accents to the anchors. The patch itself is stable in any case: the fits read the released accents, before stage 9- moves them. What is lost is the agreement as evidence.

- Circular in part, until it was changed the same day ("Stage 4: capital forms"): X of the capital grave, acute, double acute and double grave (stage 4; curated in italic, and semibold italic `acute.cap`). Á Í Ṕ Ẃ, for example, are among the 17 capitals that place the acute, and stage 9- snaps them to it. Stage 4 also measured from the middle of the advance lane, though many capitals now have their anchor on a stem, apex or bowl (regular Ĺ counted as 110 left, but is 2 right of L's anchor). The doubles now depend on no precomposed letter; the acute and grave on one median over the four styles.
- Above, italic U and Y (medians of their precomposed letters): the metric candidate since the same day ("U Y V above in the italic styles"). Italic a, that median until then: the rounded letter rule ("a and N above in the italic styles"). Semibold a (7 from the earlier anchor): left.
- Not circular, continuity kept by decision:
  - The dot lookup's X for b d h above and y below, and its `MIN_GAP`: ḃ ḋ ḣ ỵ are not in `SHIFT`, so their dots stay where the designer has them sideways.
  - The Y of the `.cap` anchors: the designer's heights, which within a style vary by 2 to 5 units for the acute and the grave. The later changes of height (dot, hook, Ů Ÿ Ẅ) are to given values.
- X of italic's curated symmetric `.cap` anchors (circumflex, caron, breve, inverted breve): on the axis since the same day ("Stage 4: capital forms").
- Not looked at again: the Y of marks moved on 2026-11-09 and 2026-12-03 by Δy (macron, tilde, double acute, double grave). The dots have been set level with i's since.

The clearances (Y references, 170 and 190 for second marks, K) are medians over many of the designer's glyphs. That is the aggregate use the model was built on, not this problem.

## Base anchors

### Curated anchors made into rules (2026-12-31)

283 base anchors were curated. For 147 the reason in the file could be computed, and they left the data files: 128 to the letter rules (stage 7b2) and 19 to the metric candidate (Ʊ ƣ, Ʋ until the "ink" rule later the same day, and semibold italic ư, curated only because stage 6 did not list them; regular Ƣ ʓ above). Tested against the curated values: the counter apex within 3 on all 36, the superscripts within 1 on 22, the stem's axis within 6 on 33, between the stems within 2 on 20, the foot within 1 on 9. No anchor moved more than 6, except superscript ᵞ, 7 lower, to the height of the other short superscripts. Letters that inherit moved with their base. `COMBO-COUNTS.md` did not change.

Tried and not made into rules: the stroke shared by two letters (Æ Œ ɶ: a stem is there within 4, but the rule cannot tell which; œ's stroke is curved), the letter's extreme point (A V W), the middle of the top quarter (æ S z). ɰ's height is ɯ's of 2026-11-06; ɯ has been at the reference since 2026-12-27.

The other 136, and scripted anchors that disagree with them, were on `tex/curated_check_test_sheet.pdf`.

**Part 1 of that sheet, approved and in the patch the same day** (18 of 19 proposals, 50 anchors):

- By letter rules: Ʋ above and below and ʍ below (ink), Ɔ (C's peak rule mirrored), Ə above (ə's halfway rule with O), upright ʌ below (between the arms), ɰ below at the baseline reference (its height was ɯ's of 2026-11-06).
- Inherited (stage 8): ɠ below from ɡ, Ƶ from Z, ɚ below from ə. Italic and semibold italic ɚ and semibold italic Ƶ fit their base letter less well than `MIN_FIT` and are listed in `weak_fit` (`data/derived_letters.py`). ɚ's fit compares the outline on the below side only, so the hook does not count.
- The metric candidate: ɜ and italic E below, ʙ above. For E the middle of its foot would be 8 to 14 left of the middle and its ink centroid about 30 left; neither was used.
- By hand: semibold ʀ above (as far left as regular), semibold italic D above and below (as far left as semibold and italic).
- **Withdrawn: semibold italic ʐ above** (proposed 29 further left). The offset had been measured from a box that takes in the hook. Measured from the top bar, both italics are already on its middle (263 on 264, 217 on 217).

**Part 2, parts A and B approved 2027-01-01 and in the patch** (`tex/curated_part2_test_sheet.pdf`, before and after): letter rules for 33 curated anchors and for scripted ones beside them, and regular t. 74 base anchors stay curated (part C of the sheet, not yet checked by eye).

- **Visible changes.** ȴ ɭ below: under the middle of the letter with its curl or tail (41 to 68 and 39 to 52 to the right), no longer under l's stem; the comparison fonts centre on the whole letter or stand on both sides of its middle. ʗ above: as far right of the middle as c (regular 16 left, semibold 19 right). æ below: under the shared stroke (up to 16 right; 2 left in semibold). β below: under the lower bowl without the stem, measured alike in every style; the upright styles do not move, the italics go 34 and 22 left, into the comparison fonts' range. Regular t above: the metric candidate, 24 right, as in the other styles; ŧ ƫ ƭ ȶ ʈ ⱦ inherit it, and the accents of ṫ ẗ moved with it.
- **Little or no change** (up to 7): Æ below, Œ œ ɶ, V W below, italic y below, W above, and what inherits from them.
- **The digraphs:** the shared stroke can be picked after all, as the second stroke from the left where a height crosses three or more; it gives Æ Œ œ ɶ within 7 of the curated values.
- **A cost, in the italics:** β's wide marks come nearer its stem. Gap in italic and semibold italic: diaeresis below 50 to 17 and 32 to 11, tilde below 41 to 8 and 42 to 21, inverted double arch 21 to 0 in both. The upright styles were already there, and the narrow marks keep o's gap (35 to 39).
- A rule from the top bar was tried for z and fails in italic.

**Part 3 (part C), section 1 approved 2027-01-01 and in the patch, except D above** (`tex/curated_part3_test_sheet.pdf`, before and after): 34 curated anchors to rules; 40 stay curated.

- **Stroke axes** (new): A below 7 left in italic, 22 and 15 left in the semibold styles, which had the middle of the ink; U above up to 6 left; ʌ below within 9. The models of a two-stroke letter's centre (middle of the box, of the axes, of the counter, centre of gravity) give one line only if both strokes are equally thick; the axes agree best with the curated anchors.
- **Top quarter** (new): A H æ z above, within 6. Approved for these and not for D, where it depends on the height of the cut (−51 at 15 %, −5 at 40 %): an accident. **Replaced the same day**, since a fixed fraction fits only by luck: A by its apex, H by its stroke axes, æ z by their upper part (`tex/anchor_rules_sheet.pdf`); nothing moves more than 4. The part first ended where the strokes join; since later that day it ends at the first extreme on each side (Elliott's formulation: find the part, then the middle of its tight box), which gives the same within 1 and names the features that the eye uses: ball terminal and bowl, serif and end of the bar. "Metric rule" stays reserved for the whole letter's box (roman) and advance width (italic).
- **Ʊ** to the ink rule, 17 to 23 left above in three styles; **a** below to the rounded letter rule in the upright styles, 7 and 8 right; ɚ above 4 to 12 left.
- **Inherited:** ƈ ɚ ɝ (`derived_y`), ɮ below from ʒ, and new anchors on ȿ from s, 5 right and 25 higher below in regular.
- **Withdrawn before the approval:** g above (the rounded letter rule misses semibold italic by 18, and g has the same shape in every style).
- **Open** on `tex/anchor_rules_sheet.pdf`: the remaining proposals. Each rule was tried on the outlines of six other fonts. It supports the upper part rule for Æ Z ʐ, the upper storey for R but not for B and P (the others centre those), and not the shared stroke of Œ ɶ (kept all the same). Its section 6 lists the anchors where two or more rules agree: symmetrical letters (no evidence for a rule), one stroke under two names, and a few where two features coincide (e above, C ə ǝ below, a above, æ below). On Æ above no record gives an orthographic reason; the recorded one is the shape (the empty top left of A) and the accents of Ǣ Ǽ.

Italic D above was averaged from accents since snapped to it, so its reason is circular, but the place is in the comparison fonts' range and agrees with the upright styles.


### The rounded letter rule (proposed 2026-12-06, approved 2026-12-17)

Approved as proposed on `tex/rounded_letter_rule_test_sheet.pdf`, named the rounded letter rule (one rule, two methods): the ink centroid for closed rounded letters, the halfway rule for open ones, no lean. It overrides the round rule of 2026-12-04 (`tex/round_rule_test_sheet.pdf`, kept as a record, marked overridden) and the counter axis of b d (2026-12-01), and decides p q above. Evidence, against the comparison fonts (Gentium Plus, TeX Gyre Pagella, STIX Two Text, Noto Serif, Junicode, Brill; Langscitinus is not a reference for anchoring): the ink centroid fits the closed letters best or tied (roman b d p q median 4, italic 11); on open letters it fails (median 21–45), as the eye completes the bowl, and the halfway point fits; the counters tilt, but the marks follow the slant, not the counter.

In the patch on 2026-12-17 as stage 7c (`font_patching_roundedletters.py`), X only, over designer and curated anchors. Choices made in implementing it: b d take the same X above as below (the rule was fitted on below b d and above p q; the comparison fonts follow no convention above b d); italic ƀ ƃ ƌ ɖ take their own ink centroid and italic ȡ d's plus the shift between the ascender stems, in a pass after stage 8, since stage 8 cannot fit d inside them (they were curated on their own counter axes); the curated b d ɑ ɘ ə (and italic ƀ ƃ ƌ ȡ, semibold e) anchors were removed; regular d above, whose designer anchor (218, 645) the curated anchor had masked, is deleted (`ASCENDER`). Side effect: stage 8's hook clearance of ƈ (regular, semibold, semibold italic) and semibold ȼ moved in Y with c's new X.

The round capitals O C G Q were tested separately on 2026-12-17 (`tex/round_capitals_test_sheet.pdf`): the rule does not carry over. First proposal: the precomposed letters' median. Approved the same day instead: the **peak rule**, halfway between O's middle and the letter's highest (above) or lowest (below) outline point, across the slant; Q takes O's. It reproduces the placements the designer made independently (regular O C G, italic O; the SFDs show semibold and partly italic reuse regular's accent offsets) within 1–2, italic O 8, and carries the humanist stress through the outline's peak. Halfway to O's counter peaks, more slanted, fits worse (above 17 off in total vs 12; below Ọ +9, +11 vs −1, +2). The designer's anchors on O C G Q are inconsistent (regular's disagree with regular's precomposed letters by 12 and 16; italic O vs Q 17). In the patch the same day, in stage 7c (`CAPITALS` in `font_patching_roundedletters.py`), with the peak taken as the mean x of the on-curve points at the extreme (within 1–4 units of the sheet's outline measure after halving); italic O's curated anchor (493, 850, the precomposed median) was removed, the rule giving 494. Largest moves: semibold and semibold italic C above +35, +30; italic C and G below −21, −28 (`LATIN-ANCHORS.md`, "Round capitals").

### Curated anchors that a stage reproduces within 10 units (approved 2026-12-31)

`tex/curated_trim_test_sheet.pdf` (`AUDIT.md`, finding 6): 34 curated anchors, each removed alone. 16 dropped, with no `DELETE` entry, since no designer's anchor comes back; 18 kept.

- **Dropped, off the feature they were set for** (what replaces them is nearer): Ʃ above in regular and semibold, below in semibold; semibold Ƶ above and below (now Z's), ʀ ʓ above; italic ɨ above; semibold italic ɭ ʑ ʒ above. Italic ɨ was i's anchor + 14, and i has moved 12 left since. Semibold italic ʒ had the candidate's X for a height of 667 at the height 645; ǯ moves with it, 5 left.
- **Dropped though on their feature**, a move of 3 to 4 units: italic ʉ above and below, semibold ɶ above and below, ɨ above.
- **Kept:** regular A į ʳ ʷ ʸ ᵐ ᵖ above, f r below; semibold V ɟ ɮ below; semibold italic æ ŋ ƈ ʀ above, Ƣ ɜ below. For 14 of them the designer's anchor would come back. r stands on its stem's axis and the superscripts over their middle: chosen, not rounded.

### One-foot letters below; į ị ḭ ɨ above; italic æ below (approved 2026-12-31)

- **r ɾ F, and f in the upright styles, below (q too at first, see below): on the stem's axis, by stage 7b** (`ONE_FOOT`). It gives the curated values within 3, so they were dropped. The reason is not that of the central-stem letters: the stem is all that stands on the baseline.
- **Italic r 113 → 99** (the designer's was 13 right of the stem). Macron below on r from the stem, per 1000, in the four styles: ours 0, −1, 0, −2; Brill 0, 1, 0, 2; Gentium Plus 0, 3, −3, 12; Noto Serif 1, 0, 4, −7; STIX Two 9, 8, 12, 5. Pagella and Junicode centre it under the letter (34 to 60 right). ṛ ṝ ṟ ŗ moved with it; ɍ too.
- **F:** Brill, STIX Two and Noto Serif on the stem; Gentium Plus, Pagella and Junicode under the letter's middle (83 to 115 right). Decided on 2026-12-29; unchanged but for 1 to 3 units.
- **q: under the middle of the letter, as p** (approved the same day, `tex/q_below_test_sheet.pdf`): the metric candidate, 268, 178, 273, 233, instead of the stem (386, 299, 390, 337; decided 2026-11-18). ɋ moves with it, and ʠ in the upright styles; italic ʠ had the candidate already. The evidence: Marks on p and q, in regular, italic, semibold, semibold italic, from the stem's axis, per 1000:
  - Below the descender, as ours: Brill p 131, 125, 113, 127, q −126, −123, −123, −127; STIX Two p 98, 80, 96, 82, q −122, −142, −122, −129; Pagella p 148, 90, 136, 117, q −137, −129, −136, −121 (macron). They put both letters' marks under the middle of the letter, p and q mirrored. Noto Serif puts both on the stem in the romans (2, −1; 7, 10), and in the italics p at 31, 49 and q at −153, −162.
  - At the baseline, beside the descender: Gentium Plus and Junicode.
  - Ours before: p 122, 110, 114, 125, under the middle of the letter; q 0, −1, 0, 0, on the stem. No comparison font treats p and q this differently in the romans, and the reason for q, that only the stem is there at the height of the anchor, held for p too.
  - The dot (dot lookup, at the baseline under the bowl) is mirrored on p and q. Brill does the same: its dot and vertical line stand at the baseline (tops at −70 and −41), its other marks below the descender.
- **į ị ḭ ɨ above:** inherit i's anchor (stage 8), in place of curated anchors in regular and semibold italic; ɨ (approved the same day) with the shift of its outline: 156, 314, 156, 170. Italic and semibold had none, nor had ḭ in any style. Seen only under U+033F and U+0342; the other marks go on the dotless forms.
- **Italic æ below** 327 → 320: regular's anchor, copied; the metric candidate.

### V W P F below, A P above (approved 2026-12-29)

Six capitals whose anchor disagreed between the styles (`tex/cap_anchors_test_sheet.pdf`; found on the anchor grid sheet, whose distances are from the middle of the ink). Each is now measured from the part of the letter that the mark belongs with, across the slant. Mark's distance from it, before and now, regular / italic / semibold / semibold italic:

- **V below**, the vertex: +1 / −2 / −9 / +29, now +1 / −2 / 0 / +6. **W below**, the middle between its two vertices: +19 / +7 / −15 / +23, now 0 / −1 / +4 / +3. Semibold italic's were regular's, copied.
- **A above**, the apex: now 0 / −2 / −6 / 0. Regular's apex is cut at an angle, so its line is the middle of the whole cut (the curated 361, unchanged); the first version of the sheet drew its line 15 right of it, wrongly. Semibold italic has the metric candidate (382), which the review by eye of 2026-12-01 had rejected for the designer's 354, regular's copied and 28 left of the apex. The first version of the sheet proposed 369, as far left as the other styles then were; since those are now on the line, so is this one.
- **P above**, the centroid of the ink above y 330, as semibold B: 0 / −9 / −13 / +28, now 0 / −5 / +1 / −4. It is 16 / 19 / 13 / 16 right of the middle of the ink. Not a rule for B D P R (declined 2026-11-06): D is 12 to 30 off it.
- **P F below**, the middle of the foot: P +86 / +19 / +113 / +97, F +62 / +19 / +106 / +56, now 0. Brill, Noto Serif and STIX Two have the mark there (within 14); Gentium Plus and Pagella have it under the middle of the letter, not chosen. Ƥ Ᵽ Ƒ inherit; Ƒ's marks come nearer its hook.

The metric candidate is used where it is within 6 of the line, else the anchor is curated. The accents of Ṿ Ẉ Ṕ Ṗ and of A (Á … Ả, Ấ … Ặ) were snapped to the anchors in every style (`SHIFT`); in the roman styles À and Ȁ move with Â, as ì with î. Not done: Ạ Ḁ in the italics (11 to 21).

### W F above (approved 2026-12-29)

The marks stand at the middle of the letter's ink, across the slant, in every style (`tex/cap_above_test_sheet.pdf`). Anchor X, regular / italic / semibold / semibold italic:

- **W**: 450 / 610 / 493 / 450, now 474 / 635 / 493 / 476. All but semibold's were 24 to 26 left of the middle; most comparison fonts have the marks between 10 left and 30 right of it.
- **F**: 284 / 406 / 268 / 276, now 244 / 406 / 268 / 269. Regular was the outlier, 40 right; the comparison fonts are mostly 0 to 20 right. Ƒ inherits.

An anchor within 6 of the middle was left. The others are the metric candidate, except semibold italic W, curated: its candidate (492) is 16 right of the middle.

The accents of Ŵ Ẅ Ẇ Ẃ Ẁ Ḟ were snapped to the anchors (`SHIFT`), by up to 64 (semibold Ẁ). Ẁ goes to its own anchor and not by Ŵ's amount, as À goes by Â's: that would have left its grave 60 (regular) and 76 (semibold) left, further than in any comparison font. Ẅ is in `LEVEL` too, which runs after `SHIFT` and keeps the middle that it set.

### U Y V above in the italic styles (approved 2026-12-29)

`tex/italic_above_test_sheet.pdf`. The curated anchors go, for the metric candidate: italic U 508 → 498, Y 441 → 457, semibold italic Y 291 → 319, V 313 → 328. Italic V 458 → 481 is the designer's own, 2 from the candidate (479).

- These letters are symmetric enough at the top that the middle of the advance lane, along the slant, is the middle between their stems or arms: symmetric marks land within 5 of it (7 for italic V), and within 4 on regular and semibold Y and V.
- Y and V stood on the bisector of the arms, carried up to the anchor (2026-11-07; italic Y on the median of its precomposed letters). The arms do not lean evenly, so the bisector is 12 to 24 left of the letter's middle there. Semibold italic Y was further left than any comparison font usually has it.
- Below, these letters keep their own rules (the vertex of V, the stem of Y, U's bowl): the foot is not symmetric with the top.
- The accents of their precomposed letters were snapped to the anchors in both italic styles (`SHIFT`), at most 62 (italic Ý); so were those of semibold italic Ő Ű Ȅ Ȍ Ȑ Ȕ (48, 38, −30, 42, 15, 31). Ů followed later the same day (its ring was 13 and 9 right).

### Ordinary double grave and double acute (approved 2026-12-29)

`tex/double_grave_test_sheet.pdf`. The feet of U+030F and U+030B stand evenly on either side of the letter's anchor, as those of the capital forms do; the middle of the ink is then 47 left or right.

- Before, the double grave's ink was 28 26 26 10 left (regular, italic, semibold, semibold italic) and its feet 20 21 21 35 right; the double acute's ink 50 34 40 56 right, its feet within 12.
- Giving only semibold italic the distance of the other styles (−27) was the smaller answer, not chosen: the feet would have stayed about 20 right everywhere.
- Evidence: the feet are within about 12 of the middle in Brill, Gentium Plus and most of Noto Serif (Pagella's and Junicode's semibold italics 43 and 68 right); the designer's regular ȅ ȍ ȕ and semibold ȅ ȕ were within 3.
- The accents of ȁ ȅ ȉ ȍ ȑ ȕ ő ű were snapped to the anchors (`SHIFT`), at most 51. ȉ in the roman styles no longer goes by î's amount (`SHIFT_AS`), which made up for a double grave too far right; it moved 4 and 1, not the 19 and 21 left that the sheet says.

### Acute and grave are not mirrored (decided 2026-12-29)

The grave is not to be redrawn or placed as the acute's mirror image, though most comparison romans do that. Checked instead that the asymmetry is consistent; nothing was changed.

- **Drawings:** near mirror images along the slant (mean edge difference 2 to 7). In the italics the acute's stroke is longer and thinner on the page and the grave's shorter and thicker, at one height (italic 223 × 47 and 181 × 61, regular 202 × 52 and 202 × 55), as in the comparison fonts; italic's grave thickens more than theirs (1.30 of the acute, theirs 1.06 to 1.20).
- **Weight, grave to acute:** 1.06 1.06 0.99 0.96 (regular, italic, semibold, semibold italic), capital forms 1.02 1.01 0.96 0.92 (released 1.02 1.01 1.03 0.94; stage 3c takes the lowercase marks' ratios). Comparison italics 0.91 to 1.06.
- **Place, composed:** the acute 32 to 37 right, the grave 14 to 18 left in the four styles; capitals 12 and 31 in all.
- **Place, designer's precomposed letters** (from the letter's symmetric accents, a e o u w y and capitals, medians by style): lowercase acute 33 13 38 26, grave −34 −16 −27 −22 (all together 30 and −24); capitals 18 9 16 6 and −42 −32 −43 −34. So the capitals' lean to the left is the designer's in every style; the lowercase grave stands about 7 nearer the anchor than the designer's, less than the letters differ among themselves (8 to 18).

### One height per accent (approved 2026-12-30)

`tex/accent_level_test_sheet.pdf`: what was still 4 to 9 off in height. In each style an accent has one height on lowercase and one on capitals, drawn and combining, as in the comparison fonts (Junicode's vary by up to 4, 6 on italic ṕ; Noto's Ǵ is 13 higher). A few drawn accents out of line move to the rest; where the combining mark was off, it moves to the drawn ones, along the slant.

- **Circumflex, italic:** 510 and 696, the designer's on â ê î ô û and Â Ê Î Ô Û; the other letters stood at 501–504 and 690–691, as the marks did (502, 691). The other way, the common letters down to regular's 503 and 690, was not proposed: 510 is level with italic's grave and acute (510, 511). Ŝ was 7 high in every style. Semibold's U+0302 rises 4.
- **Acute:** italic á é ó ú stood at 506, ý 507, í 520, the rest and U+0301 at 511, regular's height. Semibold italic: drawn 501–506, U+0301 510, now 504 (semibold 505). ĺ stays: l takes `acute.cap`.
- **Tilde:** Ẽ 9 low in every style; italic Ã 4 high, ã 5 low; U+0303 rises 4 in regular and italic.
- **Others:** ȁ 7 low, ǧ ǰ 6 to 7 high; semibold's U+030B 8 low; U+0309 4 high in every style (the 4 that 2026-12-01 had left); italic À Á; semibold ḫ Ḫ to U+032E, whose height is that of the other styles (2026-11-12).
- **Side effect:** the circumflex is the gauge of stage 7c, so the anchors above italic b p q u, and the accents on u p, went 1 left by rounding.

Left on purpose: Ẫ Ễ Ỗ Ẵ and semibold italic Ẳ (`LEFT`), Ů, Å, Ṥ, and differences of 3 or less.

### The last letters with one accent per side (approved 2026-12-30)

`tex/accent_final_test_sheet.pdf`: every accent still 5 or more off sideways goes to its anchor (55 accents, by at most 19), and those 10 or more off in height are levelled: the double grave of the capitals at 680/681 (Ȅ Ȍ's), the tilde below, ĺ, semibold italic ǿ, italic Â. Of 220 accents that the comparison fonts also have, 47 were outside their range and 14 are. Five base anchors were what was off:

- **y and v above, romans:** between the two arms at half the height above the baseline, the rule of n and u. An X set by eye, 12 right of the middle, was proposed first; Elliott asked whether y was not like v, and the rule gave nearly the same. Mean distance from the comparison fonts: y 6 (letter's middle 15), v 7 (14), w 12 (12), so w stays. In the italics the arms at half height give 50 to 80 right; at nine tenths they fit better than the middle (y 10 against 26), but not taken.
- **N above, regular** 346 → 353 and **H below, italic** 320 → 313: the metric candidate.
- **æ above** in italic 480 → 493, semibold 355 → 368, semibold italic 350 → 358: the middle of the letter's top quarter, the best of seven rules (9 off in the romans, 4.5 in the italics); regular's designer anchor is within 1.

What was left was in height, 5 to 9 (settled the same day, "One height per accent").

### The diaeresis, ë and Š (approved 2026-12-30)

`tex/diaeresis_test_sheet.pdf`. The foot of the diaeresis, one per style: lowercase 528, 527, 518, 518, capitals 710, 696, 694, 695, the designer's height on ä ö ü and Ö Ü. Before, the combining U+0308 was at 526, 527, 521, 524 and `dieresis.cap` at 709, 696, 703, 695; drawn ẅ ẍ were 2 to 4 lower and Ä Ë Ï Ẍ Ḧ up to 11 off (semibold Ï). In semibold this takes back 3 (capitals 9) of the 9 of 2026-11-12. The comparison fonts each have one height, within 3. ë of the semibold styles had its e drawn 4 too high.

S above in italic 402 → 390, over the middle of the upper half, 13 left of the letter's middle: semibold italic's designer anchor is there. The comparison fonts' medians on Š Ŝ Ṡ are 7, 11, 17 left (semibold italic 18, 13, 15). The evidence is thin; agreement of the two italics decided. Š's caron goes to the anchor in every style.

### Above z, and the accents of ź ž ẑ (approved 2026-12-30)

`tex/z_above_test_sheet.pdf`: z's above anchor stays, the middle of the letter in the romans and of the top stroke in the italics. In the italics the rules that read the top of the letter are 8 off the comparison fonts' ž ż, the bbox middle 22, the ink centroid 18; in the romans all of them are 9 to 10 off. ź ž ẑ go to it, by at most 15 (italic ź, to 20 right of the letter's middle; the fonts have −43 to +49, median −8).

### Below s, and the dots of ṣ ṭ (approved 2026-12-30)

`tex/s_t_below_test_sheet.pdf`: s below on the ink centroid of the whole letter, in every style: 196 → 201, 169 → 163, 201 → 202, 196 → 206. Mean distance from the dot of ṣ in the six comparison fonts, romans and italics:

| Rule | Romans | Italics |
|---|---|---|
| ink centroid, whole letter | 3 | 10 |
| bbox middle | 5 | 10 |
| peak rule (halfway to the lowest point) | 8 | 11 |
| lowest point | 17 | 17 |
| ink centroid, lower half | 24 | 18 |

The lowest point is left of the middle in the romans (5 to 45 in the comparison fonts), the lower half's ink about 20 right (the bowl): those fonts centre the dot under the whole s. t's anchors stay (12, 10, 12, 5 right of the middle): halfway between the foot and the middle fits those fonts best, but would move them by only 5 to 9. The dots of ṣ ṩ ṭ Ṭ go to the anchors; Ṭ in italic thereby leaves the fonts' range by 7, on T's stem axis.

### The height of the breve above (2026-12-30)

U+0306 raised 7 (regular, italic, semibold italic) and 10 (semibold), to y 674 in every style, so that it stands as on the designer's ă. The designer has the breve of ă ĕ ğ ĭ ŏ ŭ and of ắ ằ ẳ ẵ at one height per style, within 3: foot 500, 500, 494, 497 on ă; the combining one stood at 493, 493, 484, 490. So the mark moved and not the drawings, as with the dot above (2026-12-29); the ring's foot is at 500 too. Left: 3 or less on ĕ ğ ĭ ŏ ŭ. ă and ẵ agree exactly. A breve as the second mark (ɔ̃̆) rises with it, to a gap of 25, 25, 19, 22 (from 18, 18, 9, 15). `breve.cap` is unchanged, and so is a single breve on a small capital: its raise (`BREVE`, stage 9g) is less by the same amount.

### The height of the ring above (approved 2026-12-30)

`tex/ring_height_test_sheet.pdf`: the ring's foot at 500 in every style, on å ů ẘ ẙ (ǻ with å) and for U+030A. Before: drawn 497–498, å 510 and the others 499–500, 499–500, 484–491; combining 505, 507, 500, 501. In semibold italic the comparison fonts do not decide: their gap over å is 26 to 55, median 44, ours was 37 and is 53. The other way, U+030A 17 lower there, was declined, since the other three styles have the ring at 500. Å and Ů stay.

### Above n (approved 2026-12-30)

`tex/n_above_test_sheet.pdf`: n takes u's rule, halfway between the stems, in every style: 264 → 277, 394 → 385, 290 → 289, 284 → 272. The twelve rules of "Above a and u" on n: between the stems 3 off in the romans (bbox middle 3) and 6 in the italics (ink centroid 6, bbox middle 13). The same number as ŋ's curated anchor in regular and semibold italic. ɲ ɳ inherit, except in semibold italic, where stage 8 cannot fit them (stem match 67–69%) and the designer's stay, 8 and 9 away.

### Above a and u (approved 2026-12-30)

`tex/a_u_above_test_sheet.pdf`. Twelve rules (bbox middle, ink centroid whole and of the upper half, peak, band middles, stems, counter, halves between them) were compared with where Brill, Gentium Plus, STIX Two, Pagella, Junicode and Noto Serif put their own symmetric accents, two styles at a time; mean difference per 1000:

| Letter | Best rule | Next | bbox middle |
|---|---|---|---|
| a, romans | ink centroid 6 | 10 | 14 |
| a, italics | centroid of the upper half 8 | ink centroid 15 (in the patch since 2026-12-29) | 31 |
| u, romans | halfway between the stems 5 | 5 (upper centroid) | 7 |
| u, italics | halfway between the stems 7 (counter 6) | 8 | 18 |

So roman a takes the rounded letter rule as italic a does (regular 209 → 233, semibold 226 → 242), and u the middle between its stems in every style (255 → 265, 386 → 399, 264 → 274, 255 → 261). 33 accents listed with them; of 132 accents that the comparison fonts also have, 45 were outside their range and 3 are now. Semibold a had been curated on 2026-12-03 on the median of the designer's accents, which are now snapped to the anchor.

### Common letters with a small difference (approved 2026-12-30)

`tex/accent_common_test_sheet.pdf`: 24 accents, 5 to 19 units off, snapped sideways to the anchor. Chosen where the anchor has a geometric rule (rounded letter rule, metric candidate, or within 3 of the candidate) and the letter or one of its family is in 20 or more LangSci books. Of 96 accents that the comparison fonts also have, 35 were outside their range and 11 are now. ć in the italic styles and italic ẹ move away from the fonts' median, within or at the edge of the range. Not moved: è (as ò), and the letters whose base anchor is still to be settled (`TODO.md`).

### The grave beside the circumflex (approved 2026-12-30)

`tex/grave_circumflex_test_sheet.pdf`. Semibold italic Ầ Ề Ồ ầ ề ồ had the grave right of the circumflex (71 to 157, across the slant), the other three styles left (150 to 223), and on the capitals it was the lowercase grave. Now left, at semibold's distance (−152 to −172), with semibold's low grave on the capitals. The reason is agreement between the styles, not that left is the only correct place: both are used for Vietnamese.

- **Left** ("either side"): John Hudson, Unicode mailing list, 2002-11-17: the grave on the right "has become acceptable", "but the traditional position on the left is better" (https://www.unicode.org/mail-arch/unicode-ml/y2002-m11/0402.html), agreeing with Doug Ewell's "basic guideline", acute right and grave left (…/0398.html). Fonts: Noto Serif, Brill, Junicode; Spectral (Truong).
- **Right**: Donny Truong, *Vietnamese Typography*, "Design challenges" (https://vietnamesetypography.com/design-challenges/), lists right, either side and top, and recommends all accents on the right, for the flow of reading, but leaves the choice to the designer. Fonts: STIX Two; Minion 3 (Truong).
- **Both**: Hudson on TypeDrawers, 2013 (https://typedrawers.com/discussion/comment/6345): "legitimate variation"; in Vietnamese signage about as often left as right.
- **Top**: Gentium Plus, Pagella; Vollkorn (Truong).

Order of the marks: a + U+0302 + U+0300 is canonically ầ and gets this glyph; a + U+0300 + U+0302 is another text (the two marks have the same combining class, 230), shown as à with a circumflex above it. With U+034F between (a, U+0302, U+034F, U+0300) the grave stands above the circumflex; so it does on letters without a precomposed form (ɔ, U+0302, U+0300). In LangSci's sources a grave or acute followed by U+0302 is in two books only, volume 245 (Dagaare; the same vowel ɪ also with the marks the other way round) and once in 298 (Gyeli). Circumflex first, then a tone mark, is also Kîîtharaka (463): î û are vowel letters, the acute a high tone.

### Joined accents: italic Ấ ấ Ẳ, semibold italic ế (approved 2026-12-30)

`tex/joined_accents_test_sheet.pdf`. The designer's two accents ran into each other as one outline. The decision of 2026-12-28 on touching accents (a gap of at least 14) had missed them, because it moves one of two outlines. Now separate, with gaps of 15, 28, 14 and 21; no Vietnamese letter with two accents above has them joined in any style. The acute of semibold italic ế reaches 26 further right, so its kerning before T (−24) and V W Y (−5) goes.

### The second accent beside the first (approved 2026-12-30)

`tex/beside_test_sheet.pdf`. The first accent of the 20 letters was already where the single accent stands. Three things about the second were not consistent:

- **The dot of Ṥ ṥ** had another height in each style: its middle against the acute's −17, +14, +6, −14 on Ṥ and −1, +38, +40, +36 on ṥ (regular, italic, semibold, semibold italic), as in the release. Now it has the height it has alone (Ṡ ṡ), with a gap of 30 to the acute (it was 14 to 61). Brill, STIX Two and Gentium have the dot of ṥ higher; Noto Serif is nearest.
- **The small acute and grave of the semibold capitals** (Ấ Ế Ố Ầ Ề Ồ Ắ Ằ) were hardly heavier than in regular and italic. The designer's small accents are the full-size ones at 70 × 80% beside a circumflex and 77 × 88% in a breve; the change of 2026-12-28 (stage 3c) found only the full-size ones. Now they have the same share of the full-size accent's ink as in the light styles (0.56, 0.68).
- **Sister letters.** Seen without the letter, the two accents of Ấ Ế Ố should look the same. Italic Ầ is set by Ề, semibold italic ố by ấ, Ể by Ổ, and Ấ Ố by Ế (168 right, 77 up). The sheet had Ố by Ấ; at the approval Elliott saw that Ố stood out from Ế: Ấ and Ố both had the acute 9 higher and 15 nearer. Ế is nearest to the other styles.

### Second accents: one place on a, e and o (approved 2026-12-30)

`tex/sisters_test_sheet.pdf`. Elliott's question after the sheet above: do the two accents, seen without the letter, look the same on sister letters? Where a letter was 8 or more off, the whole group now goes by one letter. Offsets are the second accent's middle from the first's, across the slant.

- **Side by side,** before: regular ố 146 (ấ 164, ế 158), ồ −168 (ầ −154, ề −150); italic ầ −177, ồ −164, ề −152; italic Ố 143 and 9 higher (Ấ Ế 153); regular and semibold Ổ 150 (Ẩ Ể 158 to 161); semibold italic Ẩ 140 (Ể Ổ 159). Semibold italic ẩ ể ổ had 111, 131, 144, no model among them, and go by semibold ẩ: 124, as in the other styles (123 to 127).
- **Tilde above the circumflex,** semibold italic: Ễ −16, Ỗ −6 go by Ẫ (+1); ễ −22, ỗ −9 by ẫ (−2). Sideways only: the height is the letter's own.
- **Nested,** where no sister letter decides, by the other styles: the acute of semibold italic Ắ from +1 to +29, as semibold; the dot of regular ṧ 18 higher, its gap to the caron 37 (was 23), as in italic and semibold.
- **Left:** groups that agree within 7; italic Ắ, whose acute (+57) mirrors the grave of italic Ằ (−53); the gap of 25 of semibold italic ṧ; the tilde's offset, which varies between styles (Ẫ −17 in italic, +18 in semibold).

### Second accents on the slant axis (approved 2026-12-31)

`tex/nested_test_sheet.pdf`: every nested pair, and the tilde above breve and circumflex, on every letter and in every style; the sheet before it had shown only Ắ and ṧ. Nested accents follow the slant as stacked ones do; there is no upright convention for them (hook in the breve: within 10 of the axis in Noto Serif, Junicode and Pagella). They rise only about 90 to 105, so the slant shows less, and the acute and grave are beside the axis on purpose. Distances are from the first accent's middle, across the slant.

- **Acute and grave in the breve:** italic Ắ from 57 to 28, Ằ ằ from −53 and −46 to −27 and −31, semibold italic Ằ from −53 to −26; the others were at 21 to 29 and −26 to −32. This replaces the reason given on 2026-12-30 for leaving italic Ắ.
- **The dot of Ṧ ṧ in the italics** was 7 to 13 right of the axis: `NESTED_DOT` (2026-12-27) centres it by the caron's upright box. Measured from the caron's notch it is off by the same amount. Brill, Junicode and Noto Serif have it on the axis or up to 18 left. Now 0. Italic ṧ also 12 lower, as deep between the caron's arms as semibold's (15; it was 3).
- **The tilde of Ẵ Ẫ Ễ Ỗ and lowercase** was between −25 and +20, though the single breve, circumflex and tilde share one axis. Now 0.
- **The tilde's drawing on Ẵ Ẫ Ễ Ỗ** was the designer's own, about 10% wider and 5% flatter than on Ã Ñ Õ and the lowercase; now that of Ã. It ends within 4 of the breve's ends, as on ẵ (before, 15 to 19 outside).
- **Heights:** Ễ Ỗ as Ẫ, ễ ỗ as ẫ. The gap between circumflex and tilde differed by 2 to 6 between the letters; now it is equal in each style and case (capitals 20, 27, 17, 21; lowercase 39, 50, 40, 48).
- **Left:** ắ (21 to 29), the hook of Ẳ ẳ (0 to 8), Ṧ in the romans.

### The first accent as high as alone (approved 2026-12-31)

In 74 precomposed letters with two marks above and 66 composed combinations, in four styles, the first mark stood as high as alone, within 3, except the circumflex of Ẫ Ễ Ỗ (26 lower, italic 32), the breve of Ẵ (19), and in semibold italic the breve of Ẳ (19) and the acute of Ṥ (7 higher). The lower ones are the designer's, to save height, and were left on 2026-12-26 for that reason. Reversed: the circumflex stood 18 to 19 from the E of Ễ (nearest distance) against 44 to 51 on Ê, and other stacks of the fonts are taller anyway (921 to 980). Both accents went up together, so their gap stays; Ẫ now reaches 926, 927, 940, 937. Gentium, Noto Serif and Pagella do not lower the first accent, Brill and STIX Two by 5 to 17, Junicode by up to 28. Rule: `BESIDE_FIRST`; test sheet: `tex/first_accent_test_sheet.pdf`.

### Gaps of stacked accents: macron and diaeresis in regular (approved 2026-12-31)

The second mark's anchor is a fixed distance over the first mark's top, so the gap depends on how far the second mark hangs from its own anchor. Regular's macron hangs 17 to 20 lower than in the other styles (ȱ 43 against 60 to 63, Ȱ 63 against 80 to 83), its capital diaeresis 14 to 19 higher (Ṻ 50 against 34 to 36). As second marks they now stand 18 higher and 16 lower (`SECOND_RAISE`): ȱ 61, Ȱ 81, Ṻ 34, Ṏ 37. The single macron and diaeresis are unchanged. Test sheet: `tex/second_marks_test_sheet.pdf`.

### The same two accents on other letters (2026-12-31)

Counted in the TeX sources (`../raw_texfiles`, 330 books, accent macros converted): where the accents of a precomposed letter are side by side or nested, does the same pair occur on a letter that can only stack it?

- **Breve and acute or grave:** yes. Book 74 has ắ 30 and ằ 51 times and the same marks on ĭ ŭ ɪ̆ ʊ̆ ɛ̆ ɔ̆ ə̆ ŏ ĕ 274 times, in one tone notation (*gbáŋắsá*, *fúrŭ́sí*). Also 123 and 97. So the note of 2026-12-24 that the stacks of ă are Vietnamese only is wrong.
- **Circumflex and acute:** 517 has ế with î́ û́, as 624 has (Hewramî, above). 463 has only î́ û́; ɪ̂̀ ʋ̂̀ in 245.
- **Circumflex and hook, acute and dot, caron and dot:** on no other letter. ṧ is in one book (270), Ṥ ṥ in none.
- Every other book with these letters has only the Vietnamese pairs on a e o ă.

Decided: the default stays Vietnamese (as on 2026-12-24), and an opt-in feature, `cv02`, stacks the 32 letters with circumflex or breve and a second accent, with the same result as a CGJ between the two marks. `ss01` to `ss08` are Libertinus's own, so it stands next to `cv01`. Not Ṥ ṥ Ṧ ṧ, whose pairs occur on no other letter.

### ǻ, and the circumflex below (approved 2026-12-30)

`tex/ring_circumflex_test_sheet.pdf`: two older decisions that no longer agreed with the rest.

- **ǻ:** it had been left as drawn on 2026-12-27, and å's ring moved on 2026-12-29 without it, so the ring stood 27 (italic) and 29 (semibold italic) left of å's, in italic also 11 low. Now the same place. The acute's middle is 14 right of the ring's, across the slant, as the designer has it in both romans (before, 55 and −4 in the italic styles). The designer's low acute and its gap of 16 to 21 stay: Gentium, Noto, STIX and Pagella also draw a lower acute over the ring than on á, with a gap of 18 to 29.
- **Circumflex below:** the drawn one was at −41 in regular and −53 to −71 in the other styles, U+032D at −59 in all four. This ends the exception of 2026-12-29, by which the combining mark kept its height and the drawn ones theirs. Each comparison font that draws these letters has one height for both, from −42 (Brill) to −96 (Junicode).

### Heights of the comma below, ȉ, ḹ (approved 2026-12-30)

`tex/accent_heights_test_sheet.pdf`: what still differed in height between the precomposed letter and the composed one.

- **Comma below:** its top at −54 in every style, drawn and combining. Before, the drawn one was at −41 on all 15 letters in regular and at −20 to −62 in the other styles, U+0326 at −58 to −69. Each comparison font has one height for both: medians −57 (regular), −56 (italic), −53 (semibold), −52 (semibold italic), and nearer the letter than its dot below by a median of about 20. Considered: regular's −41, consistent there and also Brill's; it is the highest of the comparison fonts.
- **ȉ:** its double grave stood 27 higher than on ȅ ȍ ȑ ȕ; now level with them, as in nearly all the comparison fonts.
- **ḹ:** the macron 22 to 27 higher, 5 lower in italic: the height of the combining macron on l, inside the comparison fonts' range (regular's 38 over the l had been below it).

### The commas that Unicode calls cedillas (approved 2026-12-30)

`tex/comma_test_sheet.pdf`. Ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ (Latvian and Livonian) decompose to a cedilla, so `precomposed_redraw_report.py` left them out as attached, and only the height of their comma had been set (`TOP`). The report now reads that cedilla as U+0326. The commas stood up to 95 off the below anchor, most in italic Ŗ and Ņ (95, 91 right), and 25 of 44 were outside the range of the comparison fonts; at the anchors 4 are (regular Ģ Ḑ and semibold Ḑ by 4, semibold italic ḑ by 11). The anchors were not fitted to commas, so this supports them too. The small capitals follow the capitals. ģ, with its comma above, is not compared.

### Horned letters, and the hook above of the capitals (approved 2026-12-30)

`tex/horn_caron_test_sheet.pdf`. Reopens two decisions, of 2026-12-26 (the horned letters are fine as they are) and 2026-12-27 (the capitals' hook at 666).

- **Accents of the horned letters:** the comparison fonts have the accent where the plain letter has it, most of them within 1 unit, and mainly ỡ gives way to the horn. The designer's stood up to 46 off, by a different amount in each letter and style: italic and semibold largely reuse regular's offsets on letters of other widths. The rule is in stage 9- (`font_patching_horns.py`).
- **Hook above:** foot at 690, 24 higher, on the eight capitals and the combining capital form. On O the gap was 8, against 18 to 70 in the comparison fonts (STIX and Noto 29–30); it is 32 now. 690 is where the designer had Ỏ in all styles but semibold italic (698); on 2026-12-27 it was Ỏ that was lowered to the others. All the comparison fonts have the hook at one height on every capital.
- **Left:** the semibold horn of Ơ ơ, 22 to 28 further in than regular's, and the letters of italic ơ ư Ơ Ư, 10 to 28 wider than o u O U (`TODO.md`).

### The last accents, and the comma below (approved 2026-12-30)

`tex/accent_last_test_sheet.pdf`: the last 30 letters whose accent was 20 or more off.

- **Comma below, U+0326:** the mark was off, not the letters. Composed on S s T t it stood 16 to 26 (medians per style) right of the comma of ș ț in the comparison fonts, where the designer's own Ș Ț have it. Its anchor moved so that it stands 20 further left in every style, then ș Ș Ț went to it.
- **U above, semibold:** the metric candidate is 12 left of the middle between the stems, unlike in the other styles; curated there.
- **X above** in italic and semibold italic, **v above** in semibold italic: the metric candidate. Semibold italic had regular's anchors, copied. Its v had been kept by eye; the mark stood 38 right of the letter's middle.
- **ẗ:** its diaeresis was 28 to 44 lower than the composed one, as ṫ's dot had been. At t's anchor the gap over the t is 63 to 96; italic's 96 is above the comparison fonts' 56 to 83.
- **Result:** of 160 accents that the comparison fonts have too, 55 were outside those fonts' range before and 15 after.

### 29 base anchors, and the accents still off (approved 2026-12-30)

`tex/accent_rest_test_sheet.pdf`. Before 124 accents were snapped to the anchors, each anchor was measured against the comparison fonts: the middle of a symmetric mark from the middle of the letter's ink.

- **Metric candidate** instead of the designer's anchor. Above: K M s in regular and italic, y Z in italic. Below: K Z z n u in regular, u in italic, n u in semibold, S z in semibold italic. They put a mark 5 to 32 off the middle; the candidate is nearer the comparison fonts' median in nearly all.
  - Z below in regular (22 left) had been kept by eye; the comparison fonts are between −8 and +5.
  - u and n below in the roman styles (up to 32 left): the designer's own ụ ṳ ṵ ṷ ṉ agreed with those anchors, a consistent convention. It was given up because no comparison font has it, nor semibold italic since its own correction.
- **Italic Ʒ above:** the curated 430 had been fitted to the caron of Ǯ (circular); the candidate, 485, and the caron is snapped to it.
- **Curated**, where the middle of the letter is not where the comparison fonts have the mark: semibold D and R above (27 and 32 left), roman g above (14 left, the ear) and a below (20 left, the tail), roman t below (12 right), italic z above (the middle of the top stroke).
- **Result:** of 487 accents that the comparison fonts have too, 172 were outside those fonts' range before and 54 after, most by a few units.
- Not settled here: a and u above in regular (settled 2026-12-30 by the rounded letter rule; `TODO-ARCHIVE.md`, "Audit of the above anchors of the vowels").

### Macron heights, E above, ó (approved 2026-12-30)

`tex/accent_snap_test_sheet.pdf`.

- **Macron.** The feet of the designer's macrons ran from 704 to 745 on regular's capitals and from 723 to 765 on italic's, and italic ī ō ū ȳ stood 32 above ā ē ḡ. Each comparison font has one height for its capitals, or nearly. The height is the combining macron's, so that a composed letter agrees. This replaces "Italic macron" (2026-11-12), which left them as drawn.
- **E above, italic styles:** the designer's anchors (413, 273) put a symmetric mark 15 and 11 left of the middle of the letter; the metric candidate (444, 292) puts it 16 and 8 right. The comparison fonts' medians are from −10 to +18, Junicode's +46 and +48. In semibold italic the anchor explained only 19 of the 52 to 64 by which Ě È É Ḝ were off; the rest was the accents. They moved in every style, as A's did.
- **ó:** the acute was 22, 62, 15 and 56 left of o's anchor, in the italics even left of the letter's own symmetric accents. ò was within 15 and stays.

### a and N above in the italic styles (approved 2026-12-29)

`tex/italic_a_test_sheet.pdf`.

- **a, both italic styles:** the rounded letter rule (closed: ink centroid in o's band), as ɑ d q: italic 356 → 383, semibold italic 251 → 262. Italic a has one storey, a bowl and a stem; it had been left out of the rule. The designer centred the accents on the bowl's opening and ignored the stem; all the comparison fonts but Noto Serif set them 9 to 49 right of the opening's middle, as the rule does. The first proposal, the metric candidate (380 in italic), was dropped for the rule.
- **N, italic only:** the designer's anchor was 38 left of the middle between the stems; the metric candidate (476 → 514) is on it. The other styles are within 4 of the candidate.
- The accents of the precomposed letters on a, of italic Ń Ǹ Ň Ñ, and the ring of Ů were snapped to the anchors (`SHIFT`), at most 58 (italic á, semibold italic ȁ). ấ, whose italic acute is drawn apart from the combining mark, goes by ầ's amount (`SHIFT_UNFOUND`).
- á à ȁ were first to wait for a review of the ordinary acute and grave. Not needed: from the anchor the acute stands 32 32 36 37 right and the grave 17 16 18 14 left (regular, italic, semibold, semibold italic), alike in every style and inside the range of the comparison fonts. Only semibold italic's double grave differs (10 left, against 26 to 28).
- Italic a's outline, whose bowl runs into a flat stem top, is not an error: Linux Libertine 5.1.6 has the same points on the curve, less one on the flat top.

### i ı l below in the italic styles (approved 2026-12-27)

Left out of the stem-axis rule on 2026-11-12, because the curled foot pulls the optical centre right of the stem. Now under the middle of the foot, from the stem's left edge to the tip of the curl (outermost ink at y 6 to 30, across the slant), as decided for L below on 2026-12-26.

- The middle of the foot is right of the stem (carried down at the declared slant) by 30 (i) and 36 (l) in italic, 31 and 31 in semibold italic. The anchors were 1 to 8 right. Brill, STIX Two and Noto Serif (except ị) have the dot 32 to 80 right; the designer's own ị in semibold italic was already within 1 of the middle of the foot.
- X: i ı 115 to 143 and l 99 to 132 in italic; i 153 to 177, ı 153 to 179, l 138 to 162 in semibold italic. ɨ ł ŀ ɫ ɬ ƚ ⱡ ɩ go under their own foot; stage 8's stem midline shift had put semibold italic ɫ ɬ ƚ 32 right of it. ɭ and ȴ, with a tail for a foot, keep their earlier anchors, now curated.
- The accents of ị ḭ ḷ ḹ ḻ ḽ were snapped to it (italic +15 +38 +39 +39 +24 +23, semibold italic −1 +10 +17 +17 +11 +9), with kerns in italic for ị ḷ ḹ before j and ḭ before f g.

Declared or attested slant: at the stems' own angles the marks of I i l would be 3 to 4 off in italic and 7 to 9 in semibold italic; the declared slant is kept (decided 2026-12-25).

### R and other letters on two feet, below (approved 2026-12-27)

Question: should the mark below an italic R stand along the slant or straight below the feet, as the designer's italic Ṟ seems to (`tex/feet_below_test_sheet.pdf`)? Distances are from the middle of the feet (left serif to the tip of the leg), across the slant, + is right.

- **R**, regular / italic / semibold / semibold italic: 0 / −18 / −28 / −15. The comparison italics have it at −16 to −37 (Brill, STIX Two, Gentium Plus, Pagella), Junicode at −3, Noto Serif at +41. Straight below the feet is +21 to +24; the designer's italic Ṟ (+27) and semibold italic Ṛ Ṟ (+30, +36) are near it, his italic Ṛ (−22) is not.
- **K A h k n** in the italics are within the comparison fonts' range or near it. Straight below would be a rule for all of them, against most of the fonts. Not chosen.
- **Regular R** had the metric candidate (301), at the middle; the comparison romans are 20 to 48 left, except Noto Serif (2 left). Curated at 276, 25 left.
- **N** has a serif on its left foot only, so the middle of its feet is left of where every comparison font has the mark (+29 to +66 in their italics). The middle of its ink does not serve either: semibold italic's upper left serif reaches 60 further left than the lower one, which no other style's does. Measured from the middle between the axes of the two stems, halfway up: −5 / +18 / −6 / −27; the comparison italics are within 12 (dot and macron), but Junicode 23 to 47 left and Noto Serif bold's dot 20 right. Both italics moved to 0: italic 310, the metric candidate; semibold italic 375, curated, since the candidate (361) is 14 left. The designer's Ṇ Ṉ (+21, +24 in italic; −18, −1 in semibold italic) moved with it, and italic Ṋ (27 right).
- **N and R, measured again (2026-12-30), nothing changed.** N: the middle between the axes of its stems is the metric candidate within 1 in regular and italic (353, 310) and 7 in semibold (354); only semibold italic (361 against 375) needs its curated anchor. Regular keeps the designer's 348. R: the ink's centroid is 5, 14, 1 and 22 left of the mark (regular, italic, semibold, semibold italic), and in Brill, Gentium Plus and STIX Two 2 to 27 left of it (in semibold Gentium Plus 3 right). The bowl and stem outweigh the leg, so the middle of the ink's mass is left of the middle of the feet. The italics are at the metric candidate or 6 from it (254, 282); it does not serve in the romans (301, 320 against 276, 292). An explanation of the anchors, not a rule in the code.
- **X** in semibold was 36 left of the middle; the comparison romans are between 15 left and 1 right. Now the metric candidate, 354, at the middle. Regular's (16 left) and the italics' (4 and 23 left) are the designer's, kept.

### U, Y and semibold D below (approved 2026-12-26)

Found while comparing the precomposed Ụ Ự Ỵ Ḓ with other fonts (`tex/accent_shift_test_sheet.pdf`). Distances are where a symmetric mark lands, across the slant, + is right; order regular / italic / semibold / semibold italic.

- **U**, from the middle of the letter's ink: −3 / +26 / 0 / −3. Italic's anchor (308) was the designer's, but the designer's own Ụ has its dot at +2, and the comparison italics lie between −6 and +12 (Brill, Gentium Plus, Noto Serif, STIX Two, Pagella; Junicode −53 and −60). Semibold italic's (328) was regular's X, 20 left of the bottom of the bowl. Now the peak rule, with U's own middle for O's. It gives regular 326 (the designer's 328). The metric candidate was not chosen: 294 in italic, 11 right of the middle, and 331 in semibold italic, still 17 left of the bowl's bottom.
- **Y**, from the stem's axis: 0 / +13 / +1 / −12. The comparison fonts have it on the stem, within 9 (Junicode italic −27). Semibold italic's curated anchor (277, "italic lane") is removed. Now the stem-axis rule, below only: 294 / 258 / 315 / 290. Its stem is found as the pair of edges that reaches lowest, because the arms are taller (`FOOT`).
- **D**, semibold only: it had the metric candidate (352, the middle); the comparison romans are 10 to 46 left of the middle, regular's designer anchor 27. Curated, 325.

### Roman

The model in full, as the report stated it until 2026-11-14. Every font has five vertical reference lines (ascender, capline, x-height, baseline, descender). Each glyph has a tight bounding box and an ideal bounding box, where it seems to live once the overshoots of bowls and serifs are discounted; the design goal is that the top and bottom of the ideal bounding box are reference lines, except for non-full ascenders and descenders. The clearance is the vertical distance between the ideal bounding boxes of base and mark. In a consistently designed font it is the same for every glyph at a given reference line (dots should not dance below the baseline from letter to letter, and acutes and graves on letters of the same height sit at the same height). In Libertinus it is encoded in the base anchor: above-anchor Y = top of the ideal bounding box + the clearance of the nearest reference line, below-anchor Y = bottom − that clearance; for a non-full ascender or descender the edge is not the reference line, but the clearance is the same. X is at the horizontal optical centre, which depends on the letterform and on what the designer thinks looks best; for a mostly symmetric letter in roman the candidate is the bbox midpoint.

Mark anchors: a symmetric mark's anchor is at its horizontal centre, an asymmetric one's (acute, grave) a few units to one side. An above-mark's anchor is about 140 above the bottom of its outline: near the top of a tall mark (circumflex), above the top of a short one (macron, dot). An x-height base's above-anchor is 216 above the x-height, so the bottom of a tall mark is about 75 above the base.

Noto, for comparison (report, Figure 2): base below-anchor on the baseline, above-anchor at the x-height, overlay inside the glyph; the mark's anchor at the origin (0, 0) with the outline drawn below it. So Noto encodes the clearance in the mark, Libertinus in the base.

### Italic

The lane midline is `X = W/2 + Y tan θ` (θ = 12°). The height in the formula is the anchor's own height (edge of the ideal bounding box ± clearance), not the reference line's, so Y must be found before X; a 10-unit error in Y moves X by about 2. Worked values: above-anchor at W/2 + 137 (x-height, ay = 645), W/2 + 181 (capital, 850), W/2 + 189 (ascender, 890); below-anchor at W/2 − 23 (baseline, −110), W/2 − 68 (descender, −319). A mark's anchor is at `C + Y tan θ`, C being where its axis meets the baseline (the outline's horizontal centre with the slant removed); an asymmetric mark keeps its roman offset from the axis. The midline is a geometric centre, not an optical one.

### Semibold italic

The derivation, as the report stated it until 2026-11-14.

- **The designer's anchors are regular's.** 42 of the 44 above- and below-mark anchors, and 319 of the 384 above- and below-anchors of bases, have exactly regular's coordinates. They do not follow the slant: an above-anchor sits left of where the italic model puts it by roughly the amount the slant has moved the outline at that height, for base and mark alike, so the errors cancel when the anchors meet and the mark's axis lands near the base's midline.
- **Shift k.** For a base anchor `k = W/2 + Y tan θ − X`; for a mark `k = C + Y tan θ − (X − d)`, with d the mark's offset from its axis in regular (0 if symmetric; −32 for the acute). A mark lands `k_mark − k_base` right of the base's midline. Figure 4 of the report: n above k = 170, macron k = 141, so the macron lands 29 left of the midline of n. With K = 150 the model's positions would be 20 right of n's designer anchor and 9 left of the macron's.
- **Why k varies.** A copied X carries no slant, so k ≈ Y tan θ at the anchor's own height plus a small amount from how the outline was drawn: comma above U+0313 (anchor Y 605) k = 125, hook above U+0309 (Y 765) k = 168. Only differences of k move a mark off the midline, so any single value works if every base and mark anchor uses it.
- **K.** K = 150 above (median shift of the designer's above-marks; most 132–168) and −12 below (median of the below-marks; most −23 to −4), taken from the marks so that most designer mark anchors already conform. The designer's base anchors have median shifts 139 above / −1 below on lowercase Latin and IPA, 173 / −5 on capitals. tan θ = 0.2035.
- **Candidates.** `ax = W/2 + ay tan θ − 150`, `bx = W/2 + by tan θ + 12`: W/2 − 19 (x-height), W/2 + 23 (capital), W/2 + 31 (ascender); W/2 − 10 (baseline), W/2 − 53 (descender). Semibold italic n, W = 606: ax = 284, bx = 293; the font has 264 and 265, regular n's values.
- **The cancellation is approximate.** A mark's k grows with its own anchor height, but the designer's base anchors sit near W/2 − 9 at every height, so they do not move right for a capital or an ascender. The error of a mark on a base grows by 2 units for every 10 of height difference between the anchors. Median distance of a designer base anchor from the candidate: about 20 (lowercase), 30 (capitals).
- **Never the italic model (decided 2026-10-12).** A base anchor without K would put every above-mark about 150 too far right, since the marks carry K. The patch keeps conforming designer anchors and moves only the others: a base anchor to the candidate, a mark anchor to `C + Y tan θ + d − K`.

What the patch corrected in the original font:

- The capital forms of the above-marks (`grave.cap`, …) lacked K and landed 160 to 190 left of the middle of a capital; set from the precomposed capitals, with K (stage 4).
- The above-anchors of a, s, h and J were set with the slant, as in italic, so marks landed 130 to 190 too far right; deleted and replaced by candidates (stages 1 and 6).
- Marks whose k was far from K (dieresis, tilde, inverted breve, hook above, koronis, right tack below, tilde below): on the model by the mark-axis rule or curated anchors (see "Mark anchors" below).
- Many capitals and other letters far from the candidate now have candidates, curated or stem-axis anchors, or inherited anchors; the transposed anchors of ʮ and ʯ are replaced by candidates.

Open as of 2026-11-14, with later decisions. Since then W, A, P, Æ, q, j, C, d and c have been decided (sections above); D B X ȵ above and D below are still open (`TODO.md`, "Check the curated anchors"):

- The bowl capitals and a few others keep the designer's above-anchor, 40 to 60 left of the candidate: D, B, W; A and X about 30 left, P 32 right. To be curated one by one (no bowl-capital rule; declined 2026-11-06). On 2026-11-18 R was kept and Q given the candidate, which is O's anchor (Q's bowl is O's).
- Designer below-anchors far from the candidate: Æ (+123), q (+115), j (−60), C and D (±55), d (−47), A (−41); above, ȵ (−63) and c (+39). On 2026-11-18 r below was kept, t and p below and y above given the candidate, and Ƣ ƣ curated in every style (far-anchor test sheet). Æ below was decided again on 2026-12-25: under the middle of the stroke shared by A and E in every style (471, 426, 510, 476; semibold's rule since it was curated); regular and semibold italic had the designer's 549, italic 504, all about 75 right of the stroke. The same day Œ and œ took the same rule: below under the shared stroke in every style (Œ 460, 395, 450, 447; œ 408, 351, 428, 424; before, the metric candidate's midpoint except in regular œ, 13 to 32 left of it), and italic Œ above over it (599, was 575), as the designer's above anchors are in the other styles; semibold italic æ below, regular's anchor copied (24 left of the stroke), was deleted for the candidate.
- Overhanging letters: the below-anchor of j is the designer's in both italic styles; to be checked by eye. (f was decided on 2026-12-03, next item.)
- f, above and below (2026-12-03, `tex/f_anchor_test_sheet.pdf`): curated in all four styles. Above: the counter apex, the X of the highest point of the upper arch's underside, right of the stem, carried to the anchor's height at the slant (regular 255, italic 451, semibold 268, semibold italic 300, less K). In roman it equals the dot of the designer's ḟ (254, 266); in the italics ḟ's dot sits more upright (implied 407, 275), and the arch apex (the top of the arch) is 24–45 right of ḟ. Below: in roman on the stem's midline (regular 136, semibold 154; the candidate, 226, was 70 right), as in every comparison font's roman f; in the italics, where f descends into a hook, the counter apex, the X of the lowest point of the lower hook's upper edge, carried at the slant (italic 8, semibold italic 14, plus 12 for K below), at y −319. The comparison fonts split on italic f below: at the baseline beside the descending stem (Gentium Plus, Junicode, the designer's italic (222, −111)), at descender depth between the stem and the curl's tip (STIX Two about 0.45 of the way, Brill 0.53; the counter apex is at about 0.47), or under the curl (Noto Serif, about 0.8). The slanted stem midline at −319 (85, 101) was rejected.
- f ſ below (2026-12-22, `tex/f_dot_below_test_sheet.pdf`): reconfirmed that every below mark goes under the hook in the italics, the dot included, not the dot alone beside the stem at the baseline (the designer's italic f, Gentium Plus for f ſ, Junicode for f ƒ): Noto Serif, STIX Two and Brill put marks under the hook on f ſ ƒ ʄ, no comparison font places the dot apart from the other below marks, and at the baseline the dot finds no clear position on ſ ẜ ẝ. The reason for the counter apex, recorded now: it is the bottom of the cup the hook forms, 3–25 units from the hook's lowest ink point, so the mark is centred under the lowest part of the letter, as under the bottom of o's bowl; the stem's axis is about 80 right of it and the hook's tip about 90 left. Italic and semibold italic ſ, which had stage 6's metric candidate (82 and 121, 69 and 105 right of f's), are curated at their own counter apex (13, 18); ẜ ẝ inherit from ſ. The same day the counter apex was extended to every letter whose descender curls left, in all four styles: j ȷ ɟ ʄ ʝ ƒ curated (j had the designer's anchor: at the counter apex in italic, about halfway to the stem's axis in regular and semibold italic, a copy of regular's in semibold; ȷ ʝ the metric candidate; ƒ the older "37% from foot to stem"; ʄ inherited from ʃ; ɟ, inherited from ȷ by the stem-midline shift, which does not follow the hook, and in the italics lowered 39 and 22 to clear a hook as deep as f's, is now curated at −319 like f); ɉ inherits from j, ǰ from ȷ. Halfway between the counter apex and the stem's axis was compared and not chosen. Moves: j regular and semibold 109 → 58, italic 0 → −11, semibold italic 67 → 24; ƒ 84/35/104/60 → 60/14/88/45; ʄ about 90 left. In the comparison fonts (italic, dot below, measured from the dot's centre): Brill within 9 of the counter apex on every letter; STIX Two 10–58 right of it; Noto Serif at the hook's lowest ink on f ſ j, the stem's axis on ȷ ɟ ʄ; Gentium Plus and Pagella on the stem's axis. In Libertinus the hook's lowest ink is 2–25 left of the counter apex, so the counter apex puts the mark under the hook's bottom, a little toward the stem.
- The Hebrew ligatures U+05F0–U+05F2 have above- and below-anchors in this lookup in semibold italic only; harmless, left as they are.

### The dot lookup (2026-11-20)

The reference-line model puts every mark on an ascender or descender letter at the ascender or descender reference. For p and q below that was decided on 2026-11-18 (`TODO-ARCHIVE.md`): a baseline anchor beside the descender lets the bridge, tilde and macron below overlap the descender unless the anchor is pushed to the bowl's outer edge (italic p: a gap of o's size for the wide marks only about 160 right of the designer's 248, past the bowl's ink at the baseline, 96–349). Narrow marks are another matter: the dot is clear at the designer's italic baseline anchor (gap 43, against 78 on o) and the vertical line nearly so (4 on p, 37 on q).

The designer's precomposed letters follow a dot convention rather than the reference lines: ḃ ḋ ḣ have the dot exactly at the height of ȧ ṅ, and ỵ at the height of ạ ọ ṇ, in all four styles (regular 547..647 and −208..−108, italic 523..619 and −163..−67, semibold 510..634 and −176..−52, semibold italic 512..632 and −180..−60); ḟ ẛ ṫ put it above the top. The dot lookup restores that convention for U+0307 and U+0323 without changing the main model: a second mark-to-base lookup, after the main one, whose anchors replace the main lookup's for the letters it lists. Tested with HarfBuzz: p̣ moves to the baseline, p̱ and unlisted letters are unchanged, and a base listed for one side only keeps the main lookup's position for the other (an empty anchor makes the lookup skip). The patched fonts do not stack two below marks by mark-to-mark, so the lookup's order relative to `mkmk` does not matter for p̣̱; it is appended last.

Other fonts: Gentium Plus and Charis SIL split their mark-to-base lookups by attachment (above, below, ogonek, cedilla), not by mark width; dots and vertical lines are in the same lookups as every other mark. Gentium Plus, Junicode and Charis regular put every below mark on p and q at the baseline under the bowl; Noto Serif under the descender; Charis italic p at the baseline and q at the descender. None places the dot differently from the wider marks.

The vertical lines: U+030D goes with the dot above (`LINE_ABOVE`): every listed letter's line gap is within 1 of the line's gap on o, except semibold d (42 against 52). U+0329 does not (`LINE_BELOW` off): it collides on the italic y family (y ɏ 17, ƴ 9) and is tight on semibold p q þ ƴ ꝥ (26–30 against 39 on o).

The first list (2026-11-20, `tex/dot_lookup_test_sheet.pdf`): above b d h (designer) k þ ɗ ɠ ʠ ɮ ⱨ ⱪ; below p q y (designer) þ ɲ ɳ ɱ ɥ ʮ ʯ ɏ ƴ ꝥ (ŋ was in it at first and taken out the same day: its hook curls under the letter, so the push put the dot under the left stem, italic x 45; Gentium Plus, Charis SIL, Noto Serif and Junicode all put marks on ŋ under the descender). ʎ above is excluded: a dot at the x-height on turned y looks odd. The candidates left out, with reasons, are in `data/dot_letters.py`. Decisions of 2026-11-21 (sheet section 2 and the new section 3, letters with a hook): added ȡ ɖ above and ʠ ƥ ỿ below (ỿ exists only in regular so far; a drafted ỿ inherits from y); the four were tight in semibold only (ȡ 17, ɖ 16, ʠ 27, ƥ 23, as derived letters inheriting d's, q's, p's X); the same day a rule replaced accepting them: a derived letter's inherited dot under MIN_GAP is pushed sideways like a model dot (semibold ȡ ɖ −16, ʠ −8, ƥ +12; regular ⱪ +8; italic ɏ +52, ƴ +60, which copy the tight ỵ). Also excluded the same day: ƥ above (its hook arches over the body, like ɓ ƙ; hooks curling away from it, ɗ ɠ ʠ, are in) and ɮ above (its other above marks sit over the l). Excluded above: f ð ʄ ẜ (base not suitable for the x-height position), ƀ ƙ ɓ (the bar or hook collides in too many styles, though b and k take it); below: ɉ ẜ ẝ (base not suitable for the baseline position).

Decisions of 2026-12-22 (the sheet regenerated first: no dot anchor had changed since 2026-12-03; the dot lookup reads only the dot's mark anchors, outlines, the precomposed letters and the metric model, not the main lookup's base anchors, so the rounded letter rule of 2026-12-17 does not touch it). Below, added the whole open group but ʇ: ø ȼ ɇ ɞ ɺ ʖ ⱥ ⱦ (mildly lowered main anchor; dot at the model X, gaps 56–93), the tail and hook letters ȡ ɖ ɻ ʐ ⱨ ⱪ ⱬ, and the curl letters ȴ ȵ ȶ ɕ ʑ. The curl letters needed no rule of their own: the dot stays at the baseline reference and is pushed only sideways (ȴ +4 to +60, ȵ −24 to −64, ȶ +36 to +56, ɕ 0 to +24, ʑ +64 to +76), and the gap is the shortest distance between the outlines, so it is already the diagonal clearance to the curl; every one is at the style's MIN_GAP, as the approved letters are. (The red values on the sheet for these letters are U+0329's gaps, which `LINE_BELOW` keeps out of the lookup.) ʇ below is excluded: it is treated as a letter with a central stem, so the dot follows the other below marks under the stem, as for ɟ ʄ. Above, đ ħ ꝥ are excluded with ƀ: the bar crosses the stem where the dot lands, and the push to MIN_GAP moves it far off the letter (đ 68 to 100 left, ħ 108 to 164 right, ꝥ 116 to 140 right, ƀ 72 to 140 right); none has a precomposed form, Gentium Plus, Noto Serif, STIX Two, Brill (and Junicode on ħ) put a composed dot above the ascender on all of them, and no use in linguistic notation is known. ƀ's reason was corrected: it is clear in every style, not colliding. Not recorded, because the sheet's rule (clear in all four styles) already leaves them out: ɦ above, ƫ ɣ ɸ ʂ ʝ below (clear in some styles only); the letters with no clear position in any style. The decisions on hooks follow one principle: a hook that turns away from the dot (ɗ ɠ ʠ above; ɖ ʐ ɻ ɲ ɳ below) is in, a hook that turns toward it and arches over the body (ɓ ƙ ƥ above, ŋ below) is out. The retroflex letters split by shape, not by decision: ɖ ɳ ʐ ɻ take the dot at the baseline beside the hook, ɭ ɽ ʈ (no clear position) and ʂ (some styles only) keep it under the hook at the descender; a dot below and a retroflex hook rarely occur together.

Since HarfBuzz composes y + U+0323 into ỵ (and ý + U+0323 into ỵ + acute), y's own dot anchor is reached only with CGJ; it matters through the letters that inherit it (ɏ ƴ), and the y-family precomposed letters' inherited dot-below anchors are never reached. Likewise b d h + U+0307 become ḃ ḋ ḣ, but ḅ ḍ ḥ + U+0307 use their inherited dot anchors. Known tight cases kept: italic y family below (the designer's ỵ itself has a gap of 14), semibold d above (28, from ḋ), regular ⱪ above (55).

Decision of 2026-12-26: U+0329 stays out of the dot lookup (`LINE_BELOW` off), so it keeps the main lookup's position. The gaps given above for 2026-11-20 are out of date: at the dot's position the line is now clear on the italic y family and on semibold p q þ ꝥ (40 or more, against 38–40 on o). It would be tight on ȴ (24–26) and ȶ (28–36) in all four styles, semibold ƴ (34) ȵ (34) ɕ (22), italic ɇ (34) ɞ (24) ʖ (25), and semibold italic ɇ (18) ȵ (29) ɕ (33), so it would need a separate class without those letters. The gain would be small: of the listed letters only ɻ ʐ (2 books each) and ɲ (1) occur with U+0329 in the LangSci books, and the line is clear on all three where it is, only lower.

### The corner rule for U+031A (2026-12-23; replaced 2026-12-27, next section)

The designer's corner anchors (class 3, `right`) for the left angle above U+031A: regular 48 bases, italic f and w only, semibold italic 39 (26 of them regular's verbatim, on slanted letters), semibold none (U+031A was in `top_punkt`, merged into above in stage 1). Measured on the ink of regular's letters of A–Z a–z that have one (HarfBuzz, 2026-12-23): on lowercase letters the mark's foot is on the x-height (7 below it), the ascender letters b d h included; on capitals 72 below the top. The nearest ink distance between mark and letter: lowercase median 106, capitals 90, single letters 42 (d) to 216 (q). So the designer's lowercase convention is a fixed height and a distance, not a fixed offset from the bounding box: the horizontal offset from the letter's right edge ranges from −67 to +343.

Decided (2026-12-23): regular's placement, by rule, for the lowercase stops only, in all four styles (`ANCHOR-HEURISTICS.md`, now "No audible release"). Gentium Plus, the comparison asked for, has no anchor for U+031A: it is a spacing glyph (advance 701) drawn after the letter with its foot 25–64 above the x-height, so it stands 100–266 from most letters and collides with the hooks at the top (ɗ ɠ ʛ ƈ ʠ: 0–2). Test sheet: `tex/corner_test_sheet.pdf` (`run_corner_sheet.py`).

With it: semibold gets a corner class (class 5, appended so the other indices do not move) with U+031A in it, its mark anchor set 24 right of its outline's left edge and 156 above its bottom, regular's relation; on other letters it is now unpositioned (it was at the above anchor after stage 1). Semibold italic's mark anchor, regular's (18, 580) on an outline drawn 223 left and 112 higher, so that the mark landed over the middle of the letter (median 328 left of the right edge), is curated to (−279, 692): the median shift that puts the designer's corner anchors where regular's put the mark, over the 32 letters of A–Z a–z with one in both styles (297 right, 112 down; single letters 180–382 right).

### U+031A after the letter, like the release marks (2026-12-27)

Decided by Elliott on `tex/corner_test_sheet.pdf`, in place of the corner rule. The mark is IPA "no audible release"; the chart lists it with dʰ dⁿ dˡ, which say how the stop ends and are written after the letter. So it goes in their place, not on the letter as the tacks do, which say how the sound is articulated.

Evidence:
- **TIPA:** `\textcorner` is a character of its own typed after the letter (`t\textcorner`), where the tacks are accents with an argument (`\textraising{e}`). In tipa10 its foot is 18 above the x-height and its top 21 below the ascender, on every letter. **Gentium Plus and Noto Serif** set U+031A after the letter with a width; **Brill, STIX Two and Junicode** centre it above, higher on ascenders.
- **LangSci's books:** U+031A follows t 185, k 152, p 111, ɓ 7, b 3, c 1, g 1, and ː once; never a capital, a small capital or a nasal (the spacing ˺ is on m once, volume 415). Other marks on the letter are rare and nearly all below (ɓ̥̚ 6, t̪̚ 1; ring above with ˺ once). About 40% stand before `]`. Before ˈ: volume 563 [ˈtã.naɓ̚ˈnaχ], and across a space volume 228 [hit̪̚ ˈmɔːnlɛa].
- **Space before `]` in the sources** is no convention: after U+031A 32 of 177, after ʰ 9 of 420, after ʷ 0 of 262, after other IPA letters about 0.4%. Presumably it is typed where the mark ran into the bracket.

Tried and rejected:
- **Centred above:** reads as a modification of the letter, and rises over the ascender of k and ɓ.
- **On the upper right corner of the letter's ink:** good on d ɓ ɗ, but on k and b the highest ink is the ascender at the left, and on t the mark stands on the stem.
- **ʰ's ink distance on the left:** the corner's ink is high, so its bar came back over the letter (75 units on t in regular). ʰ's side space is used instead.
- **ʰ's right side space:** the mark was 46 from ˈ and 141 from t, so it seemed to belong to ˈ. **One width for all, set by ˈ:** too wide before `]` (143 in regular; ˡ 88, Gentium 81). Hence ˡ's distance to `]`, and more only before ˈ.

The corner rule had put the mark 100 from ɓ and 30 from ˈ in regular; now 133 and 120 (Gentium Plus 128 and 122). Checked with HarfBuzz: at least 25 to every following glyph of stage 9c's list, with a mark above or below between also; U+031A is the only glyph changed, and no other base + mark combination of the Latin and IPA groups moved (16,510 per style). Semibold italic's curated mark anchor (−279, 692) is gone, since the stage sets the mark's anchor.

Open thought, not evidence: the mark resembles the negation sign ¬ ("no" release), and is longer in Junicode (width to height 1.66) and Gentium Plus (1.38) than in Libertinus (1.02). No source for that origin was found.

### Hooks above the x-height: ʠ ɠ ʛ ɚ ƈ ɝ ƴ (2026-12-28)

ʠ and ɠ above are lowered from the ascender reference to the lowest Y at which the common above marks keep o's gap (`tex/hook_clearance_test_sheet.pdf`): ʠ 820, 804, 833, 826 and ɠ 810, 827, 823, 827 (regular, italic, semibold, semibold italic). Their hook turns away from the mark's axis, so the ascender reference left gaps of 77–108 against o's 36–46. They leave `@ascenders`: the clearance was measured with the ordinary marks, and in semibold italic the capital diaeresis would come within 14–16 of the hook. ƥ ƭ stay at the ascender reference: their hook stands over the axis.

Which above marks occur (the TeX sources of LangSci's books): none on ʛ (only ʛ̥, volume 469), ẚ or ƈ; ɚ̃ on ɚ (volumes 109, 513). On ʛ the marks a uvular implosive might take keep o's clearance or nearly so where the anchor is now (tilde 38–55, breve 40–62, ring above 56–84); only the circumflex, macron and diaeresis come close to the hook (7–46), so ʛ stays as it is, and so does ẚ.

ɚ and ƈ (approved the same day on `tex/hook_decisions_sheet.pdf`): above, Y at the x-height reference, and X for ɚ the metric candidate without its hook (212, 362, 226, 224), for ƈ c's halfway rule on its hookless outline (233, 358, 242, 238). They are curated (stage 7). Below, ƈ takes the same rule, which changes only italic (223 → 198; the other styles are within 3 of stage 8's anchor, so are not curated); ɚ keeps its curated place under the lowest point of the bowl, as ə.

ɝ and semibold ƴ (approved the same day on `tex/hook_decisions_sheet.pdf`): above, the mark stands over the letter without its hook, as on ɚ. ɝ takes ɜ's X, and Y just clears the hook, which stands over the axis, with o's gap: (194, 798), (341, 690), (217, 731), (208, 710). Semibold ƴ takes y's X at the x-height reference (265, 645), as the other styles have it; the metric candidate, centred on the whole glyph, had put it 63 to the right and 123 higher. Curated (stage 7). The gaps of these sheets were measured on points that skip the inside of straight edges; measured along the edges too, the heights chosen for ʠ ɠ ɝ are within 6 of the exact ones.

### Tails below: ⱨ ⱪ Ɲ ɲ ɳ ɖ Ƒ ɭ ȵ (2026-12-28)

Under a tail stage 8 takes the metric candidate's Y, which clears the letter's lowest point. Where the tail is beside the mark, not over it, that hung the marks too low. On these letters Y is now fixed (`tail_y` in `data/derived_letters.py`; X still from the base letter, along the slant): 24 anchors, 14 to 104 higher (`tex/hook_decisions_sheet.pdf`). ⱨ ⱪ come back to about the baseline reference, where the designer had them in regular (−111, −107).

- **Rule.** The closest mark gets the gap it has under the base letter. The marks counted are those to be expected under a consonant: voiceless, voiced, syllabic, breathy, creaky (U+0325, U+032C, U+0329, U+0324, U+0330). Counting 17 marks let the lowering tack (U+031E), improbable under a stop or nasal, set the limit. None of the 17 is now closer than 39.
- **Rejected.** Moving marks away where they are nearer than under the base letter (ʂ ʈ ɽ ʑ ʆ ƫ Ʈ Ɽ): they are clear (23 or more) and would sink further. Moves under 20 were left, except on ɳ and ɖ, for the same treatment in every style.
- Of these letters only ɲ has a mark below in LangSci's books.

### Above-right marks reconsidered (2026-12-24)

Regular's curated above-right and corner anchors on 25 superscript consonants rested on the idea that U+0315 marks glottalization on a superscript or a superscript cluster, with two examples for which no source was found. Dropped. In the `.tex` files of all Language Science Press books (`langsci/raw_texfiles`, 10,748 files, 2026-12-24) U+0315 occurs 8 times (volume 339, South Slavic: 7 on l, 1 on č), never on a superscript; U+0313 48 times, U+02BC 5,390, U+0358 none; U+031A 486 times, after a letter always a stop (t 179, k 153, p 116; books that use a TIPA macro are not counted). The Unicode Standard (17.0, chapter 7) shows U+0315 on full-size consonants, t̕ č̕ ƛ̕, beside U+0313 and U+02BC. The anchors had also raised the comma to 710–892, where Gentium Plus and Brill keep it at one height.

Decided: anchors on the consonants, in all four styles; O o and their accented forms for the Taiwanese o͘ (semibold had none, and italic's accented forms had regular's anchors, 71 left of o's and 110 left of O's); the ordinary above anchors of the superscripts are kept. The horn U+031B is not useful as a mark: shapers compose ơ ư, and the designer's ơ ư are outlines of their own (in regular ơ the horn sits at (554, 58) from U+031B's, the anchors give (550, 40); U u have no anchor), already so in Linux Libertine 5.3.0.

The corner rule's 100 units pushed U+031A into a following `]` on d and ʔ in all styles and on t in the semibold styles, where regular's designer anchor on d had cleared it. Hence the reduced distance and the added space. Checked with HarfBuzz: every listed letter with either mark keeps 24 or more units from `] ) / ( t k l b d f h ʰ ʔ a e o p`, and no other combination of the Latin and IPA bases changed. Capitals (approved 2026-12-24, sheet `tex/comma_capitals_test_sheet.pdf`): the lowercase rule unchanged, so the comma stands beside the capital, as in Gentium Plus, Brill and Noto Serif; it had touched all but L Ł. Rejected: raising it 210, as the designer's anchors of C G O Q in regular do, since it then reads as U+0313 and crowds the caron of Č Š Ž. Known cost of the shared class: U+0358 on a consonant now follows the comma's anchor, lower than it is drawn; no use of it there is known.

### Stacking anchors on precomposed letters (2026-12-24)

Semibold č̓ put the comma beside the caron. Not a mark-to-mark problem: the shaper composes č, which had no above anchor. Of 127 lowercase letters with one above mark, 86 (regular), 117 (italic), 120 (semibold) and 88 (semibold italic) had none. Semibold italic's anchors mostly repeated regular's X at a greater height, so the second mark stood a median 23 left of the slant (up to 75, â); Gentium, Brill and Noto italics follow the slant. The designer's height above the glyph's top agrees between the styles (medians 171, 165.5, 173, 169), hence 170 for all; it does not settle a per-mark clearance (see "Open decisions", stacked above marks), and the second marks keep their own offsets.

The designer's own double-accented letters are tighter or looser and were left (approved 2026-12-24; changed 2026-12-27, below): ǖ ȫ ȭ leave 18–25 in the semibold styles, 39–66 in the light ones, where the rule gives 43–63; italic ṓ ṑ leave 14 and 5, regular 58 and 48.

Capitals (approved 2026-12-24): 121–138 of 140 had no usable anchor. "Flat" was chosen: the second mark in its `.cap` form at 190 above the glyph's top. Not chosen: "tall", the lowercase rule (170, ordinary marks), about 20 higher, with the double acute down to a median of 5–15. Flat gaps are medians 27–83, minimum 20. Both rise above the line height (894; flat typically to 965, at most 1088); the designer's own double-accented capitals stay below it only by setting the accents partly side by side (Ṓ).

X changed the same day from the base letter's axis to the drawn accent's (seen on Ẽ + grave, whose grave sat 59, 76 and 85 left of the tilde's centre in regular, semibold and semibold italic; Gentium 39–59). The designer's first accents are 20 or more off the base's anchor on 24, 79, 52 and 86 of about 260 letters (regular, italic, semibold, semibold italic), at most 87 (semibold italic É). With the drawn accent's axis the grave of Ẽ is 25, 18, 32 and 40 left. It also reproduces the two anchors of italic Ĵ that had been set by hand. Semibold italic's acute still leaned left on capitals: that was `acute.cap`'s own mark anchor (stage 4), curated later the same day (`CAPITAL-ALTERNATES.md`, "Notes by style").

### Second marks on letters with an ascender (2026-12-27)

Stage 9a had left these letters out because many of the accents stood beside the ascender. Since stage 9- redraws ĥ ḱ ǩ ȟ ḧ above it, the rule of the capitals fits them and ĺ ḹ ḟ ẛ. The gap between the letter and a second mark is then 25–83 in every style, whichever the letter. No other letter's shaping changed. On ṫ ẗ a double acute is as tight as on other lowercase letters (2; semibold −6).

None of these letters has a second above mark in the 330 LangSci books, so this is for completeness, not a repair of known text.

ď ľ ť Ľ stay without the anchor. In Czech and Slovak they take no further above mark: ď ť Ľ ľ stand for palatal consonants, length and stress are not written on them, and the long syllabic l of Slovak is ĺ, from plain l. A web search found no use of ľ with a second mark in Slovak dialectology either (not a thorough search). The drawing would not suit one anyway: a stacked notation needs a real caron over the letter, not an apostrophe beside it. l + CGJ + U+030C + the second mark gives that.

### Mark-to-mark (2026-12-24)

Tilde + tone on ɔ ɛ ɪ ʊ ɨ was the commonest collision left in the patched fonts in LangSci's TeX sources (`COMBO-COUNTS.md`; ɔ̃́ in 14 books). Approved for all above marks: stage 9a's rule applied mark-to-mark, so that ɔ̃́ and ã́ agree (gap and offset within 1 unit in every style and for five second marks; `tex/tilde_stacks_test_sheet.pdf`). This settles the open question of the clearance (one for all marks, on the first mark's axis; the "U" and "P" drafts of 2026-11-18, with a uniform and a proportional gap, were not chosen; their script `stack_drafts.py` was deleted 2026-12-31 and is in git history). The designer's own mark-to-mark anchors between ordinary marks agree: grave in regular 7-8 (caron −26), acute and circumflex in italic within 16, breve in regular 24 (caron −10); they are overridden. Kept: the anchors of the `.sups` forms, which differ by 127-170.

### Double acute and double grave as second marks (2026-12-29, in the patch)

One height for every second mark (170) left these two tight on lowercase, because their feet hang lowest from their anchors: vertical gap, median over 109 letters with one above mark, regular, italic, semibold, semibold italic:

| | before | now | single accent |
|---|---|---|---|
| double acute | 2, 2, −6, 2 | 36, 36, 29, 35 | acute 36, 36, 29, 35 |
| double grave | 7, 7, 6, 7 | 34, 34, 32, 34 | grave |

- **Rule:** the foot goes where the single accent's would be. No new number, and ã + U+030B is level with ã + U+0301. Not raising the shared anchor, which would lift every second mark.
- **Unchanged:** the double accents over a plain letter (ő ű), the `.cap` forms (after capitals and ascenders), and every other mark (compared by shaping about 600,000 strings per style before and after).
- **Corpus:** double grave 16 times, double acute 6, all over a tilde. The breve (28 times, gap 18, 18, 9, 15) and the hook above (never, 17) are left: they do not touch.

### Two marks below (2026-12-28, in the patch)

Stages 9a and 9d, downward (`ANCHOR-HEURISTICS.md`; `tex/below_stacks_test_sheet.pdf`). In LangSci's books 52 combinations have two marks below; in the patched regular 48 overlapped or lacked an anchor. Most are doubled marks (ɔ̰̰), probably typing errors, which now show as two marks. The frequent case is the macron on ǫ ę (book 398, about 1050 times).

- **Clearance 100** (gap approved by Elliott, 2026-12-28), from the first mark's lowest point to the anchor. 110, the distance from the baseline to the anchor, would repeat the letter's gap (48–87); 100 gives 38–77 (x below 17–21), near the gap between two above marks (29–63) and that of Brill (40–61) and Noto Serif (39–72). Gentium Plus has 54–125.
- **Under a cedilla or ogonek**, not beside it: so do Gentium Plus, Noto Serif, Brill and STIX Two; Junicode sets the macron through the ogonek. X is the plain letter's below anchor, reused (next point). Regular's ą Ę ę Ų and semibold italic's ą ę had a designer's anchor at −110, off to the left, which put the macron beside the ogonek; replaced.
- **Where X comes from.** The second mark is centred on what the reader sees as its support. A separate first mark (mark-to-mark), or a dot, macron or ring drawn on a precomposed letter (mark-to-base), is itself centred under the letter, so the second mark takes the first one's axis and the two line up; both paths then look alike, as above. An ogonek or cedilla is part of the letter, and the ogonek hangs to one side: its axis would push the mark off the letter. So the plain letter's below anchor is reused, only lower, and the macron on ǫ (U+01EB + U+0331) stands where it would under o. The hook affects Y alone.
- **Low line U+0332 left out** (later on 2026-12-28, user's suggestion). Its wide forms stand at y −131 to −87 whatever the letter, so in regular and italic the line crosses the g, and a second one 121 lower ran into the foot of the g. The doubled low lines in the books (g̲̲ á̲̲ é̲̲, once each) look like typing errors, as does a̱̲ (book 327); each now shows one line, as in the released fonts.

### Ogonek, hooks, cedilla and overlays (2026-12-29, in the patch, approved)

- **What was wrong.** The designer's bases are not evidence of use. In regular (410, 16) is on 75 letters, from ɭ (245 wide) to ʩ (821), and the overlays' (236, 215) is one anchor for b c d e o q ɋ ɑ. Of the letters in LangSci's books, V n ı and ž had no ogonek anchor in any style. Italic had one overlay base, J.alt; semibold had no overlay class.
- **One class, two joins.** The drawn retroflex letters continue the stem's axis (ɖ ɳ ɭ), while the drawn ogoneks stand right of it (į: 46 to 82 at the foot, semibold 20). One base anchor can serve both only if the marks' own anchors differ by that distance. The hooks' anchors were moved, not the ogonek's, because the small capitals keep the designer's ogonek anchors.
- **Which letters.** Attested in the books, plus the vowels that nasal vowels are written with and the consonants with an IPA retroflex or palatalized form. The overlays keep the whole alphabet: regular and semibold italic had most of it, and the rule needs no judgement per letter. Not covered: p̨ and the doubled ogoneks (į̨ ǫ̨ ę̨), typing errors.
- **Result** in the books' combinations (`COMBO-COUNTS.md`): 33 improved, none worse; unanchored 60 81 90 50 → 46 50 58 30 (regular, italic, semibold, semibold italic); with the cedilla 13 more, → 41 44 45 24. No other anchor, outline or width changed.
- **Cost.** In semibold the hooks on round letters (o̢) stand about 50 right of the foot's middle, because semibold's į and ǫ hold the ogonek differently. No book has one.
- **Changed on review (2026-12-29).** The ogonek on ʉ ɯ ɑ aimed at the foot as on į, so in the italics its tip hung beside the spur, whose underside slopes up; it is now on the stem, near where the designer drew it in the roman ų (16 right of the stem's axis in regular, 11 left in semibold). u d n keep the stem distance of į, because the hook shares the anchor and u with an ogonek is always ų. On V the tip stood out of the point by up to 7; it is now inside. The overlays on ɐ lay on the stroke that closes its bowl; on a ɐ g they go to the bowl's counter. e and ə keep half the x-height: the eye of e is hardly higher than the tilde, and nobody writes either with one.
- **Cedilla.** (167, −3) was on 74 letters in regular; semibold had almost none. The designer's drawn cedillas stand under the middle of the foot (within 3 of it in regular ç ȩ ţ, 7 in Ȩ) or of the first stem (ḩ Ḩ). In semibold ç ȩ they stand about 25 left of the middle; the rule keeps the middle, so o̧ differs from ç there by that much. m M: the middle foot, as STIX Two and Brill (the designer: the first). a: under the bowl, as Brill, STIX Two and Gentium Plus; Noto Serif puts it nearer the right foot. A: under the first foot, the designer's place (decided 2026-12-29); the comparison fonts centre it between the feet, where it touches nothing. Letters that shapers compose with a cedilla (c e s t d h g k l n r) need no anchor.

### Flat second marks (2026-12-24)

Decided: on lowercase the second mark stays the ordinary one, so that the tone mark has one shape on a and ã. Flat (the `.cap` form at 190) would lower the top by 14-57 and widen the gap by 1-14; not chosen (`tex/flat_stacks_test_sheet.pdf`). The designer's single accents are flat on every capital (where the mark has a flat form) and ordinary on lowercase. On the double-accented letters the designer used neither: a third, narrower acute (regular: 127 × 146 on ḗ, 155 × 107 on Ṓ, against 159 × 162 ordinary and 201 × 122 flat), and on capitals the two accents overlap in height, side by side, except in semibold italic Ṓ Ḗ Ṍ, which stack. In LangSci's TeX sources ḗ ṍ are in 13 books, ṹ 12, ṓ 10; of the capitals only Ǡ and Ổ occur, in one book each.

### The designer's double-accented capitals (2026-12-24)

Decided: 19 capitals (Ḗ Ḕ Ṓ Ṑ Ṍ Ṏ Ṹ Ṻ Ǖ Ǘ Ǚ Ǜ Ḯ Ǟ Ȫ Ȭ Ǡ Ȱ Ǻ) are split in `ccmp` (`ccmp_split_capitals`) into the capital with its first accent and a mark, and so stack like Ā́; no drawing. The designer had set the second accent beside or inside the first: the macron or tilde between the dots (Ṻ Ȫ Ṏ), the macron cut in two round the tilde or dot (Ȭ Ǡ Ȱ). No orthographic or typographic tradition for that was found (a web search, 2026-12-24); the acute between the dots is a Greek form (ΐ). Rise of the second accent over the one-accent capital, median: Libertinus 25-41, against 119-196 in Gentium Plus, Brill, Noto Serif, STIX Two, Junicode and Pagella. Kept: Ṥ Ṧ, whose dot is low in other fonts too (Ṧ 63-103; Ṥ 0-111), and the 16 Vietnamese capitals, where Brill, Noto, STIX and Junicode also go side by side. The default ế ố stay Vietnamese: Hewramî (volume 624) can write ê + CGJ + acute.

### The designer's double-accented lowercase, and nested dots (2026-12-27)

Decided, over the decision of 2026-12-24 to leave them: ḗ ḕ ṓ ṑ ṍ ṏ ṹ ṻ ǟ ȫ ǖ ȭ ǡ ȱ are split in `ccmp` in every style (`ccmp_split_lowercase`), as the 19 capitals are; the second mark stays the ordinary one. `tex/stacked_dot_test_sheet.pdf`.

- **Faults of the designer's glyphs.** ȱ against ȯ and ǡ: its dot 41 low and macron 17 low in regular, dot 9 high and macron 45 high in semibold italic. The tilde of ṍ ṏ 22 lower than on õ, but in semibold italic; italic ṓ ṑ with 12 and 2 between the accents; semibold ṹ with 5; the accents of semibold italic ḗ ḕ 50 left (italic 32). Dot and macron 16 to 23 apart in semibold and on semibold italic ǡ, comparison fonts 40 to 87; now 43 to 63.
- **Corpus** (330 books, 10 articles; Latin and IPA letters with two or more marks above: 341 combinations, 16,681 occurrences). Only 20% of the occurrences are precomposed pairs (52% one-accent letter + mark, ã́; 28% plain letter + two marks, ɔ̃́). Of the 59 books with a precomposed pair of the split kinds, 39 also have the same pair of marks on a letter without one, so ṍ and ã́ should look alike.
- **Not split.** (ǘ ǜ ǚ ḯ are since 2026-12-30, next section.) ǘ ǜ ǚ ḯ: the accent nested in, or close to, the dots, on purpose and alike in every style; 3 of 15 books mix them with stacked ä́. ǻ: not examined further (1,065 occurrences, 2 books). ṥ ṧ and the Vietnamese letters: as for the capitals.
- **Size of the dot.** Beside or inside another accent (Ṥ ṥ, Ṧ ṧ) 90% of the single dot, as the designer has it in ṥ ṧ and semibold Ṧ; Ṥ was at 100% in the semibold styles, semibold italic Ṧ at 77 × 88%. The capital accents beside it are no heavier in semibold than in regular (caron the same ink, acute −3%, single dot +43%). Comparison fonts: 80 to 100%. Alone on its level, as in ǡ ȱ and every mark-to-mark stack, the dot keeps its full size. Known mismatch: caron + dot on another letter (č̇) has a full-size dot above the caron; none in the corpus.
- **Kerning.** A split letter kerns as its one-accent letter (ḗ as ē).

### u and i with a diaeresis and a second accent (approved 2026-12-30)

Decided, over 2026-12-27: ǘ ǜ ǚ (U+01D8, U+01DC, U+01DA) and ḯ (U+1E2F) are split in `ccmp` too, in every style, and stack as Ǘ Ǚ Ǜ Ḯ, ǖ and ä́ do. The designer had nested the acute and grave between the dots; the caron of ǚ stood 0 to 11 above them.

- **Comparison fonts**, gap from the top of the dots to the foot of the second accent, median of four styles: ǘ ǜ ḯ Gentium Plus 36, STIX Two 18 (ḯ only), Junicode 30, Pagella 22, Brill 30; only Noto Serif nests them (−34), and it nests the capitals too. The designer: −38. The nested acute is a Greek form: every font measured that has ΐ (U+0390) nests it, and that character, separate from ḯ, keeps the designer's drawing.
- **Use** in LangSci's sources: ǘ 5, ǜ 7, ǚ 11 (mostly pinyin), ḯ 4 (transliterated Greek, volume 270).
- **The other decisions**, reviewed at the same time against the same fonts, letter by letter, agree with most of them: the capitals changed to stacked, the Vietnamese letters and Ṥ ṥ side by side, Ṧ ṧ and the breve letters nested.

### Note: a second mark dipping into a caron (2026-12-24)

A possible enhancement, not planned; recorded so that the evidence is not gathered twice. A narrow second mark could sit lower over a caron, its foot in the vee (č̓).

- **Now.** One above anchor per precomposed letter, 170 above its top, serves every second mark, so U+0313 on č has its foot 34–39 above the caron's top (nearest distance 73, 82, 70 and 58 in regular, italic, semibold and semibold italic). The same with a caron that stays a separate glyph would be mark-to-mark.
- **Other fonts.** Gentium Plus dips the comma (foot 7 below the caron's top in roman) by a low anchor on č, used by every mark, so a circumflex on č touches the caron. Its nearest distance is still 71, because its caron is taller (197, ours 143). The comma's foot is above the caron in STIX Two (27), Brill (45), Noto Serif (49) and Junicode (59).
- **The dot does dip in ṧ**, the one precomposed letter with a narrow mark over a caron: by 44, 3, 15 and 13 in Libertinus, 5–27 in Brill, Noto, STIX Two and Junicode; Gentium's stands 24 above. Composed č̇ has the dot 59 above, so it does not match ṧ.
- **Which marks.** Those narrow at the foot: the dot above, U+0313 (and U+0314), perhaps the acute and grave (ě́ ě̀) a little. Not the circumflex, macron, tilde, diaeresis, breve or a second caron, which are as wide as the caron.
- **How.** Not by lowering the letter's anchor. A second mark-to-base lookup for these marks on the letters with a caron, after the main one, as the dot lookup (stage 9b). For the comma, calculated and not drawn: 35, 40, 30 and 15 lower leaves about 45 between the marks, with the foot about level with the caron's top (semibold italic 20 above).
- **Use.** č̓ is an ordinary letter of Pacific Northwest alphabets (Nuu-chah-nulth); š̓ ž̓ ǰ̓ are possible in the same system, but no example was found. The dip is a matter of design: no source prescribes it.

## Mark anchors

Terms: `k` is a mark's shift, `k = C + Y tan θ − X`: the centre of the mark's outline on its own axis (C, where the axis meets the baseline) at the anchor's height, minus the anchor's X. `K` is the style's shift: 0, or in semibold italic 150 above and −12 below (`ANCHOR-HEURISTICS.md` §3). "Lower", "higher", "left" and "right" describe where a mark lands on a base whose anchor conforms. A mark lands lower when its anchor is further above its outline, and left when its anchor is further right.

### Evidence

Each mark can be checked in three ways:

1. Its X offset from its axis, compared with regular.
2. The distance between its anchor and its outline, compared with regular. The base anchors have the same Y in every style, so a mark sits at the same height in every style only if this distance is the same.
3. The designer's precomposed glyphs. HarfBuzz substitutes them wherever they exist (authors are not expected to use CGJ), so a composed combination should match them. They are not consistent between styles, though: the macron of ō was 18 units lower than the combining macron in regular, but 32 units higher in italic. Horizontally they also carry the offsets of the base anchors, so for X they can confirm a finding but not settle one: the X of a symmetric mark is set by the model (the mark-axis rule). Vertically they are better evidence: every x-height base has its above anchor at 645, so where the offset of a composed mark from the precomposed glyphs is the same on every base, it belongs to the mark's anchor.

### How mark anchors change

The mark anchors have been reviewed style by style, against regular, the designer's precomposed glyphs and the mark zone figures. There is no scripted audit of them, as there is of base anchors (`anchor_audit.py`). They change in three ways:

- The capital forms (`grave.cap`, `acute.cap`, …) are set from the precomposed capitals (stage 4).
- A symmetric mark is put on its own axis (the mark-axis rule, stage 4).
- Everything else is changed one anchor at a time, as a curated anchor (stage 7), where the precomposed glyphs support the change. For Y the evidence is the median offset of the composed mark from the precomposed glyphs. A curated mark anchor is the final anchor and obeys the mark-axis rule itself; stage 4 skips it, and reports it if it does not.

### Stage 1, semibold: the `top_punkt` class merged

The designer's second above class `top_punkt` (class 1) is merged into the above class. Its 12 marks (dot above, diaeresis, hook above, ring above, U+0312, U+0313, U+0314, U+031A, U+0351, U+0357, U+0363 and `hookabovecomb.cap`) move to class 0 with their anchors raised by 96 units, the difference between the two classes' base anchors. They sit where they did on a lowercase letter, but now attach to every base with an above anchor, not only the 24 with a `top_punkt` anchor.

### Stage 3, semibold and semibold italic: added marks

The combining marks the style lacks are added, and semibold's U+0358–U+0363, which were copies of the capital accents, are replaced. Their anchors are regular's. In semibold italic the outline is italic's, moved right 12 units, with regular's anchor. This lands the added above marks 7 to 15 units left of the model, inside the spread of the designer's own marks (k from 111 to 168).

### Stage 4: capital forms

(The X of the asymmetric accents was changed on 2026-12-29: end of this section.) In all styles the capital forms are set from the designer's precomposed capitals: on the axis for a symmetric mark, at the precomposed offset for an asymmetric one, with K = 150 in semibold italic. This fixes semibold italic, whose capital forms lacked K and landed 120 to 160 units left, and italic, where only `grave.cap` had an anchor (in the wrong class).

Italic's eight `.cap` anchors are curated (2026-11-07). Each X is fitted so that the accent lands, as a median over the capitals, where the designer drew it in the precomposed glyphs, as in regular (stage 4 had left the symmetric marks about 14 units left of them). The fit was made after italic O, U and Y took the median accent centre of their own precomposed glyphs as their above-anchor X (493, 508, 441).

**Acute, grave, double acute, double grave: one distance in every style (approved 2026-12-29, `tex/cap_accent_offset_test_sheet.pdf`).** The middle of the accent's ink from the letter's anchor, across the slant, minus is left:

| | regular | italic | semibold | semibold italic | now, every style | designer's median, four styles |
|---|---|---|---|---|---|---|
| double acute | 42 | 55 | 30 | 2 | 40 | 36 (8 letters) |
| double grave | −24 | −13 | −32 | −72 | −40 | −31 (24) |
| acute | 22 | 25 | 12 | 12 | 12 | 12 (68) |
| grave | −25 | −16 | −32 | −38 | −31 | −31.5 (32) |

- The doubles have their feet (measured 15% of the way up) evenly on either side of the anchor, as Brill, Gentium Plus, Noto Serif, STIX Two and Pagella mostly do on O and U; Junicode centres the whole ink. The first proposal was the designer's median for them too.
- The acute and the grave have one foot, so there is no such rule; continuity with the designer.
- It replaces the medians per style of stage 4, italic's four curated anchors of 2026-11-07, and semibold italic's `acute.cap` of 2026-12-24 (which already had 12). For semibold italic it also replaces the decision of 2026-11-08 to follow its own precomposed capitals instead of regular's distances: its composed double accents now stand 30 to 45 right of the designer's median there.
- Italic's capital circumflex, breve, inverted breve and caron went back to their own axis the same day (`tex/italic_above_test_sheet.pdf`): the anchors of 2026-11-07 had them 9, 13, 10 and 3 right of it, fitted to the designer's accents on the letter anchors of that time. The peak rule aims with the circumflex, so italic O C G Q and Ø moved 9 right with it (494 → 503, 501 → 510, 508 → 517): the circumflex stays where it was on them, and every other mark, which had been 9 left of the rule, is on it.
- The accents that stage 9- ties to the anchors moved with them: Á Í Ṕ Ẃ ḱ (−10, italic −13), Ì Ẁ (−6, −15, 1, 7), Ȉ (−15, −27, −8, 32), and in the italic styles À (−15, 7) and Ȁ (−27, 32). É Ó Ú È Ò Ù Ő Ű Ȅ Ȍ Ȑ Ȕ and the others are as drawn.

### Curated mark anchors before 2026-11-09 (stage 7)

#### All styles: seven tall below marks (2026-11-08)

Tacks U+0318 and U+0319, half rings U+031C and U+0339, plus sign U+031F, ring U+0325, up arrow U+034E. They rose 82 to 94 units above their anchor, against 33 to 77 for the other below marks. So at the descender's below anchor (Y = −319) each overlapped 1 to 13 of the 26 to 31 Latin and IPA descenders, and under baseline letters their median gap was 7 to 26 units, against about 40 for marks such as the vertical line below. Each anchor was moved up, X unchanged, so that the mark rises 62 above it, as U+0329 and U+0348 do. No below mark now overlaps a descender, and their median gap under baseline letters is 38 to 47. The precomposed Ḁ and ḁ confirm the ring (within 2 units in regular, italic and semibold italic). Lowering the descender reference to −342 instead also removed the overlaps, but left the crowding under baseline letters and moved every mark under descenders.

#### All styles: up and down tacks below U+031D and U+031E (2026-11-11)

Both tops are 62 above the anchor, so 48 below the baseline on an x-height letter, as the left and right tacks and the vertical line below. X is along the slant in the italic styles. The two are the same outline turned over. Other fonts level their boxes (the up tack's tip with the down tack's bar, within 0 to 11 units: Gentium Plus, Noto Serif, Junicode, DejaVu Serif, FreeSerif), and none levels the bars. Libertinus, like Linux Libertine O, put the down tack 37 units deeper than the up tack (gaps 33 and 70 on o; 45 and 58 in semibold italic). So the up tack was the tightest below mark, clearing descenders by 4 to 7 units, and the down tack among the loosest.

#### All styles: tacks below U+0318 and U+0319

X is centred on the whole outline, along the slant in the italic styles, with K = −12 in semibold italic (regular earlier, the other styles 2026-11-11). The designer's anchors, the same as in Linux Libertine O, split the difference between the outline and the vertical stroke: the stroke landed 25 to 39 units off centre one way and the outline 19 to 36 the other. Fonts that centre the tacks centre the whole outline, which is also the middle of the horizontal stroke, and none centres the vertical stroke (Gentium Plus, Noto Serif, Junicode and DejaVu Serif, within about 10 units; 2026-11-11). The tacks have no precomposed glyphs, so the model decides. They now land with each style's other below marks.

#### Semibold

- Grave and acute 30 units lower (713 to 683), as in regular. The grave keeps the designer's X = −127, 10 units (median) from the precomposed glyphs. The grave and acute tone marks U+0340 and U+0341, which stage 3 adds at 713, have the same anchors, as in regular (2026-11-11).
- Ring above lowered 27 to 715, the height of the ring in ů, and vertical line above lowered 31 to 688, as in the other styles (2026-11-01).
- Half rings above U+0351 and U+0357 (2026-11-08): after stage 1 they landed 20 to 32 units low. They now have regular's anchor-to-outline offsets, (90, 623) and (82, 613). The X of about +100 is right: semibold draws these marks right of the origin.
- Koronis U+0343 (−92, 539) (2026-11-11): the designer's is a reference to the horn and had no mark anchor. It is placed as regular's U+0313, as in semibold italic.
- Inverted breve U+0311 −217 and tilde below U+0330 −200, on the model (X = C + Y tan θ + d − K; median distance from the precomposed glyphs 11 to 4 and 13 to 4; 2026-11-06). Both have since been moved onto the axis by the mark-axis rule.

#### Italic

Tilde below centred on its outline (8 units). Double acute (−55, 725), with X moved 17 units from the designer's regular offset and Y by the vertical move.

#### Semibold italic

- Hook above U+0309 −142, inverted breve U+0311 −223 and U+0314 −91, on the model (median distance from the precomposed glyphs 26 to 8, 19 to 3, 19 to 4; 2026-11-06).
- Tilde below centred on its outline (22 units off regular's offset).
- Koronis U+0343 (128, 532), from (−96, 605) (2026-11-11). The designer drew it as a horn-sized outline right of the origin with the comma above's anchor, so k was 371. It is now placed as regular's and italic's U+0313 (their U+0343 is the same glyph): the anchor 135 above the outline's bottom and 21 left of its ink centroid along the slant, with K = 150. The outline is left as it is (to-do list). After a base letter HarfBuzz replaces U+0343 by its canonical equivalent U+0313, so `uni0343` is shaped only on its own.
- Macron below raised 52 units to (−233, −58), 23 units below its outline as in the other styles (it sat 25 units under n, against 86 to 96 in the other styles; ṉ confirms; 2026-11-06).
- Curated grave and double acute that lacked K (landing 142 and 190 units left on every conforming base) were removed; the designer's anchors conform. They had been fitted on a, whose above anchor carried the slant. Stage 1 now deletes the above anchors of a, s, h and J and stage 6 gives them candidates.

### Rejected: moving every mark anchor to the model (2026-11-08)

A stage that moved every mark anchor onto the model, X = C + Y tan θ + d − K, was tested and rejected (`run_mark_snap_sheet.py`, `tex/input/mark_snap.tex`). Most moves were under 20 units, and as many marks got further from the precomposed glyphs as got closer. The mark-axis rule does not repeat it: it moves only symmetric marks, and only their X.

### Vertical moves from the precomposed glyphs (2026-11-09)

For each above mark, Δy is the median vertical offset of the composed mark (base + CGJ + mark) from the designer's precomposed glyphs, over the lowercase letters with an x-height base. Every such base has its above anchor at 645, and Δy is the same on every base to within a few units, so it belongs to the mark's anchor. Where |Δy| ≥ 10 the mark anchor is curated Δy higher, so that the mark sits Δy lower. In the italic styles its X moves with the slant, by Δy tan θ, so that the mark keeps its k.

- Regular: macron +18, dot above −45, double acute +11.
- Italic: dot above −11, double acute +11.
- Semibold: tilde +14, macron −12, dot above −21.
- Semibold italic: macron −32, dot above +11, ring +23, double acute +11.

The dot above in every style and the semibold italic ring were later superseded by the mark-zone consistency moves (2026-11-12).

Semibold hook above U+0309 (2026-12-01): (−162, 778) → (−162, 765), 13 higher on the page, below this section's threshold (its precomposed letters had it 9 too low). It now sits at 492–661 on o as in the other styles, 4 above the precomposed letters as there. The 778 came from the `top_punkt` merge (682 + 96).

Double grave U+030F (2026-12-03): Δy −14 in all four styles (ȁ −7, ȅ ȍ ȕ −14, ȑ −15; ȉ −41, left out of the median), missed on 2026-11-09. The mark anchor moves from y 758 to 744 (italic X 14 → 11, semibold italic −140 → −143), so the mark sits 14 higher, as in the precomposed letters. Found because it was tight on ascender letters (regular: ink 10 above l b h k, against 44 for the circumflex). After the move the ink gap over o is 43 in regular and 37 in semibold, still among the tightest of the above marks (regular double acute 38, hook 53, circumflex 63, grave 70), so the mark is not floated above the others.

### Mark-axis rule for symmetric marks (2026-11-09; below marks and threshold 0, 2026-11-12)

Stage 4 (`font_patching_markaxis.py`) puts the anchor X of a symmetric mark on its own axis, k = K, with k measured on the mark's ink. The rule does not touch Y.

- **Above marks (2026-11-09).** The mirror-symmetric ones (circumflex, tilde, macron, breve, dot above, dieresis, ring, caron, vertical line and double vertical line above, candrabindu, inverted breve, x above, vertical tilde, double overline, perispomeni, bridge above, not tilde, homothetic, almost equal to, fermata, zigzag) and the combining Latin letters U+0363–U+036F. Asymmetric marks keep their designed k: grave, acute and their tone-mark forms, double acute and double grave (a symmetric pair placed off centre), hook above, the comma-shaped marks, the half rings and the right arrowhead.
- **Threshold.** Until 2026-11-12 the rule moved only anchors with |k − K| ≥ 10. With that threshold it moved 37 mark anchors. Among the common marks: italic tilde (k 11, moved 11 units), semibold dieresis (12), semibold italic tilde (139, 11) and dieresis (112, 38). Among the others: the vertical tilde (about 18, in regular, italic and semibold), the perispomeni (18, in regular and italic) and most of semibold italic's combining letters (k 130 to 140). The semibold italic dieresis, which landed 26 units left of its precomposed glyphs where every other mark landed 5 to 16 right, now lands 12 right, like the others. What was left was under 10 (the ring: +2, +3, 0, +7; test sheet `tex/mark_threshold_test_sheet.pdf`). Since 2026-11-12 there is no threshold: every anchor whose X rounds to a different value is moved. Curated anchors of symmetric marks were moved onto the axis with the change (X only; regular macron, italic dot above, semibold tilde, macron, dot above and inverted breve, semibold italic macron, dot above, ring and inverted breve; 1 to 9 units).
- **Below marks (2026-11-12).** The mirror-symmetric below marks (`SYMMETRIC_BELOW`: plus and minus sign, dot, diaeresis and ring below, vertical line, bridge, inverted double arch, caron, circumflex, breve and inverted breve, tilde and macron below, double low line, inverted bridge, square, seagull, equals sign, double vertical line, left right arrow and upwards arrow below), with K = −12 in semibold italic, whose below marks are drawn with it as its base anchors are. The tacks keep their decided placement, and grave and acute below, the half rings, comma below and left angle below are asymmetric. It moves 19 or 20 anchors per style, most by 1 to 4 units. The largest are the inverted breve below in semibold and semibold italic (13, 12), the tilde below (8 in regular and semibold, 13 in semibold italic, whose curated anchor had left out K), the breve below in the italic styles (7), and the square and left right arrow below (5 to 7). Test sheet `tex/mark_below_axis_test_sheet.pdf`. The curated below anchors were moved with it (plus sign, ring, tilde, macron below, upwards arrow; 1 to 13 units).
- **Why not the precomposed glyphs.** Matching each mark to the precomposed glyphs (Δx = 0 per mark) would be the wrong target. Part of what a composed mark differs from the precomposed glyphs by is the base anchor's offset, common to every mark on that base. Fitting it into each mark would carry it to every base without a precomposed form (most IPA letters).

#### How the axis is measured

The axis is the centre of the ink bounds, with the slant removed, except for some combining letters (2026-11-12):

- Combining letters that are not boxy: their bounds and area centroid are more than about 4 units apart in regular (r 11, c 9, h 8, e 6, t 4). For those (e c h r t) the axis is the area centroid, which weights the stems over a thin arm, terminal or open side. For r it lies between the bounds and the stem (−7, −18, −28 relative to the old anchor in regular), as Gentium Plus, Noto Serif and Junicode place their combining r (75%, 40% and 30% of the way to the stem).
- Combining i U+0365 is measured on its stem (midline at the stem's top, carried at the slant), which its left top serif pulls the bounds 2.6 units off.
- Combining a, d, m, o, u, v, x are boxy enough for the bounds (bounds and centroid within 3).

**Bounds or symmetry axis (decided 2026-11-12: bounds).** A more precise axis would be the line about which the outline best matches its mirror image, or, for the tilde, zigzag and vertical tilde, the centre about which it best matches its rotation by 180°, since their terminals could push the bounds off centre. Measured on all 204 symmetric marks and symmetric `.cap` forms in the four patched fonts (outline de-slanted, scanned every half unit of height, overlap with its image maximized; test sheet `tex/mark_symmetry_axis_test_sheet.pdf`):

- The largest difference from the bounds centre is 2.2 units (semibold italic `breve.cap`), then 2.0 (semibold italic `breveinvertedcmb.cap`) and 1.6 (italic `breve.cap`). 188 of 204 are under 1 unit.
- The tilde-like marks (tilde, tilde below, perispomeni, vertical tilde, zigzag, almost equal to) match their 180° rotation about a centre within 1.3 units of the bounds centre. Their terminals do not push the bounds off centre.
- Not tilde U+034A and homothetic U+034B match neither symmetry exactly (about 10% of the ink uncovered by the image), since they combine a tilde with straight strokes. Their rotation centre is still within 1 unit.
- The italic and semibold italic dots (U+0307, U+0308) are skewed ovals. Their mirror mismatch is 13%, their rotation mismatch small, and both axes are on the bounds centre.

The anchors are integers, so the bounds centre is kept.

### Mark-zone consistency across styles (2026-11-12)

The base anchors have the same Y in every style. So a mark sits at the same place among its style's marks (its mark zone) in every style only if its gap from its anchor, relative to the median gap of the style's marks, is the same. For most marks it is, within 8 units. Test sheet `tex/mark_zone_consistency_sheet.pdf` shows the rest, each mark in its zone in the four styles, with the precomposed letters on every Latin and IPA base. Where the designer's precomposed letters are themselves inconsistent between styles, the composed marks were made consistent instead, with more clearance, and no longer match the tighter precomposed letters:

- Dot below U+0323 and diaeresis below U+0324: both at +28 in every style, the depth of the macron below and the minus sign below. The precomposed dots below are loose in regular (all 55 letters, 103 to 109 below the baseline on o) and tight in the other styles; ṳ, the only precomposed diaeresis below, is unusually tight in every style. Regular's dots go up 12 and 10; italic's, semibold's and semibold italic's down 22 to 34. (Until 2026-12-27; next section.)
- Dot above U+0307: +30 in every style (it was +44 in regular, +13 to +20 in the others, following each style's precomposed letters): regular down 14, the others up 10 to 17. This replaces the vertical moves of 2026-11-09 for the dot above. (Until 2026-12-29: "One dot in each style".)
- Semibold diaeresis U+0308 up 9 (to +24, as in the other styles), and `dieresis.cap` with it.
- Semibold italic ring U+030A up 16 (to +3, as in the other styles); å is not evidence (a and A are discarded). This replaces its vertical move of 2026-11-09.
- Semibold breve below U+032E down 6 (to +1, as in the other styles).

The capital dot `dotaccent.cap` follows the lowercase dot's old pattern (regular +10, semibold −2, relative to the capital forms) and is not changed. (Until 2026-12-27, when it was raised with the precomposed capitals, foot at 712; "Decided: left as they are", the dot above.)

Semibold italic capital hook above `hookabovecomb.cap` (2026-12-17; since 2026-12-30 24 higher in every style, (−187, 792) here): down 32, anchor (−189, 784) → (−182, 816), X + 32 tan 11.5° to keep its axis; curated, over stage 4. The designer's precomposed Ả Ẻ Ỉ Ỏ Ủ Ỷ put the hook 32 higher in semibold italic than in the other three styles (gap from the top of the letter to the bottom of the hook, A E I O U Y: 40 52 51 40 52 52, against 8 17–20 19 32 19–20 19, which the other three styles share), and stage 4 followed them, so it was the tallest capital alternate of semibold italic (top 847 on O, against 815 elsewhere, where the double acute, at 835, is the tallest) and the only one out of line with the other styles (the other eleven are within about 4). On O it now has gap 8 and top 815, as in the other styles. The lowercase hook U+0309 was already consistent (gap 48–53 on o, top 661, in every style). It was left as it was on 2026-11-12, and again on 2026-12-01, when the comparison fonts were measured (gap to the precomposed hook, Ẻ: Libertinus 17–20, semibold italic 52; Brill 29–30, Noto 41, STIX 41, Junicode 49–53, Gentium 40–63, TeX Gyre Pagella 69–84. Ỏ: Libertinus 32, semibold italic 40; Brill 18–19, others 25–70): semibold italic's clearance is like the other fonts', the other three Libertinus styles are the tight ones, but no other family varies between its styles. The composed hook then no longer matched semibold italic's own precomposed capitals, which HarfBuzz substitutes for those six letters, until these were lowered too (2026-12-27; "Decided: left as they are", the hook above on capitals).

These moves made the styles agree; they did not make each style's zone denser. Measured on o (inner edge of every above and below mark, before and after): in regular the outlying dots came in, and the spread of the zones fell (sd 17.7 → 16.6 above, 16.8 → 15.4 below; range 465–547 → 465–533 above, −103 → −90 at the deepest below). In italic, semibold and semibold italic the dots, which sat near the middle of their zones, moved out to match regular's new positions, and the spread rose slightly (sd +0.5 to +1.3); the outer limits of the zones did not change.

### One dot in each style, precomposed and combining (2026-12-29)

Decided on `tex/dot_reconcile_test_sheet.pdf`.

- **Shape.** In the italic styles i j, U+0307, ġ (and italic ė) had a round dot; the other precomposed letters, the dots below, U+02D9 and `dotaccent.cap` a leaning oval of the same area, 1.23 : 1 in italic and 1.11 : 1 in semibold italic. The italic diaeresis was round on ä ë ï ö ü ÿ and oval on ẅ ẍ ẗ ḧ, the capitals and most Greek and Cyrillic letters. All are round now. The alternative was the oval everywhere, i and j too, as in the full stop and colon of both italics; round changes the rarer letters. In Gentium Plus, Noto Serif, STIX Two, Junicode and Brill the combining dot has the precomposed letters' shape.
- **Height.** Foot of the dot on i and the precomposed letters / U+0307: regular 547 / 533, italic 522 / 533, semibold 530 / 527, semibold italic 511 / 528. U+0307 had the same clearance in every style (mark-zone consistency, 2026-11-12); it is level with i's dot now. The comparison fonts have the combining dot at the precomposed letters' height (within 4 units), and all but Junicode's italics have both at i's.
- **Sideways.** Of 40 letters, the dot was 15 or more units from its anchor on 6 in regular, 22 in italic, 9 in semibold and 20 in semibold italic; most on Ḃ (italic 41 left, semibold italic 59 right), ḟ in the italics and ẛ. ḃ ḋ ḣ are not moved: the dot lookup takes its place from them.

### The height of the dot below and the macron below (2026-12-27)

Decided on `tex/dot_macron_below_test_sheet.pdf`: the top of the dot below at −70 and of the macron below at −87, on a baseline letter, in every style, precomposed and combining. The diaeresis below follows the dot.

- **What was there.** Within a style the designer's dots agree; between the styles they do not: precomposed −108 regular, −67 italic, −52 semibold, −60 semibold italic, against the combining dot at −84 to −90 since 2026-11-12. ṳ −59 to −67. The macron: −87 on all 17 letters in regular and italic, as the combining one; uneven in the semibold styles (−61 to −68; −41 on ḻ to −70 on ṯ).
- **Why the dot is nearer than the macron.** It is in every comparison font, by 10 to 46: dot −49 to −100 (Brill −70), macron −59 to −128 (Brill −95). On 2026-11-12 the dot was set level with the macron, at −87; that was the alternative on the sheet. −70 is also the designer's italic within 3, and mirrors the dot above on capitals (67 above the capline).
- **The dot lookup** keeps its sideways positions in regular and italic (`PATCH-PIPELINE.md`, 9b). In the semibold styles the push is measured at the new height (decided the same day): at the old positions the dot was 19 from the curl of semibold ȵ, and 24 to 26 from ƴ ȶ ɕ ȴ ɻ (MIN_GAP 31). Those move 4 to 20 away; p q þ and their kin, which need less push at −70, 12 to 20 toward the letter's middle.
- **The baseline band** of regular, italic and semibold goes from −12 to −20, as in semibold italic: `ANCHOR-HEURISTICS.md`, section 2. Two anchors were low for other reasons and are corrected with it: semibold ɓ (b's old Y, written in `derived_y`) and ɩ in regular and semibold (stage 8 counted the overshoot of its foot against ı's).

### Dot outlines (2026-11-21)

The designer's single dot is one outline per style in every precomposed letter, above and below (ȧ ḃ ṅ …, ạ ḅ ọ … ỵ), the spacing dot accent U+02D9 and (within 2 units) U+0307 and the tittle: regular 100, italic 98×96, semibold 124, semibold italic 120. The combining dot below U+0323, and ṃ, the one precomposed letter built on it, differ: regular 108, italic 110×108, semibold 109, semibold italic 122. The diaeresis is one outline per style too (U+0308, ¨, ä ë ï ö ü ÿ and ṳ, the only precomposed diaeresis below): regular 94 dots 169 apart, italic 92 / 160, semibold 108 / 181, semibold italic 108 / 180, its dots smaller than the single dot in every style; U+0324 instead is two U+0323 dots 198 apart in all four styles (drawn once, copied). Stage 2 (`font_patching_dotoutlines.py`) gives U+0323 and ṃ's dot U+02D9's outline and U+0324 U+0308's, keeping the old top edge (the clearance the curated anchors set) and the axis across the slant; regular U+0324 and italic U+0323 curated anchor X moved 1 unit to stay on it (whole-unit rounding of the new outlines). Composed dots below now match the precomposed letters HarfBuzz uses (test sheets `tex/dot_size_test_sheet.pdf`, scratch; `tex/dot_lookup_test_sheet.pdf`, section 4).

The dot of ỵ: the SFDs place it as a reference shifted right from ạ's by about the same amount in every style (+151 regular and semibold, identical; +161 italic; +147 semibold italic), the roman offset carried into the italics, where the tail slants back toward it. Gaps to the letter, ỵ against the other precomposed dots below (min / median / max): regular 95 (96 / 103 / 139), italic 14 (45 / 58 / 95), semibold 58 (41 / 51 / 84), semibold italic 43 (48 / 51 / 96). Stage 2 moves it right in italic +52 (gap 57) and semibold italic +12 (gap 53); the dot lookup takes y's X from ỵ, so composed y, ɏ, ƴ, ỿ follow (draft sheet `tex/ydot_redesign_sheet.pdf`, scratch fonts).

### Heavier rings in the semibold styles (2026-11-21)

The designer's semibold rings are no heavier than the light styles' (stroke at the sides / top and bottom, de-slanted: regular 40/32, semibold 36/32 and U+0325 32/27; italic 37/27, semibold italic 36/31 and U+0325 36/31; ink of U+030A 0.95 × regular's in semibold, 1.04 × italic's in semibold italic, U+0325 0.85 and 1.04). Other fonts' bold rings are 13–60 % heavier than their regular (Noto Serif, Pagella, Junicode, Gentium Plus). The degree sign ° is the same case (1.05–1.06), so it is no evidence for light rings.

The weight was chosen against the designer's own above marks with a stroke, by ink area heavy over light style (the length barely changes, so the ratio stands for the stroke; the dots and diaeresis are left out, since a dot's area grows in both directions):

| mark | semibold / regular | semibold italic / italic |
|---|---|---|
| grave, acute | 1.22, 1.30 | 1.09, 1.20 |
| circumflex, caron | 1.10, 1.16 | 1.15, 1.16 |
| tilde, macron, breve | 1.20, 1.21, 1.18 | 1.14, 1.18, 1.10 |
| double acute | 1.13 | 1.13 |
| median | about 1.19 | about 1.14 |

Drafts at 1.15, 1.20 and 1.25 × the light style's stroke (`ring_drafts.py`, `tex/ring_draft_sheet.pdf`) give the rings 1.10, 1.13, 1.16 × regular's ink in semibold and 1.13, 1.15, 1.19 × italic's in semibold italic (the ink rises less than the stroke because the designer's semibold rings are about 3 % smaller outside). Thin strokes of the letters agree with the upper end: o's are 1.20 × in both semibold styles, ᵒ and º about 1.20 × in semibold.

Decided: semibold 1.25 (stroke 50/40, ink 1.16–1.17), semibold italic 1.20 (stroke 44/32, ink 1.14–1.15), each near its style's median. Stage 2 (`font_patching_rings.py`) redraws every ring of the two styles (U+030A, U+0325, U+02DA, å Å ů Ů ǻ Ǻ ḁ Ḁ ẘ ẙ, `aring.sc`, `uring.sc`) as two Bézier ellipses at the designer's centre and outer size, so the mark anchors are unchanged; in Å Ǻ, where the ring is merged with the apex, only the counter is redrawn. Not redrawn then: the degree sign ° and the ring operator ∘ (U+2218), which are not marks. Since 2026-12-29 ° has the same factors (stroke 42/38 in semibold, 40/33 in semibold italic), and with it ℃ ℉ and ∘. Semibold italic's ∘ was another drawing, a leaning o with 1.8 × the ink of italic's; it is the ring of ° now, as in the other styles.

### Open decisions

The report no longer lists open decisions or what the patch changes; they are kept here.

- **Reading precomposed placement from the SFD references (2026-11-21).** Found while reading the upstream design guidelines (`../libertinus/documentation/Design-Guidelines.md`, "Working with references"): the designer builds accented letters from references, and the `.sfd` files in `fonts/` (release v7.051) record them. Of the roughly 578 precomposed Latin glyphs (U+00C0–U+1EFF, canonical decompositions) per style, 552 / 534 / 555 / 542 (regular, italic, semibold, semibold italic) contain references and 488 / 471 / 494 / 365 are references only. Every reference is a pure translation (`Refer: <gid> <unicode> N 1 0 0 1 dx dy`; none is scaled). For example, regular `aacute` is `a` at (0, 0) plus the acute at (396, −37), and regular `uni1E0D` (ḍ) is `d` at (0, 0) plus the dot below at (415, −732). For these glyphs the exact offset of the base and of each mark is in the source, where the scripts now estimate it from outlines: `fit_base` (stages 8, 9, 9b), the median precomposed positions of stage 4, and the Δy evidence above. Semibold italic shows what the estimates hide: of its 323 base references to A–Z / a–z at dy = 0, 96 are at dx = +12 (71 capitals, 25 lowercase) and 227 at 0, so "the base 12 right" is a minority, mostly capitals. Some precomposed glyphs refer to a variant or to another composite rather than the decomposition base (regular `Aacute` uses an unencoded accent glyph; semibold italic `Aacute` is a single reference to another glyph), so a reader must follow nested references. Glyphs with their own outlines (regular 42 capitals with a mark, e.g. Ę Į Ç Ą Ơ Ư and the stacked Vietnamese; semibold italic 127, most of its accented capitals) still need the outline fit. Where the italic capitals "about 5% wider" come from has not been checked against this.
  To decide: whether to read the references (a small SFD parser, no FontForge needed) as the precomposed evidence for stages 4 and 9, keeping `fit_base` for outline-only glyphs and derived letters; or only to use them to check `fit_base`'s shifts. Either way, the reference offsets are the designer's placement only, subject to the usual caution about single glyphs.

- **Stacked above marks (2026-11-18; settled 2026-12-24 by stages 9a and 9d, "Mark-to-mark").** Found by the PDF scans (`run_pdf_combo_sheet.py`): italic ö̀ (proofreading-613, p. 297) and ä̀ (proofreading-633, p. 263) put the grave on the diaeresis, unanchored, in both the original and the patched fonts. Two paths need anchors. (1) HarfBuzz composes a + U+0308 into ä wherever the font has it, so a second mark on a precomposed letter is mark-to-base: the letter needs an above anchor at stacking height. Regular ä ö ü and italic ā have one (designer's); italic and semibold ä ö ü do not, and stage 9 inherits an above anchor only for letters without an above mark. (2) Where no precomposed letter exists (ŋ̈̀, ə̈́) or the text has CGJ, the first mark stays a glyph and the second needs mark-to-mark (`mkmk`), which is nearly absent: regular has two first marks (grave, breve) for 11 second marks, italic two for four, semibold only U+02C9 (for 6 second marks), semibold italic none; the patch does not touch `mkmk`.
  To decide: the stacking clearance, and whether it is per mark. A single stack anchor per first mark (its ink top + S) with the second marks' own anchors carries each mark's own offset over the first mark, as it does over x-height letters (o, patched, ink to ink: regular double acute 38, hook 53, breve 54, circumflex and caron 63, ring 66, grave 70, acute 72, tilde 77, macron 79, diaeresis 87, dot 94; semibold 25–91), so S only shifts them all. A per-mark stacked gap is possible: in `mkmk` the attaching mark has its own anchors (the lookup's Mark1Array, separate from mark-to-base), and for precomposed letters a separate mark-to-base lookup covering only the letters with an above mark could give the attaching marks the same stacked anchors, so both paths would agree. The designer's precomposed stacks do not settle it: regular lowercase gaps (ink to ink) are 18–69 (ǡ 18, ǻ 19, ǚ 21, ẫ 29, ṏ 31, ȭ 39, ǖ ǟ ȫ 42–43, ẵ 43, ḗ 47, ḕ 52, ṓ 58, ṍ ṻ 69), about half the same mark's gap over o (median ratio about 0.5), italic 2–67 (ṑ 2, ṓ 12), semibold 16–45; the acute and grave on the diaeresis (ǘ ǜ ḯ and capitals) dip between the dots in all four styles, in the Greek manner (ΐ), where Gentium Plus, Noto Serif, Junicode and Pagella stack them clear (+7 to +52 on ǘ); the Vietnamese ấ ầ ẩ put the second mark beside the circumflex, by design.
- **Acute on a circumflex letter: stacked, not the Vietnamese form (2026-12-18).** Part of the mark-to-mark work (`TODO-ARCHIVE.md`, "Mark-to-mark positioning: two above marks"). Use case: volume 624 (`proofreading-624`, Hewramî folktales) writes Hewramî in the Kurdish Hawar alphabet, where ê î û are letters of the alphabet (vowel qualities), and adds the acute as a stress mark in the glossed texts (*beró* 'he/she takes' vs *béro* 'that he/she takes'). The acute stacks on ê î û 70 times (ế 38, î́ 23, û́ 9), next to plain é á ó in the same paradigms ("stressed -é, -î́, -û́, or -ó", p. 9). The PDF has the acute placed by TeX, not by the font, centred above the circumflex. Typed as Unicode, Libertinus would set the two cases differently: HarfBuzz composes e + U+0302 + U+0301 into ế (U+1EBF), which Libertinus draws in the Vietnamese form, the acute small and beside the circumflex's right arm (regular: circumflex x 106–358, top 662; acute x 334–445, top 715), while î́ û́ have no precomposed form and stack (regular: an above anchor on î û at stacking height, +152; italic and semibold: not anchored). CGJ (e + U+0302 + CGJ + U+0301) avoids ế, but stacks only in regular.
  Evidence (roman, acute bbox centre right of the axis it attaches to, font units per 1000): over a letter, é / ó: Gentium Plus +67 / +59, Noto Serif +58 / +58, Brill +46 / +30, STIX Two Text +36 / +32, Junicode Two Beta +29 / +7, TeX Gyre Pagella +48 / +29, Libertinus +40 / +10; over a first mark (ḗ ṓ ṍ ǻ ǘ, from the first mark's centre): Gentium +39…+49, Noto +28…+59, Brill +26…+31, STIX +7…+28, Junicode +9…+10, Pagella +16, Libertinus +14…+53 (scattered: evidence in aggregate only). So a stacked acute keeps the offset it has over a letter, measured from the first mark's axis. The Vietnamese ế is another relation: +158 in Libertinus, +144…+190 in Noto, Brill, STIX, Junicode; Gentium's default ế is stacked (+50, as its other stacks) and its Vietnamese form `uni1EBF.VN` is used only under language `vi` (`locl`); Pagella's is stacked (−4).
  (1) Decided 2026-12-24: they stay Vietnamese; CGJ overrides. It had been to decide whether the default precomposed circumflex stacks of a e o (ấ ầ ẩ ẫ, ế ề ể ễ, ố ồ ổ ỗ and capitals; the breve stacks of ă are Vietnamese only) become stacked, with the designer's Vietnamese glyphs kept as alternates under `locl` for Vietnamese (`VIT`), as in Gentium Plus. This changes the default for Vietnamese text whose language is not set (fontspec `Language=Vietnamese`; polyglossia sets it); without it, Hawar text typed in Unicode mixes the Vietnamese ế with stacked î́ û́. (2) For the stacked forms and `mkmk`: the first mark's stacking anchor on its own axis (the circumflex's apex), and the second mark's mark-to-mark anchor at the x of its mark-to-base anchor, so that an asymmetric mark (acute, grave, hook) lands over the first mark as over a letter, and composed and precomposed stacks agree.

### Decided: left as they are

**Declared or attested slant (decided 2026-12-25: declared).** The stems do not lean at the declared angle: italic (declared 12°) capitals 11.0°, small capitals 12.0°, lowercase about 12.8°; semibold italic (11.5°) capitals 10.0°, small capitals 12.0°, lowercase about 13°. Test: the slant implied by the designer's own accents, from the released fonts: for each precomposed letter with one symmetric accent, the accent's centre from the middle of the advance width, less the same distance in the roman, over the accent's height. Medians (82 capitals, 69 x-height letters per style; single letters scatter by several degrees): italic 10.9° and 11.2°, semibold italic 11.3° and 11.3°. So the accents do not follow the stems of the lowercase, which lean more, and in semibold italic not those of the capitals either. Only italic's capitals agree with their stems; there the declared angle puts a mark about 15 too far right at height 750, which the curated `.cap` anchors, fitted to the precomposed capitals, already take up. Decided: the anchor model keeps the declared slant.

- **Italic and semibold italic, above marks on lowercase letters against the precomposed accents (2026-11-11).** Over the 107 lowercase precomposed letters with one above accent, the composed mark lands a median 7 units (italic) and 8 (semibold italic) right of the precomposed accent, relative to the letter. With pure candidates as base anchors the medians are +16 and +2 (regular and semibold, bbox midpoint: +9 and +6, so the designer puts accents a little left of centre in roman too). This is not K, which is in both the base and the mark anchors and cancels when a mark attaches. It is not the slant (as a slant error the two italic styles would point opposite ways, by under 1°), and not the lane (the ink lane gives +19 and +1, with wider extremes). The offset varies by letter more than by mark (italic s +35, w +25, g +23, z +23, r −29; semibold italic y +30, c +25, z +25, a +21, g −20). Checked by eye in the grids: the precomposed accents are unusually far left on italic s and w (above all ẇ and ẘ), whose bowls support the composed marks further right, and the precomposed glyphs of semibold italic differ from italic's. The composed marks are as well centred as the precomposed accents, or better; no anchor is changed.
- **Smaller marks for superscripts (2026-12-25).** Regular has five (`gravecomb.sups`, `acutecomb.sups`, `uni0302.sups`, `tildecomb.sups`, `uni0304.sups`), with mark anchors, which no feature reaches and no glyph in the SFD refers to; the other styles have none. Of the comparison fonts (regular styles, ten common above marks on ʰ ᵃ ⁿ ᵐ), only Gentium Plus substitutes a superscript form, for the diaeresis alone (`uni0308.Sup`); capital forms are common (Gentium Plus, STIX Two, Junicode, Pagella, Brill; not Noto Serif). Named in the report, "Capital alternates". Superscript letters take the ordinary marks. In the 330 books and 10 articles of `COMBO-COUNTS.md` a superscript letter carries an above mark of its own once (ʰ̈).
- **Weight of the marks in the semibold styles (2026-12-28).** The designer bolded a below mark only where it is an ordinary accent too (dot, diaeresis, ring, breves, tilde, cedilla, ogonek), and U+032C U+032D were copies of regular's; stage 3's copies of double and below marks were never bolded. Rule now: the weight of the accent or of the twin on the other side (stage 3b, `tex/mark_weight_test_sheet.pdf`). Left at the light style's stroke: tacks, plus, minus, bridge, square, seagull, vertical line below, low lines, stroke overlays, U+0363–036F. They are thin signs that need open counters; the designer's bar of ɨ does not grow either (40, 39); Noto Serif Bold leaves the tacks, plus, minus and bridges alone, Brill adds 5–8%. The horns stay at regular weight in semibold. The hooks U+0321 U+0322 join the letter, so they follow the hook of ɖ (stroke 41, was 37); the long solidus U+0338 had the size of the short one and is the light style's. The dot below of the italics leans by 2 units and stays: it is the designer's dot of ạ ọ ṇ. (Round since 2026-12-29.)
- **Capital accents of the semibold styles (2026-12-28).** The designer did not bolden grave, acute, circumflex, caron, breves, double acute, double grave and hook on capitals (0.95–1.07 of the light style's ink), but did bolden tilde, macron, diaeresis and dot. Gentium Plus, Noto Serif, STIX Two, Brill and Junicode bolden both cases alike, so they get the ratio of the lowercase accents, and semibold italic's the design slant (stage 3c, `tex/capital_accents_test_sheet.pdf`).
- **Horn letters and apostrophe carons (2026-12-26).** Ơ ơ ư keep no above anchor (marks would run into the horn, and Vietnamese has every combination precomposed); Ư keeps the one it inherits from U. Superseded 2026-12-30 for the accents of Ớ … ữ ("Horned letters, and the hook above of the capitals"): The accents of Ớ … ữ and of ď Ľ ľ ť are the designer's own compositions and are not compared with the anchors (`data/precomposed_fine.py`; `TODO-ARCHIVE.md`).
- **Å (2026-12-27).** Its ring, merged with the apex in every style, is fine as drawn (`data/precomposed_fine.py`); the combining ring keeps its clearance.
- **Ů, Ÿ Ẅ (2026-12-27).** The ring of Ů is raised so that its foot is level with Û's circumflex, and Ÿ Ẅ get the capital diaeresis (`PATCH-PIPELINE.md`, stage 9-; `tex/capital_ring_test_sheet.pdf`). The combining ring still has no capital form.
- **Hook above on capitals (2026-12-27; since 2026-12-30 at 690, see "Horned letters, and the hook above of the capitals").** Semibold italic's Ả Ẻ Ỉ Ủ Ỷ Ở Ử are lowered 32, foot 698 → 666, as in the other styles, and Ỏ goes level with Ở (666) in every style: lowered 24, semibold italic 32 (`PATCH-PIPELINE.md`, stage 9-, `FOOT`; `tex/hook_above_test_sheet.pdf`). The designer had the hook of Ỏ 24 above that of Ở on the same O; every comparison font has a smaller gap on Ỏ than on Ẻ. The gap on O is now 8, as on Ở and Ả. Known against lowering: semibold italic's old gap (40–52) was nearer to the comparison fonts than the other styles' 8–20. Ẩ Ể Ổ Ẳ and the lowercase agree between the styles and are the designer's.
- **Dot above (2026-12-27).** The dot was tight on capitals, most of all in the semibold styles, whose larger dot stood lower (gap on E and O: regular 52 41, italic 43 44, semibold 33 31, semibold italic 39 40; comparison fonts, bold, E 42–80, O 35–71). Its foot is now at 712 on every capital in every style, precomposed and combining (gap 63–66 and 54); 702, regular's height, was the alternative. (Lowercase again on 2026-12-29: "One dot in each style".) The semibold lowercase dots stood 20 lower than i's, which no other style's do; they are level with it now (509 → 530). Semibold italic ȯ 520 → 511, as ȧ ė. ḟ (italic, semibold, semibold italic), ẛ (semibold styles) and ṫ (semibold) go where the combining dot stands on the same letter. MIN_GAP of the dot lookup is read from the released fonts, so that raising ḃ ḋ ḣ does not move the dots of other letters (semibold ḃ itself is now 27 from its ascender, before 31). `tex/dot_above_test_sheet.pdf`; `PATCH-PIPELINE.md`, stage 9-, `FOOT`.
- **Italic macron.** Its precomposed glyphs disagree (−1 on ā ē ḡ, −32 on ī ō ū ȳ), so it gets no vertical move. Across the styles the italic precomposed macrons are unusually loose (2026-11-12), but the combining macron sits where it should in its zone; nothing is changed. Replaced on 2026-12-30: the precomposed macrons moved to the combining one's height ("Macron heights, E above, ó").
- **Semibold double acute, diaeresis and circumflex** (the hook above was one of these until 2026-12-01, when it was raised 13; see "Vertical moves from the precomposed glyphs"), which sit 10 to 19 units lower than in regular: they are within 10 units of their precomposed glyphs vertically, which do not support a move (semibold's x-height is also 5 units higher than regular's). (The diaeresis was later raised 9 by the mark-zone consistency moves.)
- **Semibold italic comma above U+0313 (k = 125) and double grave U+030F (k = 168):** the precomposed glyphs do not support a move.
- **Semibold italic tilde:** the mark-axis rule moves it from 12 to 23 units right of its precomposed glyphs, the rule's one cost.
- **Regular left half ring above U+0351:** it shares the right half ring's anchor and lands 16 units right of centre (Gentium Plus puts it about 11 left).
- **The axis of a symmetric mark is the centre of its bounds** (2026-11-12; see "Bounds or symmetry axis" above).

### Moved out of the report's open decisions

- **Semibold j (2026-11-12).** Its dot is 14 units left of its stem (regular −3), but the dot rules of the stem-axis rule apply only in the italic styles; ĵ and ǰ put the accent on the stem (+2). This is a flaw in the drawing of j and a question for the base anchors, not the mark anchors. Fixed 2026-12-29: the dot is moved onto the stem (stage 2; `TODO-ARCHIVE.md`, "The dot of semibold j"), and the anchor stays on the stem.
