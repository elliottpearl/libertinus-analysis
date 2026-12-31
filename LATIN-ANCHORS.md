# Anchors of the Latin letters A–Z a–z

Why each above and below base anchor of A–Z a–z is where it is, grouped by letterform, so that a decision for one letter can be checked against the letters of the same form. The model is in `ANCHOR-HEURISTICS.md` and its history in `ANCHOR-MODEL-HISTORY.md`; this file is the record per letter.

Each group has a hand-written part (the decision, its date and test sheet, what was rejected, what is open) and a generated part. The generated parts are rewritten by `run_latin_anchors_report.py` (run it after `run_patch_font.py`) between the `GENERATED` markers: for each letter, side and style, the anchor in the patched font, who set it (`data/anchor_provenance/`) and the reason recorded for it (the curated anchor's comment in `data/fontanchors_human/`, the `KEEP` or `DELETE` reason in `data/anchor_deletions.py`, or the stage). Styles that share an owner and a reason are on one line. "Not reviewed" means the designer's anchor is in the patch and nothing records a decision about it.

"Metric candidate": stage 6's candidate, from the glyph's metrics only (bbox, advance width), never its contours; called "the candidate" in records before 2026-12-05. Offsets in the findings are de-slanted X relative to o's middle (O's for capitals) set against the letter's bowl side, as on `tex/round_rule_test_sheet.pdf`; negative is left.

## Round: o c e

- Approved 2026-12-17 and in the patch (stage 7c), as part of the **rounded letter rule** (proposed 2026-12-06, `tex/rounded_letter_rule_test_sheet.pdf`; one rule with a method for closed letters, the ink centroid, see "Bowl and stem", and one for open letters): for the open rounded letters (c e ɔ ə ǝ ɘ) the halfway rule, halfway between o's middle (o set against the bowl side) and the bbox middle, i.e. the round rule with m = (W_o − W)/4 read from two boxes (regular c 15, e 13, instead of 10 set by eye); no lean in italic. The ink centroid fails on open letters (the eye completes the bowl); the hull centroid fits about as well as the halfway rule but reads contours. The comparison fonts put ɔ ə ǝ ɘ near their bbox middle, often exactly (default anchors, weak evidence).
Overridden 2026-12-17 by the rounded letter rule above (halfway rule for c e and the turned letters, ink centroid for o, no lean); the round rule sheet is kept as a record and marked overridden. Was decided 2026-12-04 (`tex/round_rule_test_sheet.pdf`), never in the patch: the round rule. o: above and below at its bbox middle. c e: a copy of o set against the letter's bowl side, edge to edge; the marks at that o's middle, moved m = 10 toward the bowl, a compensation for the openness compared with o, set by eye. Italic: the same construction with every line at the style's slant (the italic o against the italic letter; m stays 10 sideways at every height), and above marks 13 further left, the lean (the italic bowl is drawn about 2.5° more upright than the slant). The lean counts as part of the italic round rule's m. "Round rule without m" is o's middle with no compensation at all (no 10, no lean).

Rejected: the designer's o anchors (left of the middle; regular also tilted with o's humanist axis, above left of below); for c e the bbox middle (the metric candidate: c 30, e 26 toward the closed side in regular). Findings 2026-12-05: the extreme points (the bowl's top and bottom arc extrema) land at about m = 10 in roman (regular c −6 / −13, e −11), not in italic (e +3 / −25).

The acute of ó is snapped to o's anchor in every style since 2026-12-30 (stage 9-, `tex/accent_snap_test_sheet.pdf`); ò stays as drawn.

<!-- BEGIN GENERATED: round -->

**o**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (253, 645)
  - italic (361, 645)
  - semibold (257, 645)
  - semibold italic (230, 645)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (253, -110)
  - italic (201, -110)
  - semibold (258, -110)
  - semibold italic (238, -110)

**c**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (233, 645)
  - italic (356, 645)
  - semibold (243, 645)
  - semibold italic (219, 645)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (233, -110): the designer's was deleted: no defect found; to review
  - italic (196, -110)
  - semibold (243, -110)
  - semibold italic (227, -110)

**e**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (235, 645)
  - italic (357, 645)
  - semibold (246, 645)
  - semibold italic (228, 645)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (235, -110)
  - italic (197, -110)
  - semibold (246, -110)
  - semibold italic (236, -110)

<!-- END GENERATED: round -->

## Bowl and stem: b d p q

- Approved 2026-12-17 and in the patch (stage 7c), as part of the **rounded letter rule** (proposed 2026-12-06, `tex/rounded_letter_rule_test_sheet.pdf`): for the closed rounded letters (o, b d p q, ɑ ꭤ ɒ; sides by the bowl) the ink centroid of the letter in o's band, taken across the slant. It is the best fit or tied for it on the six comparison fonts (roman b d p q median 4, italic 11; ɑ ɒ 3 and 6), it counts the stem with its real weight, and it needs no o, so it also holds where the bowl is not o's (Libertinus italic b d q; the halfway rule fails there). In roman b d p q it is the same point as the halfway rule. A bowl reconstructed by fitting an ellipse to the letter's outer arc was tested and rejected: it is narrower than o and centred away from the stem, and the fonts centre their marks on neither it nor halfway from it. No lean: the counters' chord-midpoint lines predict tens of units of parting between above and below marks, and the fonts part them by 0 (roman) to 25 (italic). It replaces the counter axis for b d and decides p q above.
- b d, above and below: the rounded letter rule (ink centroid), 2026-12-17; the curated counter-axis anchors were removed (regular d above: the designer's (218, 645) deleted, `ASCENDER`, which the curated anchor had masked). Above b d takes the same X as below (the comparison fonts follow no convention above b d). Italic ƀ ƃ ƌ ɖ ȡ, curated on their own counter axes before, now take the rule (their own ink centroid; ȡ d's, by the stems' shift); in the other styles ƀ ƃ ƌ ȡ ɖ ɓ ɗ đ inherit from b d through stage 8, and ḅ ḇ ḃ ḍ ḏ ḑ ḓ ḋ ď through stage 9. Before: on the counter axis (midway between the centres of the stem and the bowl's far stroke, median over y 120–320, carried at the style's slant), all four styles, decided 2026-12-01 (`tex/bd_anchor_test_sheet.pdf`): the candidate (bbox middle) takes in the stem. The extremum (the top of the bowl's arch; the bowl's lowest point) was compared and not chosen. Found 2026-12-06 (`tex/round_rule_test_sheet.pdf`, "b and d"): the round rule (o's middle, m = 0) is 8–25 toward the stem from the counter axis; every comparison roman puts the marks below b and d 4–31 toward the stem from o's middle (none on its own counter axis, which is 6–16 away from the stem), and Libertinus's precomposed letters are split (ḍ ḏ on d's counter axis, ḅ ḇ at or past the round rule). Found 2026-12-06, the model the comparison fonts follow (marks above p q and below b d; six romans, 24 cases): halfway between o's middle and the bbox middle (median 4 off, 19/24 within 10), about the ink centroid of the x-height body; the round rule is 13 off (toward the bbox), the bbox middle 7 (Pagella and Gentium use it), the counter axis 25 (always on the side away from the stem), the extreme points 44, the counter extremes 18–19. A bbox with the serifs excused is about the counter axis (26 off). The italics follow no model (best median 16).
- p q below: decided 2026-11-18 (`TODO-ARCHIVE.md`): p the metric candidate; q on the stem's axis at the descender. A baseline anchor beside the descender was rejected: the bridge, tilde and macron below overlap the descender unless the anchor is pushed to the bowl's outer edge.
- p q above: decided 2026-12-17 by the rounded letter rule (ink centroid), in the patch. Before: q's designer anchor was kept on the far-anchor sheet (2026-11-18); p's was kept in italic and semibold italic ("on the x-height reference, over the bowl"); regular p is the designer's, not reviewed; semibold p and q are the metric candidate. They were never compared on the counter axis, which b and d use, though p's and q's x-height body is b's and d's. Findings 2026-12-05, counter axis vs the patch now: regular p +7 vs +1, q −12 vs −8; semibold p +21 vs −8, q −18 vs +12. The round rule (m = 0) is 0 by definition; p's extreme point is +34 (its arch springs from the stem as n's does), the counter's top +6. What other fonts do (2026-12-06, relative to o's middle, per 1000 em; table on the round rule sheet): above, every comparison roman (Gentium Plus, Pagella, STIX Two, Noto Serif, Junicode, Brill) puts the marks 1–32 toward the stem (median about 15), between the round rule and the metric candidate; Libertinus's designer (= Langscitinus) has p 0, q 9 away. Below, no shared convention: at the baseline under the bowl (Gentium, Junicode, Libertinus italic), at the descender between o's middle and the stem (Pagella, STIX), under the stem (Noto; Libertinus regular q), or nearly the round rule (Brill −8, +12).

<!-- BEGIN GENERATED: bowl and stem -->

**b**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (246, 885)
  - italic (422, 890)
  - semibold (250, 885)
  - semibold italic (287, 890)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (246, -110)
  - italic (211, -110)
  - semibold (251, -110)
  - semibold italic (246, -110): the designer's was deleted: regular's anchor, copied

**d**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (258, 885): the designer's was deleted: ascender reference preferred
  - italic (440, 890): the designer's was deleted: ascender reference preferred
  - semibold (267, 885)
  - semibold italic (305, 890): the designer's was deleted: ascender reference preferred
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (258, -110)
  - italic (229, -110)
  - semibold (268, -110)
  - semibold italic (264, -110)

**p**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (253, 645)
  - italic (382, 645)
  - semibold (260, 645)
  - semibold italic (244, 645)
- below, regular, semibold italic: metric candidate (stage 6). The designer's was deleted: under neither the stem nor the letter's middle
  - regular (242, -319)
  - semibold italic (216, -319)
- below, italic: metric candidate (stage 6). The designer's was deleted: baseline reference on a descender letter
  - italic (177, -319)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (254, -319)

**q**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (252, 645)
  - italic (384, 645)
  - semibold (261, 645)
  - semibold italic (255, 645)
- below, regular: curated (stage 7). Below at the descender, on the stem's axis (385.5)
  - regular (386, -319)
- below, italic: curated (stage 7). Below at the descender reference, under the stem (2026-11-07), as regular's curated q (386, -319). Fonts with the anchor at descender depth centre it on the stem (Noto Serif, DejaVu Serif, Libertinus regular patch and semibold italic designer); those that centre under the bowl (Gentium, Charis, Andika, Pagella, Junicode, the designer's (169, -110)) put it at the baseline. The candidate (178, -319) at the lane midline is under neither. X: stem axis (368 at y 0) + Y tan 12.
  - italic (300, -319)
- below, semibold: curated (stage 7). Below at the descender, on the stem's axis, as in regular and italic (2026-11-18); was the candidate (273, -319), the bbox midpoint, 117 left of the stem
  - semibold (390, -319)
- below, semibold italic: curated (stage 7). Below at the descender, on the stem's axis (at the bottom of its straight part, carried down at the slant, less K), as in regular and italic (2026-11-18); the designer's (348, -319) is regular's, 11 right
  - semibold italic (337, -319)

<!-- END GENERATED: bowl and stem -->

## Two-storey: a g

- a above in the italic styles, where it has one storey: the rounded letter rule, as ɑ d q (`tex/italic_a_test_sheet.pdf`), approved 2026-12-29 and in the patch (stage 7c). Before: curated on the median of the designer's accents in italic, 27 further left.

- a above in the romans: the same rule, the ink centroid (`tex/a_u_above_test_sheet.pdf`), approved 2026-12-30 and in the patch. It is 12 left of the letter's middle, the comparison fonts' accents 13 and 14 (medians); of twelve rules tried it predicts theirs best (mean 6 off). Before: regular the designer's, 36 left; semibold curated on the median of the designer's accents, 28 left.

The rest is not yet written.

<!-- BEGIN GENERATED: two-storey -->

**a**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (233, 645)
  - italic (383, 645)
  - semibold (242, 645)
  - semibold italic (262, 645): the designer's was deleted: set with the slant, without K
- below, regular, semibold: curated (stage 7)
  - regular (226, -110): below: 20 left of the letter's middle, as the comparison fonts' roman a (medians 19 left); the tail widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
  - semibold (235, -110): below: 20 left of the letter's middle, as the comparison fonts' roman a (medians 19 left); the tail widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
- below, italic: metric candidate (stage 6). The designer's was deleted: under the bowl, not between the bowl and the stem
  - italic (220, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (260, -110)

**g**

- above, regular, semibold: curated (stage 7)
  - regular (242, 645): above: 14 left of the letter's middle, over the bowl, as the comparison fonts' roman g; the ear widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
  - semibold (249, 645): above: 14 left of the letter's middle, over the bowl, as the comparison fonts' roman g; the ear widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
- above, italic: designer. Not reviewed
  - italic (360, 645)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: right of the upper bowl
  - semibold italic (220, 645)
- below, regular: designer. Not reviewed
  - regular (229, -319)
- below, italic, semibold, semibold italic: designer. The designer's, kept: a little right of the lower loop's centre, as in every style
  - italic (197, -319)
  - semibold (229, -319)
  - semibold italic (199, -319)

<!-- END GENERATED: two-storey -->

## Arches: h n m r u

m: the stem-axis rule (stage 7b) on its middle stem; in the italics m above is left out of the rule (`CURL_ABOVE`), to be curated. h above: the metric candidate at the ascender reference, confirmed 2026-12-19 against the comparison fonts; the designer's ȟ ḧ, and regular ĥ, were lower; the patch redraws them, and ĥ in the other styles, to it (stage 9-, 2026-12-26; `tex/precomposed_redraw_sheet.pdf`). Above marks take their capital forms after it, as after every letter with an ascender (2026-12-19, `CAPITAL-ALTERNATES.md`). The rest not yet written.

v and y above, roman styles: halfway between the two arms, the rule of n and u (`tex/accent_final_test_sheet.pdf`), approved 2026-12-30 and in the patch (stage 7c). y's upper part is v's. The rule is 6 off the comparison fonts' accents on y and 7 on v, the letter's middle 15 and 14. Regular y 262 → 267, semibold y 264 → 277, semibold v 262 → 275; regular v was there. w and the italics stay.

n above: halfway between the two stems, as u (`tex/n_above_test_sheet.pdf`), approved 2026-12-30 and in the patch (stage 7c). On the comparison fonts it is 3 off in the romans, as the letter's middle, and 6 in the italics, where the middle is 13. It gives ŋ's curated anchor, the midline of its counter, exactly in regular and semibold italic (277, 272). Before: regular the designer's, 13 further left; italic the designer's and semibold italic the metric candidate, 9 and 12 further right.

u above: halfway between the two stems (`tex/a_u_above_test_sheet.pdf`), approved 2026-12-30 and in the patch (stage 7c). Of twelve rules tried it predicts the comparison fonts' accents best (mean 5 off in the romans, 7 in the italics; the letter's middle 7 and 18). Before: the designer's, 6 to 13 further left.

<!-- BEGIN GENERATED: arches -->

**h**

- above, regular, italic, semibold italic: metric candidate (stage 6). The designer's was deleted: ascender reference preferred
  - regular (270, 885)
  - italic (449, 890)
  - semibold italic (331, 890)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (275, 885)
- below, regular, semibold: designer. Not reviewed
  - regular (272, -110)
  - semibold (277, -110)
- below, italic: designer, Y snapped to the reference (stage 5). The designer's, kept: left of the middle of the feet, along the slant, as in the comparison fonts
  - italic (229, -110)
- below, semibold italic: designer. The designer's, kept: left of the middle of the feet, along the slant, as in the comparison fonts
  - semibold italic (272, -110)

**n**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (277, 645)
  - italic (385, 645)
  - semibold (289, 645): the designer's was deleted: off the marks of its own precomposed letters
  - semibold italic (272, 645): the designer's was deleted: off the marks of its own precomposed letters
- below, regular, semibold: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (276, -110)
  - semibold (290, -110)
- below, italic: designer, Y snapped to the reference (stage 5). The designer's, kept: left of the middle of the feet, along the slant, as in the comparison fonts
  - italic (235, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - semibold italic (293, -110)

**m**

- above, regular, semibold: stem-axis rule (stage 7b). X on the stem's axis
  - regular (404, 645)
  - semibold (407, 645)
- above, italic, semibold italic: designer. Not reviewed
  - italic (522, 645)
  - semibold italic (392, 645)
- below, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (404, -110): the designer's was deleted: set by the stem-axis rule
  - italic (373, -110)
  - semibold (407, -110)
  - semibold italic (406, -110)

**r**

- above, regular, italic, semibold italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - regular (191, 645)
  - italic (312, 645)
  - semibold italic (191, 645)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (212, 645)
- below, regular: curated (stage 7). No comment
  - regular (140, -110)
- below, italic: designer. Not reviewed
  - italic (113, -110)
- below, semibold: curated (stage 7). Below under the stem, as r in the other styles; the designer's (212, -110) was 60 right of it (2026-11-07)
  - semibold (152, -110)
- below, semibold italic: designer. The designer's, kept: under the stem
  - semibold italic (135, -110)

**u**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (265, 645)
  - italic (398, 645)
  - semibold (274, 645)
  - semibold italic (261, 645)
- below, regular, italic, semibold: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (271, -110)
  - italic (237, -110)
  - semibold (276, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - semibold italic (270, -110)

<!-- END GENERATED: arches -->

## Stems: i j l f t

The designer's ì í î … have their accents snapped to ı's anchor in every style (ì in the roman styles only as far as î), and ĺ to l's (2026-12-27, ĺ outside semibold italic 2026-12-30, stage 9-; `tex/accent_shift_test_sheet.pdf`).

- i j l: the stem-axis rule (stage 7b, `CENTRAL_STEM` in `font_patching_stemaxis.py`; j above only): X on the stem's axis, over designer and curated anchors. In the italics dotted i and j take the centre of the dot (`DOT_CENTRED`), and the below anchors of i ı l go under the middle of the curled foot (`CURL_FOOT`, 2026-12-27), as do those of ł ɫ ɬ ƚ ɨ; the accents of ị ḭ ḷ ḹ ḻ ḽ are snapped to it (stage 9-).
- f above: the counter apex, the highest point of the underside of the upper arch, right of the stem (2026-12-03, `tex/f_anchor_test_sheet.pdf`).
- f below: in roman, the stem's midline; in the italics, where f descends into a hook, the counter apex, the lowest point of the hook's upper edge, carried at the slant (2026-12-03). Why: the counter apex is the bottom of the cup the hook forms, 3–25 units from the hook's lowest ink point, so a mark there is centred under the lowest part of the letter, as a mark below o is centred under the bottom of the bowl; the stem's axis is about 80 to the right and the hook's tip about 90 to the left, so a mark centred on either would hang off one side of the hook. Every below mark goes there, the dot included (reconfirmed 2026-12-22, `tex/f_dot_below_test_sheet.pdf`).
- ſ below in the italics: f's anchor (curated at its own counter apex, 13 and 18, 2026-12-22); ẜ ẝ inherit from ſ (stage 8). Its descender is f's; it had the metric candidate, 69 and 105 right of f.
- j below (and ȷ ɟ ʄ ʝ ƒ): the counter apex, as italic f, in all four styles (2026-12-22, `tex/f_dot_below_test_sheet.pdf`); ɉ inherits from j, ǰ from ȷ. The designer's j was at the counter apex in italic, about halfway to the stem's axis in regular and semibold italic (semibold's a copy of regular's); halfway was compared and not chosen. Y −319, except ƒ outside regular (−255, −257) and ʝ (−252 to −262), whose hooks end higher.
- t: not yet written.

<!-- BEGIN GENERATED: stems -->

**i**

- above, regular, semibold: metric candidate (stage 6). The designer's was deleted: below the dot's clearance
  - regular (142, 834)
  - semibold (156, 837)
- above, italic, semibold italic: stem-axis rule (stage 7b). X on the stem's axis
  - italic (300, 810)
  - semibold italic (169, 823): the designer's was deleted: below the dot's clearance
- below, regular, semibold: metric candidate (stage 6). The designer's was deleted: set by the stem-axis rule
  - regular (142, -110)
  - semibold (156, -110)
- below, italic, semibold italic: stem-axis rule (stage 7b). X on the stem's axis
  - italic (143, -110): the designer's was deleted: off the stem's axis
  - semibold italic (177, -110): the designer's was deleted: off the stem's axis

**j**

- above, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (152, 834)
  - italic (305, 810)
  - semibold (162, 837)
  - semibold italic (186, 823)
- below, all styles: curated (stage 7)
  - regular (58, -319): below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (109, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
  - italic (-11, -319): below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (0, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
  - semibold (58, -319): below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (109, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
  - semibold italic (24, -319): below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; was (67, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)

**l**

- above, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (134, 885)
  - italic (313, 890)
  - semibold (150, 885)
  - semibold italic (184, 890)
- below, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (134, -110)
  - italic (132, -110): the designer's was deleted: set by the stem-axis rule
  - semibold (150, -110)
  - semibold italic (162, -110): the designer's was deleted: regular's anchor, copied

**f**

- above, all styles: curated (stage 7)
  - regular (255, 885): above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant; equals ḟ's dot (254); was (273, 885), the apex of the arch (tex/f_anchor_test_sheet.pdf, 2026-12-03)
  - italic (451, 890): above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant; was (346, 890), the candidate; ḟ's dot implies 407 (tex/f_anchor_test_sheet.pdf, 2026-12-03)
  - semibold (268, 885): above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant; equals ḟ's dot (266); was (226, 885), the candidate (tex/f_anchor_test_sheet.pdf, 2026-12-03)
  - semibold italic (300, 890): above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant, less K; was (216, 890), the candidate; ḟ's dot implies 275 (tex/f_anchor_test_sheet.pdf, 2026-12-03)
- below, all styles: curated (stage 7)
  - regular (136, -110): below: on the stem's midline, as in the comparison fonts' roman f (tex/f_anchor_test_sheet.pdf, 2026-12-03)
  - italic (8, -319): below: the counter apex, the lowest point of the lower hook's upper edge, left of the stem, carried to the anchor's height at the style's slant; was (30, -319), the counter apex upright (tex/f_anchor_test_sheet.pdf, 2026-12-03)
  - semibold (154, -110): below: on the stem's midline, as in the comparison fonts' roman f; was (226, -110), the candidate, 70 right of the stem (tex/f_anchor_test_sheet.pdf, 2026-12-03)
  - semibold italic (14, -319): below: the counter apex, the lowest point of the lower hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below); was (62, -319) (tex/f_anchor_test_sheet.pdf, 2026-12-03)

**t**

- above, regular: curated (stage 7)
  - regular (139, 769): apex center; ascender clearance
- above, italic, semibold, semibold italic: metric candidate (stage 6). No designer anchor
  - italic (318, 775)
  - semibold (168, 782)
  - semibold italic (189, 765)
- below, regular, semibold: curated (stage 7)
  - regular (175, -110): below: 12 right of the letter's middle, nearer the foot, as the comparison fonts (medians 17 and 11 right) (tex/accent_rest_test_sheet.pdf, 2026-12-30)
  - semibold (180, -110): below: 12 right of the letter's middle, nearer the foot, as the comparison fonts (medians 17 and 11 right) (tex/accent_rest_test_sheet.pdf, 2026-12-30)
- below, italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (133, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - semibold italic (173, -110)

<!-- END GENERATED: stems -->

## Diagonals: k v w x y z

k above: the metric candidate at the ascender reference, confirmed 2026-12-19 against the comparison fonts. The designer's ḱ ǩ were lower; the patch redraws them to it (stage 9-, 2026-12-26; `tex/precomposed_redraw_sheet.pdf`). An alternate ǩ with the caron beside the ascender is reached by `cv01` (stage 9h, 2026-12-30; `tex/nested_k_caron_test_sheet.pdf`). Above marks take their capital forms after it, as after every letter with an ascender (2026-12-19, `CAPITAL-ALTERNATES.md`). The rest not yet written.

<!-- BEGIN GENERATED: diagonals -->

**k**

- above, regular, italic, semibold italic: metric candidate (stage 6). The designer's was deleted: ascender reference preferred
  - regular (261, 885)
  - italic (432, 890)
  - semibold italic (316, 890)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (262, 885)
- below, regular, semibold italic: metric candidate (stage 6). The designer's was deleted: on no reference line
  - regular (261, -110)
  - semibold italic (275, -110)
- below, italic: designer, Y snapped to the reference (stage 5). The designer's, kept: left of the middle of the feet, along the slant, as in the comparison fonts
  - italic (223, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (262, -110)

**v**

- above, regular, semibold: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (256, 645)
  - semibold (275, 645)
- above, italic: metric candidate (stage 6). No designer anchor
  - italic (373, 645)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (220, 645)
- below, regular, semibold italic: designer. Not reviewed
  - regular (241, -110)
  - semibold italic (241, -110)
- below, italic, semibold: metric candidate (stage 6). No designer anchor
  - italic (213, -110)
  - semibold (262, -110)

**w**

- above, regular: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - regular (373, 645)
- above, italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - italic (481, 645)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (384, 645)
- above, semibold italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - semibold italic (345, 645)
- below, regular: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - regular (373, -110)
- below, italic, semibold italic: designer. The designer's, kept: near the midpoint of the baseline vertices
  - italic (355, -110)
  - semibold italic (352, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (384, -110)

**x**

- above, regular, italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - regular (256, 645)
  - italic (366, 645)
- above, semibold, semibold italic: metric candidate (stage 6). No designer anchor
  - semibold (260, 645)
  - semibold italic (240, 645)
- below, regular, italic: designer. Not reviewed
  - regular (224, -110)
  - italic (224, -110)
- below, semibold, semibold italic: metric candidate (stage 6). No designer anchor
  - semibold (260, -110)
  - semibold italic (248, -110)

**y**

- above, regular, semibold: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (267, 645)
  - semibold (277, 645)
- above, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (389, 645)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (236, 645)
- below, regular, semibold italic: designer. The designer's, kept: under the vertex
  - regular (242, -319)
  - semibold italic (242, -319)
- below, italic: curated (stage 7). Below under the baseline vertex, along the slant, as regular; the designer's (368, -107) is regular's tucked position, which only suits the dot of ỵ
  - italic (240, -319)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (264, -319)

**z**

- above, regular: designer, Y snapped to the reference (stage 5). Not reviewed
  - regular (220, 645)
- above, italic, semibold italic: curated (stage 7)
  - italic (346, 645): above: on the middle of the top stroke, as the comparison fonts nearly do; the candidate is the middle of the whole letter (tex/accent_rest_test_sheet.pdf, 2026-12-30)
  - semibold italic (201, 645): above: on the middle of the top stroke, as the comparison fonts nearly do; the candidate is the middle of the whole letter (tex/accent_rest_test_sheet.pdf, 2026-12-30)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (222, 645)
- below, regular: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (220, -110)
- below, italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (187, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (222, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (218, -110)

<!-- END GENERATED: diagonals -->

## s

Not yet written.

<!-- BEGIN GENERATED: s -->

**s**

- above, regular, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (199, 645)
  - italic (314, 645)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (201, 645)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: set with the slant, without K
  - semibold italic (190, 645)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the rounded letter rule
  - regular (201, -110)
  - italic (163, -110)
  - semibold (202, -110)
  - semibold italic (206, -110)

<!-- END GENERATED: s -->

## Round capitals: O C G Q

- Q above: O's anchor (Q's bowl is O's). From 2026-11-18 (far-anchor sheet) to 2026-12-17 that was the metric candidate; now it is O's by the peak rule, next item.
- O C G Q, above and below: the **peak rule**, approved 2026-12-17 and in the patch (stage 7c; `tex/round_capitals_test_sheet.pdf`). Italic O's curated (493, 850) was removed (the rule gives 494); Ø Ɵ Ƈ Ȼ Ɠ Ǥ and the precomposed letters inherit through stages 8 and 9. O's middle is O's bbox middle across the slant (de-slanted about half the cap height, not the advance lane); in C and G, the middle of a copy of O set against the letter's left edge. The peak is the x of the outline's highest (above) or lowest (below) point, across the slant; it is within 2–8 units of the on-curve extreme point. Halfway to O's counter peaks was tested and rejected: the counter slants more than the outline (O's counter top −20 regular, −23 italic), and it fits the designer's own placements worse (above 17 off in total vs 12; below Ọ +9, +11 vs −1, +2); only italic O is closer. The rounded letter rule does not carry over (C's halfway point is 10–28 left of where every comparison roman puts C's marks). Recommended, revised 2026-12-17: the **peak rule**, halfway between O's middle and the letter's peak (its highest point for above, its lowest for below, across the slant); Q takes O's. It reproduces the designer's own placements: regular O −3 vs Ô… −4, C +5 vs +4, G +14 vs +12, italic O −7 vs −15; it carries the humanist stress (O's top is left of its middle, C's and G's tops rise toward the terminal). Only regular O C G and italic O are the designer's own placements: in the SFDs semibold reuses regular's accent offsets (9 of 12) with its own accents, and italic reuses them for Ĉ Č Ĝ, so the precomposed medians of semibold O C and semibold italic G are copies (they differ from the peak rule by 12, 12, 23). The designer's anchors on O C G Q are not a consistent set: regular's composed anchors disagree with regular's precomposed letters (O by 12, C by 16), italic O and Q differ by 17 above, italic C and G below sit at +27, +44; semibold has almost none, semibold italic copies regular's coordinates. Alternative, the first proposal: Above: O, C and G take the median of the symmetric accents of their precomposed letters (O: Ô Õ Ö Ō Ŏ Ǒ Ȯ Ȏ; C: Ĉ Ċ Č; G: Ĝ Ğ Ġ Ǧ Ḡ); Q takes O's. Below: O takes Ọ's dot; C and Q take O's; G takes its above X, carried at the slant (as 5 of 6 comparison romans); Ģ's comma is not evidence. Semibold italic's Ọ (+31) and Ĉ Ċ Č (spread 57) disagree with the other styles, so there the style takes the median of the other three (cross-style consistency). Findings: the designer follows O's humanist stress in O only (Ô… −4 to −15 from O's middle, near the counter's top extreme −13 to −21 in three styles; Ộ parts its circumflex and dot by 6 to 35; lowercase ộ does not part, nor do the comparison romans); C's accents sit at O's middle, G's 12–24 right of it, as in every comparison roman (8–36); no box or outline model gives G's offset.
- O C G above, earlier findings 2026-12-05, composed with the `.cap` marks, vs the precomposed capitals:
  - C: the precomposed Ĉ Č put the accent at O's middle (regular +2 to +6, italic 0 to +3, semibold −5 to −8, semibold italic +14 to +27): unlike lowercase ĉ (−26), the designer's capital C has no shift toward the bowl. Composed now: regular −12, italic −6 to +3, semibold −30 (the metric candidate), semibold italic −38 (the designer's): 25 to 50 left of the precomposed letters in the semibold styles.
  - O: composed now regular −16 (the designer's) vs precomposed −4; italic −13 to −4 (curated) vs −23 to −7; semibold −2 vs −18 to −12; semibold italic −3 vs −13 to −1.
  - G: the precomposed letters put the accent right of O's middle (regular 0 to +13, up to +45 in semibold italic); composed semibold italic −8.

<!-- BEGIN GENERATED: round capitals -->

**O**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (347, 850)
  - italic (503, 850)
  - semibold (364, 850)
  - semibold italic (388, 850): the designer's was deleted: regular's anchor, copied
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (351, -110)
  - italic (308, -110)
  - semibold (365, -110)
  - semibold italic (363, -110)

**C**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (354, 850)
  - italic (510, 850)
  - semibold (367, 850)
  - semibold italic (370, 850)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (354, -110)
  - italic (312, -110)
  - semibold (367, -110)
  - semibold italic (345, -110)

**G**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (364, 850)
  - italic (517, 850)
  - semibold (370, 850)
  - semibold italic (373, 850)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (352, -110)
  - italic (317, -110)
  - semibold (372, -110)
  - semibold italic (349, -110)

**Q**

- above, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (347, 850)
  - italic (503, 850)
  - semibold (364, 850)
  - semibold italic (388, 850): the designer's was deleted: regular's anchor, copied
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (351, -294)
  - italic (269, -294)
  - semibold (365, -319)
  - semibold italic (321, -319)

<!-- END GENERATED: round capitals -->

## Bowl capitals: B D P R

P (2026-12-29, `tex/cap_anchors_test_sheet.pdf`): below at the middle of the foot; above at the centroid of the upper ink, as semibold B (`ANCHOR-MODEL-HISTORY.md`, "V W P F below, A P above").

No bowl-capital rule (an upper-ink-centroid rule for B D P R was declined on 2026-11-06); curated one by one (`TODO.md`). Semibold D below: 27 left of the middle, as regular's (curated, 2026-12-26; `ANCHOR-MODEL-HISTORY.md`, "U, Y and semibold D below"). R kept on the far-anchor sheet (2026-11-18). R below (2026-12-27, `tex/feet_below_test_sheet.pdf`): regular curated 25 left of the middle of the feet; the italics keep their anchors, along the slant and not straight below the feet; Ṟ in regular and the italics and Ṛ Ṝ in regular and semibold italic have their accent snapped to them (stage 9-).

<!-- BEGIN GENERATED: bowl capitals -->

**B**

- above, regular: designer. Not reviewed
  - regular (267, 850)
- above, italic: designer. The designer's, kept: the audit's flag rests only on Ḃ, whose dot is placed by hand
  - italic (447, 850)
- above, semibold: curated (stage 7). No designer anchors. Above at the centroid of the ink above y 330 (2026-11-06), where regular's designer B, P, R sit (within 4); the bbox midpoint (300) ignores the narrower upper bowl. Only semibold needs curation (all styles checked by eye, 2026-12-01): the candidate is bad because it takes in the lower bowl, and the designer's anchors are good in regular (267), italic (447) and semibold italic (267); semibold has none
  - semibold (283, 850)
- above, semibold italic: designer. The designer's, kept: over the upper bowl
  - semibold italic (267, 850)
- below, regular, semibold italic: designer. Not reviewed
  - regular (268, -110)
  - semibold italic (268, -110)
- below, italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (238, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (300, -110)

**D**

- above, regular, semibold italic: designer. Not reviewed
  - regular (306, 850)
  - semibold italic (306, 850)
- above, italic: curated (stage 7). Above (2026-11-07). The designer's (396, 850) is 70-80 left of the marks of Ď (467) and Ḋ (478) at y 850; the candidate (514, 850) rejected, 40 right of them. The upper-ink centroid (y > 330) is 490, and regular's designer D sits 22 left of its centroid, giving 468. X: mean of Ď, Ḋ, 468.
  - italic (471, 850)
- above, semibold: curated (stage 7). No designer anchors. Below 27 left of the bbox midpoint (352), as regular's designer anchor, since the stem side is the heavier; the comparison fonts put it 10 to 46 left (tex/accent_shift_test_sheet.pdf, 2026-12-26)
  - semibold (325, 850): above: 27 left of the letter's middle, as below; the comparison fonts have 2 to 32 left (tex/accent_rest_test_sheet.pdf, 2026-12-30)
- below, regular, semibold italic: designer. Not reviewed
  - regular (309, -110)
  - semibold italic (279, -110)
- below, italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (279, -110)
- below, semibold: curated (stage 7). No designer anchors. Below 27 left of the bbox midpoint (352), as regular's designer anchor, since the stem side is the heavier; the comparison fonts put it 10 to 46 left (tex/accent_shift_test_sheet.pdf, 2026-12-26)
  - semibold (325, -110)

**P**

- above, regular: designer. Not reviewed
  - regular (277, 850)
- above, italic: metric candidate (stage 6). The designer's was deleted: left of the middle of the upper ink
  - italic (430, 850)
- above, semibold: curated (stage 7)
  - semibold (291, 850): above: the centroid of the ink above y 330, as B; no designer anchor, and the candidate (278) takes in the open side; regular's designer anchor is on it, and the candidate within 5 in the italics
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: right of the middle of the upper ink
  - semibold italic (284, 850)
- below, all styles: curated (stage 7). Below at the middle of the foot, as F
  - regular (154, -110)
  - italic (121, -110)
  - semibold (165, -110)
  - semibold italic (143, -110)

**R**

- above, regular, italic: designer. Not reviewed
  - regular (269, 850)
  - italic (419, 850)
- above, semibold: curated (stage 7)
  - semibold (288, 850): above: 32 left of the letter's middle, as regular's; the comparison fonts have 24 to 74 left (tex/accent_rest_test_sheet.pdf, 2026-12-30)
- above, semibold italic: designer. The designer's, kept: reviewed by eye; marks look right
  - semibold italic (269, 850)
- below, regular: curated (stage 7)
  - regular (276, -110): 25 left of the middle of the feet, as the comparison fonts' roman R (20 to 48 left, but Noto Serif 2) and our semibold's (28 left); the candidate is at the middle (tex/feet_below_test_sheet.pdf, 2026-12-27)
- below, italic: designer, Y snapped to the reference (stage 5). The designer's, kept: left of the middle of the feet, along the slant, as in the comparison fonts
  - italic (248, -110)
- below, semibold: designer, Y snapped to the reference (stage 5). The designer's, kept: reviewed by eye; Ṛ's dot agrees
  - semibold (292, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (282, -110)

<!-- END GENERATED: bowl capitals -->

## Stem capitals: E F H I J L T

F below at the middle of the foot, as P (2026-12-29, `tex/cap_anchors_test_sheet.pdf`); above at the middle of the letter, with Ḟ's dot snapped to it (2026-12-29, `tex/cap_above_test_sheet.pdf`; `ANCHOR-MODEL-HISTORY.md`, "W F above").

The designer's Ì Í Î … Ị Ḭ have their accents snapped to I's anchors in every style (2026-12-27, stage 9-; `tex/accent_shift_test_sheet.pdf`).

I T: the stem-axis rule (stage 7b). L below: under the middle of the whole bottom stroke, foot serif to tip, which is the middle of the letter: the metric candidate in every style but regular, whose designer anchor is within 2 of it (decided 2026-12-26; evidence in `TODO-ARCHIVE.md`, "L's below anchor in the italic styles"). The rest not yet written.

E above: the metric candidate in every style but regular, whose designer anchor puts the mark 10 right of the middle; the accents of its precomposed letters are snapped to the anchor (2026-12-30, `tex/accent_snap_test_sheet.pdf`).

<!-- BEGIN GENERATED: stem capitals -->

**E**

- above, regular: designer. Not reviewed
  - regular (281, 850)
- above, italic, semibold italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (444, 850)
  - semibold italic (292, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (283, 850)
- below, regular, semibold italic: designer. Not reviewed
  - regular (287, -110)
  - semibold italic (279, -110)
- below, italic: curated (stage 7). Below (2026-11-07). The designer's (269, -110) pulled left toward the evidence, at y -110: Ḙ 230, Ẹ 222, Ḛ 198 (mark centres, which the mark anchors reproduce), candidate 240 (mean 222). X: midway between the designer and that mean.
  - italic (246, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (283, -110)

**F**

- above, regular, semibold italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (244, 850)
  - semibold italic (269, 850)
- above, italic: designer. Not reviewed
  - italic (406, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (268, 850)
- below, all styles: curated (stage 7). Below at the middle of the foot, along the slant, as Brill, Noto Serif and STIX Two; under the middle of the letter the mark stands beside the foot, below the open side (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
  - regular (147, -110)
  - italic (112, -110)
  - semibold (162, -110)
  - semibold italic (145, -110)

**H**

- above, regular: designer. Not reviewed
  - regular (361, 850)
- above, italic: curated (stage 7). Above on the midline between the stems (2026-11-07). The designer's (481, 850), the same as V's, puts marks 23 left of it; the candidate (517) 13 right. Ĥ and Ḣ put theirs at 502-504
  - italic (504, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (362, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (396, 850)
- below, regular, semibold, semibold italic: designer. Not reviewed
  - regular (362, -110)
  - semibold (362, -110)
  - semibold italic (365, -110)
- below, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (313, -110)

**I**

- above, regular, italic, semibold italic: stem-axis rule (stage 7b). X on the stem's axis
  - regular (148, 850)
  - italic (311, 850)
  - semibold italic (196, 850): the designer's was deleted: set by the stem-axis rule
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (160, 850)
- below, regular, italic, semibold italic: stem-axis rule (stage 7b). X on the stem's axis
  - regular (148, -110)
  - italic (115, -110)
  - semibold italic (174, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (160, -110)

**J**

- above, regular, italic: designer. Not reviewed
  - regular (182, 850)
  - italic (392, 850)
- above, semibold: designer, Y snapped to the reference (stage 5). The designer's, kept: reviewed by eye; marks look right
  - semibold (203, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: set with the slant, without K
  - semibold italic (249, 850)
- below, all styles: metric candidate (stage 6). The designer's was deleted: full-descender reference on a letter that is not one
  - regular (120, -257)
  - italic (146, -285)
  - semibold (131, -267)
  - semibold italic (187, -249)

**L**

- above, regular: designer. Not reviewed
  - regular (151, 850)
- above, italic: curated (stage 7). Above on the stem's axis (2026-11-07), not 75 right as the designer's (389, 850), where the designer centred the acute of Ĺ (10 right)
  - italic (314, 850)
- above, semibold: curated (stage 7). Above on the stem's axis (2026-11-07), where the designer centred the acute of Ĺ (8 left)
  - semibold (161, 850)
- above, semibold italic: curated (stage 7). Above on the stem's axis, less K = 150 (2026-11-07), where the designer centred the acute of Ĺ (8 left)
  - semibold italic (209, 850)
- below, regular: designer. Not reviewed
  - regular (262, -110)
- below, italic, semibold italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (236, -110)
  - semibold italic (277, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (267, -110)

**T**

- above, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (308, 850)
  - italic (456, 850)
  - semibold (299, 850)
  - semibold italic (295, 850)
- below, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (308, -110)
  - italic (261, -110)
  - semibold (299, -110)
  - semibold italic (274, -110)

<!-- END GENERATED: stem capitals -->

## Diagonal capitals: A K M N V W X Y Z

- N above, italic: the metric candidate (`tex/italic_a_test_sheet.pdf`), approved 2026-12-29 and in the patch; the designer's anchor was 38 left of the middle between the stems.
V below at the vertex, W below between its two vertices, A above at the apex, in every style (2026-12-29, `tex/cap_anchors_test_sheet.pdf`; `ANCHOR-MODEL-HISTORY.md`, "V W P F below, A P above"). W above at the middle of the letter, with the accents of Ŵ Ẅ Ẇ Ẃ Ẁ snapped to it (Ẅ sideways; its height is level with Ü's) (2026-12-29, `tex/cap_above_test_sheet.pdf`; the same file, "W F above").

Y below: on its stem (stem-axis rule, stage 7b, approved 2026-12-26; `ANCHOR-MODEL-HISTORY.md`, "U, Y and semibold D below"). N below in the italics: at the middle between its two stems, with the accents of Ṇ Ṉ, and italic Ṋ, snapped to it (stage 9-); semibold X below: at the middle, the metric candidate (both 2026-12-27, `tex/feet_below_test_sheet.pdf`; `ANCHOR-MODEL-HISTORY.md`, "R and other letters on two feet, below"). The rest is not yet written.

<!-- BEGIN GENERATED: diagonal capitals -->

**A**

- above, regular: curated (stage 7)
  - regular (361, 850): above the centre of the cut apex (x 334..389); the designer's 354 is left of it, the candidate 346 further left. Only regular needs curation: its apex is cut at an angle; the others' is symmetric, and the candidate is on it (within 6; tex/cap_anchors_test_sheet.pdf, 2026-12-29)
- above, italic: metric candidate (stage 6). The designer's was deleted: off the letter's vertex (V), the middle between its two (W) or its apex (A)
  - italic (514, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (350, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (382, 850)
- below, regular: curated (stage 7)
  - regular (339, -110): centre between the serif feet, 115.5 and 562.5; Ạ has 338; the designer's 308 is left of it
- below, italic: designer, Y snapped to the reference (stage 5). The designer's, kept: at the middle of the feet, along the slant, as in the comparison fonts
  - italic (308, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (350, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (349, -110)

**K**

- above, regular, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (323, 850)
  - italic (499, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (340, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - semibold italic (369, 850)
- below, regular: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (323, -110)
- below, italic: designer. The designer's, kept: at the middle of the feet, along the slant, as in the comparison fonts
  - italic (292, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (340, -110)
- below, semibold italic: designer. The designer's, kept: left of the middle of the feet, along the slant, as in the comparison fonts
  - semibold italic (342, -110)

**M**

- above, regular, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (418, 850)
  - italic (583, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (428, 850)
- above, semibold italic: designer. Not reviewed
  - semibold italic (431, 850)
- below, regular, italic, semibold italic: designer. Not reviewed
  - regular (393, -110)
  - italic (363, -110)
  - semibold italic (393, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (428, -110)

**N**

- above, regular, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (353, 850)
  - italic (514, 850)
- above, semibold: metric candidate (stage 6). No designer anchor
  - semibold (354, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: off the marks of its own precomposed letters
  - semibold italic (394, 850)
- below, regular: designer. Not reviewed
  - regular (348, -110)
- below, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (310, -110)
- below, semibold: metric candidate (stage 6). No designer anchor
  - semibold (354, -110)
- below, semibold italic: curated (stage 7). Below at the middle between the axes of the two stems, halfway up, across the slant, as italic N and nearly as regular and semibold N (5 and 6 left); the upper left serif, longer than in the other styles, puts the candidate 14 left (tex/feet_below_test_sheet.pdf, 2026-12-27)
  - semibold italic (375, -110)

**V**

- above, regular, italic: designer. Not reviewed
  - regular (336, 850)
  - italic (481, 850)
- above, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - semibold (331, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (328, 850)
- below, regular, italic: designer. Not reviewed
  - regular (318, -110)
  - italic (263, -110)
- below, semibold: curated (stage 7). Below at the vertex (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
  - semibold (312, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (295, -110)

**W**

- above, regular, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (474, 850)
  - italic (635, 850)
- above, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - semibold (493, 850)
- above, semibold italic: curated (stage 7). Above at the middle of the letter's ink, along the slant, less K, as the other styles; the designer's (450, 850), regular's, is 26 left of it, and the candidate (492) 16 right (tex/cap_above_test_sheet.pdf, 2026-12-29)
  - semibold italic (476, 850)
- below, regular: curated (stage 7). Below at the middle between the two vertices, along the slant (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
  - regular (460, -110)
- below, italic, semibold: metric candidate (stage 6). The designer's was deleted: off the letter's vertex (V), the middle between its two (W) or its apex (A)
  - italic (431, -110)
  - semibold (489, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (459, -110)

**X**

- above, regular: designer. Not reviewed
  - regular (332, 850)
- above, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (495, 850)
- above, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - semibold (364, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (362, 850)
- below, regular, semibold italic: designer. Not reviewed
  - regular (307, -110)
  - semibold italic (307, -110)
- below, italic: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (287, -110)
- below, semibold: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - semibold (354, -110)

**Y**

- above, regular: designer. Not reviewed
  - regular (295, 850)
- above, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (457, 850)
- above, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - semibold (316, 850)
- above, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (319, 850)
- below, all styles: stem-axis rule (stage 7b). X on the stem's axis
  - regular (294, -110)
  - italic (258, -110)
  - semibold (315, -110)
  - semibold italic (290, -110)

**Z**

- above, regular, semibold italic: designer. Not reviewed
  - regular (320, 850)
  - semibold italic (320, 850)
- above, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (470, 850)
- above, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - semibold (321, 850)
- below, regular: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - regular (310, -110)
- below, italic, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (267, -110)
  - semibold (308, -110)
- below, semibold italic: designer. Not reviewed
  - semibold italic (287, -110)

<!-- END GENERATED: diagonal capitals -->

## S U

U below: the peak rule, halfway between the letter's middle and its lowest point (stage 7c, approved 2026-12-26; `ANCHOR-MODEL-HISTORY.md`, "U, Y and semibold D below"). U above is open, and S.

<!-- BEGIN GENERATED: S U -->

**S**

- above, regular, semibold italic: designer. Not reviewed
  - regular (232, 850)
  - semibold italic (232, 850)
- above, italic: curated (stage 7)
  - italic (390, 850): above: over the middle of the letter's upper half, 13 left of the whole letter's, where semibold italic's has it (tex/diaeresis_test_sheet.pdf, 2026-12-30)
- above, semibold: metric candidate (stage 6). The designer's was deleted: below the capital reference
  - semibold (238, 850)
- below, regular: designer. Not reviewed
  - regular (234, -110)
- below, italic, semibold: designer, Y snapped to the reference (stage 5). Not reviewed
  - italic (204, -110)
  - semibold (234, -110)
- below, semibold italic: metric candidate (stage 6). The designer's was deleted: regular's anchor, copied
  - semibold italic (217, -110)

**U**

- above, regular: designer. Not reviewed
  - regular (346, 850)
- above, italic: metric candidate (stage 6). The designer's was deleted: off the letter's centre
  - italic (498, 850)
- above, semibold: curated (stage 7)
  - semibold (351, 850): above: on the middle between the stems, as in the other styles; the candidate is 12 left of it (tex/accent_last_test_sheet.pdf, 2026-12-30)
- above, semibold italic: curated (stage 7). Above on the letter's axis, as italic V (2026-11-07): marks shaped with dot, macron, circumflex land on it (the midline between the stems); the designer's (346, 850), regular's, put them 30 left
  - semibold italic (376, 850)
- below, all styles: rounded letter rule, or the peak rule for O C G Q and U below (stage 7c). X by the peak rule
  - regular (326, -110)
  - italic (284, -110)
  - semibold (336, -110)
  - semibold italic (336, -110)

<!-- END GENERATED: S U -->
