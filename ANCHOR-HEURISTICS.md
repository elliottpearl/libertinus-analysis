# Anchor model and anchor candidates

How Libertinus places above- and below-anchors (GPOS mark-to-base classes 0 and 2), and how to calculate a candidate anchor from font metrics alone.

This file is the working reference: every number and formula needed to compute or check an anchor. The report, `tex/libertinus-analysis.tex`, states the model only briefly ("Anchor model", "Italic anchor model", "Semibold italic anchor model", "Mark anchor model"; the Y tables are in "Vertical references, anchor Y coordinates and reference, and clearance"). The derivations, measurements, dates and rejected alternatives are in `ANCHOR-MODEL-HISTORY.md`. When the model changes, update this file and the history, and the report's brief statement if what it says is no longer true.

A candidate is a geometric centre. The candidate of this model, which stage 6 writes, is called the **metric candidate** (since 2026-12-05): it reads only the glyph's metrics (bbox, advance width, slant, K, reference lines), never its contours. Rules that read the contours and override it for groups of letterforms (stem axis, the rounded letter rule, counter apex, the peak rule for the round capitals) are **outline rules**. A type designer places anchors at the optical centre, where a mark looks best; this project substitutes something it can compute. Designer anchors are inconsistent (many are copied or wrong), so compare candidates with them only in aggregate.

**What decides an anchor** (direction set 2026-12-29, softened the same day: the model is the default, not the only authority; `ANCHOR-MODEL-HISTORY.md`, "What has authority"):

1. By default the geometric model: the metric candidate, or the outline rule of the letterform.
2. Where the model leaves a choice (which part of the letter a mark belongs with, which rule fits a letterform), the usage of the other well-designed fonts (Gentium Plus, Noto Serif, Junicode, STIX Two, Brill, TeX Gyre Pagella; not Langscitinus). A copy of their coordinates is never the reason.
3. The designer's anchors and precomposed letters are evidence, in aggregate. Where a precomposed accent disagrees with a settled anchor, the accent is normally snapped to the anchor (stage 9-: sideways, and in height where it is off the combining mark's; `PATCH-PIPELINE.md`), not the anchor fitted to the accent. Exceptions by decision, which stay as drawn: Å's ring and the apostrophe carons (`data/precomposed_fine.py`). Of the Vietnamese double accents only the arrangement stays, the second accent beside the first or in its bowl, not stacked above it (`data/precomposed_beside.py`; the tilde of Ẫ Ễ Ỗ Ẵ is above): the first accent is snapped like any other, except the height of Ẫ Ễ Ỗ Ẵ Ẳ, which leaves room for the second, and the second is placed from the first, on many letters as on a model letter (`BESIDE_AS` and the lists after it in `data/precomposed_redraw.py`). The accents of the horned letters follow the plain letter's (ớ as ó, 2026-12-30), no nearer than 30 to the horn.

4. **Continuity with the designer.** Some continuity with the designer's precomposed letters is wanted for its own sake. A convention that the designer follows consistently may be kept where the model would do otherwise, on three conditions: it is recorded as a choice, with what it keeps; it is a convention over several letters or styles, not one glyph's accent; and the accents it is taken from are not then snapped to the anchors made from them. The dot lookup is the example: the dots of ḃ ḋ ḣ ỵ give b d h y their dot anchors, and stay where the designer has them sideways.

**Circular evidence.** If an anchor is fitted to the designer's accents and those accents are then snapped to the anchor, their agreement says nothing about whether the anchor is right; do not cite it. The anchors for which this matters are listed in the history section and in `TODO.md`.

## 1. The model

- **The base anchor is where the mark goes.** The clearance between base and mark is built into the base anchor, not the mark. (Noto is the opposite: base anchors sit on the x-height or baseline, the mark anchor is at the origin, and the clearance is in the mark outline.)
- **The mark anchor is near the centre of the mark.** For a symmetric mark it is at the horizontal centre of the outline. For an asymmetric mark such as the acute or grave, it is a few units to one side.
- **The mark anchor's height:** for an above-mark it is about 140 above the bottom of the outline. That is near the top of a tall mark (circumflex) and above the top of a short one (macron, dot). An x-height base's above-anchor is 216 above the x-height, so the bottom of a tall mark is about 75 above the base, and a short mark sits a little higher. A below-mark's anchor is typically about 50 below the top of its outline (median 46–54 by style). The medians in regular, italic, semibold and semibold italic are 143, 142, 157 (60 for the marks of semibold's old `top_punkt` class) and 147 above, and 46, 48, 54 and 54 below.
- **Italic:** the same model applies along the italic axis (section 3).

## 2. Anchor Y (all styles)

The Y of a base anchor is the glyph's vertical aspect plus that aspect's clearance. Roman and italic styles use the same Y values, so marks sit at the same heights in all styles.

| | aspect | regular | italic | semibold | semibold italic |
|---|---|---|---|---|---|
| aspect Y, band | ascender `a` | 698 [688, 698] | 698 [688, 698] | 698 [690, 698] | 698 [696, 705] |
| | capital `c` | 645 [645, 658] | 645 [645, 658] | 645 [645, 662] | 645 [645, 662] |
| | x-height `x` | 429 [429, 442] | 429 [429, 450]* | 434 [433, 457]* | 434 [434, 458]* |
| | baseline `b` | 0 [−20, 0]* | 0 [−20, 1]* | 0 [−20, 1]* | 0 [−20, 0] |
| | descender `d` | −232 [−238, −227] | −232 [−238, −227] | −232 [−238, −212] | −232 [−239, −219] |
| anchor Y reference | above, ascender | 885 | 890 | 885 | 890 |
| | above, capital | 850 | 850 | 850 | 850 |
| | above, x-height | 645 | 645 | 645 | 645 |
| | below, baseline | −110 | −110 | −110 | −110 |
| | below, descender | −319 | −319 | −319 | −319 |
| clearance | ascender | 187 | 192 | 187 | 192 |
| | capital | 205 | 205 | 205 | 205 |
| | x-height | 216 | 216 | 211 | 211 |
| | baseline | 110 | 110 | 110 | 110 |
| | descender | 87 | 87 | 87 | 87 |

Semibold's capital row is the patched value. The designer set semibold's capitals near 805 (clearance 160) and compensated only in the `.cap` marks, so marks without a `.cap` form crashed into capitals; the patch moves the capitals to 850 and adds 45 to the `.cap` mark anchors.

The bands are the designer's BlueValues/OtherBlues from the SFDs, except those marked *: the baseline bands of regular, italic and semibold, widened on 2026-12-27 from −12 to semibold italic's −20, so that letters with a deeper overshoot (−13 to −19: regular Ɇ ɯ ɹ ɺ, italic ɯ ɺ ʊ, semibold b ƀ ƃ ɓ ɐ ɯ ɹ Ɇ) have their marks at the height of the others and not 10 to 17 lower; and the x-height bands, widened on 2026-11-07 (from 442, 447, 447) so that x-height letters rising 1–11 above the designer's band (italic ɐ ɞ ɡ ɵ ɽ ʂ ʐ ʑ, semibold ɢ ʑ, semibold italic ʐ ʑ) snap to 645 like their base letters; no IPA above-mark overlaps them there. In code these numbers are `VERTICAL_THRESHOLDS_OPT`, `ANCHOR_Y_REF_OPT` and `CLEARANCES_OPT` in `fontmetrics_helpers.py`.

**Choosing the aspect.** For the above-anchor of a capital (Unicode category `Lu`, plus U+0294–U+0296), the aspect is always the capital, and the candidate Y always snaps to the capital reference (850), even if `ymax` is above the band: capitals have no ascenders, and what rises above the capline (J's top stroke in the italic styles, T's serifs in the semibold styles, Ø's slash, Ʒ, the hooks of Ƈ Ɠ) is away from the centre where the mark sits. The aspect string still records the excess (`c+34` for semibold italic J). The exception is capital iota Ɩ U+0196, a genuine ascender, which takes the ascender aspect (885; italic styles 890). Italic ʔ ʕ, whose tops are 27 and 38 above the capline, have curated anchors with the bowl overshoot ε = 10 (`ay = 850 + delta − 10`: 867, 878). For everything else, compare `ymax` with the nearer of x-height or ascender. For the below-anchor, compare `ymin` with baseline or descender. The result is written as an aspect string: `x` means `ymax` is inside the x-height band; `x+33` means it is 33 above the aspect value and outside the band.

**Candidate Y.**
- Inside the band: snap to the reference (`ay = 645` for `x`).
- Outside the band: the reference plus the delta, moved back toward the glyph by an overshoot correction ε. Above: `ay = ref + delta − ε`. Below: `by = ref + delta + ε`. Equivalently, `ay = ymax + clearance − ε`.

**Overshoot ε.** A flat stem overshoots its aspect by 2. Bowls overshoot by 6 at the descender, 10 at the baseline, 10 at the x-height and 13 at the capital height. Ascenders get 0 (`ymax = 698` for every full ascender). Bbox metrics cannot tell a bowl from a stem, so the code uses 2 everywhere except ascenders (`OPTICAL_CORRECTION`). A human choosing a bowl value should use the bowl numbers.

## 3. Anchor X

Calculate Y first: in italic styles X depends on the anchor's own height (aspect plus clearance), not the aspect's height. An error of 10 in Y moves X by about 2.

| style | θ | tan θ | base candidate X | K above | K below |
|---|---|---|---|---|---|
| regular, semibold | 0 | 0 | bbox midpoint `(xmin + xmax) / 2` | 0 | 0 |
| italic | 12° | 0.2126 | `W/2 + Y tan θ` | 0 | 0 |
| semibold italic | 11.5° | 0.2035 | `W/2 + Y tan θ − K` | 150 | −12 |

`W` is the advance width (`width` in the fontmetrics).

### Rounded letters: the rounded letter rule (approved 2026-12-17; stage 7c)

One rule for the letters drawn from o's bowl, with a method for each kind, measured across the slant (de-slanted about half the x-height) and carried at the slant; the same in every style, above and below alike (no lean):

- **Closed** (o, b d p q, ɑ ꭤ ɒ, and a above: in the italic styles, where it has one storey, since 2026-12-29, in the romans since 2026-12-30, there also below since 2027-01-01; only on the bowl's side: b d below, p q above): X is the **ink centroid** of the letter cut to o's band (o's bbox bottom to top, overshoots included). s below takes its ink centroid too (2026-12-30), though it has no bowl of o's.
- **Open** (c e ɔ ə ǝ ɘ): the **halfway rule**: X halfway between o's middle (a copy of o set against the letter's bowl side, edge to edge) and the letter's bbox middle, i.e. o's middle moved m = (W_o − W)/4 toward the bowl.

**Two stems** (n and u above, 2026-12-30, same stage): X halfway between the middles of the letter's two stems at half its height, across the slant. The serifs, which lie on opposite sides at the top and the bottom, do not count. In the roman styles v and y take the same rule (2026-12-30), between their two arms at half the height above the baseline: 7 to 14 right of the letter's middle, since the left arm is the heavier. Not w, nor the italics, whose left arm is curved.

It replaces the round rule (decided 2026-12-04, never in the patch) and the counter axis of b d. It does not carry over to the round capitals O C G Q (`LATIN-ANCHORS.md`, "Round capitals"). Evidence: `tex/rounded_letter_rule_test_sheet.pdf` and `ANCHOR-MODEL-HISTORY.md`.

### Round capitals O C G Q: the peak rule (approved 2026-12-17; stage 7c)

X only, measured across the slant (de-slanted about half the cap height) and carried at the slant: halfway between O's middle and the letter's peak, its highest outline point for the above anchor, its lowest for the below anchor (in the patch, the mean x of the on-curve points within 2 units of that extreme; the sheet measures it on the outline, within 1–5 units of it, 8 at G's flat bottom). O's middle is O's bbox middle; in C and G, the middle of a copy of O set against the letter's left edge. Q takes O's X (its lowest point is the tail). The peak carries the designer's humanist stress (O's top lies left of its middle, C's and G's tops rise toward the terminal); halving it keeps that stress from tipping the marks. Not O's counter peaks, which slant further and fit the designer's placements worse.

U takes the rule for its below anchor (approved 2026-12-26), with its own bbox middle in the place of O's: X 326 / 284 / 336 / 336 (regular / italic / semibold / semibold italic). Above, U has the stroke axes (stage 7b2).

### Roman (regular, semibold)

The candidate is the midpoint of the bounding box. It suits mostly symmetric letterforms.

### Italic

The glyph's *italic lane* is its advance-width box slanted by θ, and the lane's midline is `X = W/2 + Y tan θ`. The candidates are the midline at the anchor heights: `ax = W/2 + ay tan θ` and `bx = W/2 + by tan θ`.

| anchor | ay or by | ax or bx |
|---|---|---|
| above, x-height | 645 | W/2 + 137 |
| above, capital | 850 | W/2 + 181 |
| above, ascender | 890 | W/2 + 189 |
| below, baseline | −110 | W/2 − 23 |
| below, descender | −319 | W/2 − 68 |

Example: italic n has W = 518, giving `ax = 396` and `bx = 236`. The font has 394 and 235. The above-anchor is right of the below-anchor by `(ay − by) tan θ`, about 160 for an x-height letter.

### Semibold italic

This style has its own model, and the patch keeps it. The designer used regular's anchors on slanted outlines: 42 of 44 above/below mark anchors and 319 of 384 above/below base anchors are regular's coordinates exactly. Neither base anchor nor mark anchor carries `Y tan θ`. Both are left of the italic-model position by about the same shift K, so the errors cancel when the anchors meet.

**Measured shift `k` vs model constant `K`.** Each anchor has its own measured shift: how far it lies left of its italic-model position.
- base: `k = W/2 + Y tan θ − X`
- mark: `k = C + Y tan θ − (X − d)`, where `d` is the mark's offset from its axis in regular (0 for a symmetric mark)
- a mark lands `k_mark − k_base` right of the base's midline (n `k = 170`, macron `k = 141`: macron lands 29 left)

Measured shifts vary (about `Y tan θ` at the anchor's height plus a small amount; U+0313 at Y 605: 125, U+0309 at Y 765: 168), and only their differences matter. The model fixes one `K` per class for every base and mark anchor: **K = 150 above, K = −12 below**. These are the medians of the designer's mark shifts (most above-marks 132–168, below-marks −23 to −4), chosen so that most designer mark anchors conform. The designer's base anchors have median shifts of 139 / −1 (lowercase Latin+IPA, above / below) and 173 / −5 (capitals). An anchor conforms if its `k` is close to `K`.

Candidates: `ax = W/2 + ay tan θ − 150` and `bx = W/2 + by tan θ + 12`.

| anchor | ay or by | ax or bx |
|---|---|---|
| above, x-height | 645 | W/2 − 19 |
| above, capital | 850 | W/2 + 23 |
| above, ascender | 890 | W/2 + 31 |
| below, baseline | −110 | W/2 − 10 |
| below, descender | −319 | W/2 − 53 |

Example: semibold italic n has W = 606, giving `ax = 284` and `bx = 293`. The font has 264 and 265 (regular's values), so the macron lands 29 left of the midline.

The cancellation is approximate. `k` for a mark is `Y tan θ` plus a constant, while the designer's base anchors sit near `W/2 − 9` at every height, so the error grows by 2 for every 10 units of height difference between the anchors. The median distance of a designer base anchor from the candidate is about 20 for lowercase and 30 for capitals.

The italic model is the case K = 0. Using it here would put above-marks about 150 too far right. Patch only anchors that do not conform, moving them to these candidates. The non-conforming groups the patch corrected (`.cap` marks without K; a s h J above, set with the slant; marks with unusual k; many capitals; ʮ ʯ transposed) are listed in `ANCHOR-MODEL-HISTORY.md`, "Semibold italic"; those still open (2026-12-29: D B X ȵ above, D below) are in `TODO.md`.

### Mark anchors

A mark anchor lies on the mark's own axis: `X = C + Y tan θ + d − K`.
- `C` is where the axis meets the baseline: the horizontal centre of the outline with the slant removed. Measure the centre of the sheared outline `x' = x − y tan θ`.
- `Y` is the mark anchor's height (section 1).
- K is the style's value from the table (0 except in semibold italic).
- `d` is regular's offset of the mark from its axis (`X − C` in regular): 0 for a symmetric mark, e.g. −32 for the acute. An asymmetric mark keeps it in every style.
- The ordinary double grave and double acute (2026-12-29) have their feet evenly on either side of the anchor in every style: the middle of the ink 47 left or right of it.
- The capital forms of the four asymmetric accents have distances of their own, the same in every style (stage 4, `OFFSET`, 2026-12-29). The middle of the ink stands right of the letter's anchor by: acute 12, grave −31, double acute 40, double grave −40 (so `d` is the negative of these). For the double accents this is a rule: the feet stand evenly on either side of the anchor. The acute and the grave have one foot; theirs is the designer's median over the precomposed capitals of all four styles.

When the anchors meet, the mark's axis lies on the base's midline: an italic mark is displaced along the italic axis, not straight up or down.

The patch enforces this for the X of symmetric above marks and, since 2026-11-12, symmetric below marks (K below −12 in semibold italic; not the tacks), setting a mark's shift `k = C + Y tan θ − X` to K exactly (mark-axis rule, stage 4, 2026-11-09; threshold 10 until 2026-11-12, now none). `C` is the centre of the de-slanted ink bounds (within 2.2 units of the mirror or 180°-rotation symmetry axis on every symmetric mark; kept 2026-11-12), except for the combining letters that are not boxy: the area centroid for e c h r t (U+0364 U+0368 U+036A U+036C U+036D), and for combining i (U+0365) the stem's midline at the stem's top, carried to the baseline at the slant (`AXIS_MEASURE` in `font_patching_markaxis.py`). Other mark anchors are curated one at a time (until 2026-12-29 against the precomposed glyphs; section "What decides an anchor" above). The history of the mark anchors is in `ANCHOR-MODEL-HISTORY.md`, "Mark anchors".

### Central-stem letters

Letters with a central stem and no curl (i, ı, j, ȷ, l, m by its middle stem, I, T, ɪ; Y below only, since 2026-12-26) have their above anchor, and all but j and ȷ their below anchor, on the stem's axis (stem-axis rule, stage 7b, 2026-11-12): `X = m(y_ref) + (Y − y_ref) tan θ − K`, where `m` is the stem's midline, the mean of its two straight edges read from the control points, and `y_ref` the top of their overlap in height for the above anchor and its bottom for the below anchor. Y is not touched. The rule runs after the curated anchors and sets X over them; derived letters (ɨ ɩ ɫ Ŧ ɱ …) move with their base letter in stage 8, and ɾ ɿ are not in the group (hooked top).

The anchor is carried at the declared θ, not at the stem's own angle (lowercase italic stems are steeper, 12.1–13.5°; I and T shallower, 10–11°): the stem's own angle was tested and rejected, because the designer's dots and precomposed accents sit left of the θ line, not right of it.

In italic and semibold italic, curls move the optical centre, and the rule adapts: dotted i and j put the above anchor over the centre of the dot (11–13 left of the stem's axis); dotless ı and ȷ put it on the axis of that dot, so that an accent takes the dot's place (their curved entry stroke pulls the centre left, and the precomposed ì í î … ĵ ǰ agree); the below anchors of i, ı, l (curled foot) go under the middle of the foot, which is 30 to 36 right of the stem (2026-12-27: the outermost ink at y 6–30, across the slant; letters on them, ɨ ł ɫ ɬ ƚ ⱡ ɩ, take the middle of their own foot; ɭ ȴ, whose foot is a tail, keep a curated anchor under the stem); the above anchor of m (arches) is left out, to be curated. See the report and `tex/stem_axis_test_sheet.pdf`, `tex/stem_angle_test_sheet.pdf`.

**One-foot letters** (2026-12-31, `ONE_FOOT` in the same module; below only): r ɾ F, and f in the upright styles, take their below anchor on the axis of their stem by the same formula. Their stem is at the side, not in the middle, so the reason is another one: it is all that stands on the baseline. Not above, where the arm or the hook belongs to the letter too. Not p and q, whose marks go below the descender, under the middle of the letter (the metric candidate); nor P (curated at the middle of its foot, 5 to 10 right of the stem); nor italic f (counter apex).

### Letter rules (stage 7b2, 2026-12-31)

Anchors that were curated one by one for the same reason. X is a feature of the outline across the slant, carried at θ to the anchor's height, less K; Y is a reference line unless noted.

| rule | X | letters |
|---|---|---|
| counter apex | the lowest point of a hook's upper edge (below), the highest of an arch's underside (above) | below j ȷ ɟ ʄ ʝ ƒ, italic f ſ; above f ƒ |
| stem | the stem's axis, as for the central-stem letters | below ɼ ʃ, ɿ with descender; above L ʟ ɹ ɺ ɻ |
| middle stem | the same, of the stem nearest the middle | ɰ below |
| peak, open to the left | C's peak rule mirrored: O set against the letter's right edge | Ɔ |
| halfway with O | ə's halfway rule with O in o's place | Ə above |
| stems | halfway between the outer stems at half the letter's height | ŋ Ŋ; semibold italic N below, ʉ |
| stroke axes | the line halfway between the axes of the letter's two strokes, fitted where a height crosses exactly two (12 to 88 % of the height; U 45 to 90 %), followed to the letter's top or foot. Only at the open end; at the point (A above, V below) the mark goes to the point | A ʌ below, H U above |
| apex | the middle of the one stroke at the top, down to the height where it splits into two | A above |
| upper part | two steps. (1) Find the part: from the top down to the first extreme of the outline on each side (swelled out, then back by more than 2 units; across the slant), whichever is lower. That the letter has such a part, and that it is not the whole letter, is a label in the table, not found by the script. (2) Centre on it with the "ink" rule: the middle of the part's tight box, slanted in the italics. This is not the metric rule, which in italic takes the advance width. Never a fixed fraction of the height | æ z above |
| from ʒ | ʒ's anchor, moved by the fit of ʒ inside the letter (`fit_base`) | ɮ below |
| foot | the middle of the ink at y 6–30 | P below, ʎ |
| ink | the middle of the ink's box | regular's superscript letters, above; Ʋ Ʊ; ʍ below; W above; ȴ ɭ below (with the curl or tail) |
| shared stroke | the middle of the stroke that the two letters of a digraph share, the second from the left where a height crosses three or more (the median over 15 to 85 % of the height) | Œ œ ɶ above and below, Æ æ below |
| outer feet | halfway between the outermost strokes at the baseline (V: its one vertex) | V W below |
| vertex | the middle of the leftmost stroke at the baseline, where the arms meet; the tail does not count | italic y below |
| lower bowl | the middle from the stem's right edge to the bowl's, between the baseline and 120 | β below |
| as c | as far from the middle of the ink as the halfway rule puts c's | ʗ above |
| advance | the middle of the advance width | the no-break space |

Y that is not a reference: ʝ ƒ below take the metric candidate's own Y (their hooks end above the descender line), and so do ȴ ɭ, but semibold ɭ has its fixed Y (`tail_y`); the superscripts have 175 above the letter's top, and one height, 805, for those without an ascender. Styles that a rule does not cover (regular L; ɻ in the semibold styles; N ʉ elsewhere) have another stage's anchor, within 8 of the rule.

### Dots: the dot lookup

The dot above (U+0307), the vertical line above (U+030D) and the dot below (U+0323) on the letters of `data/dot_letters.py` are placed by a second mark-to-base lookup (stage 9b, `font_patching_dotanchors.py`), added to `mark` after the main one; for a base it lists, its anchor replaces the main lookup's (HarfBuzz applies lookups in order, and a later attachment replaces an earlier one), and a base it does not list, or lists without an anchor of that class, keeps the main lookup's. Its mark anchors are copies of the main lookup's. This restores the designer's dot convention: in every style the dot of ḃ ḋ ḣ is at the height of ȧ ṅ and the dot of ỵ at the height of ạ ṇ (ḟ ẛ ṫ are the exceptions, with the dot above the top).

- **Y:** the x-height reference above (645), the baseline reference below (−110), as on an x-height letter.
- **X, in order:** (1) the designer's precomposed letter, where it has the dot at the x-height-letter height (ḃ ḋ ḣ ỵ), so that composed matches precomposed: X = centre of its dot − the base's shift inside it (`fit_base`) − the dot mark's centre + its anchor X; (2) a derived letter of `data/derived_letters.py` whose base is listed inherits the base's dot anchor, moved by `fit_base` (at least `MIN_FIT`), and if that leaves the dot under `MIN_GAP` (the derived letter is drawn a little differently where the dot lands) it is pushed sideways as in (3) (2026-11-21); (3) otherwise the model's X for the x-height body (the ink between the baseline and the x-height): roman, its ink midpoint; italic, `W/2 + Y tan θ − K`; then pushed sideways in steps of 4, up to 200, to the nearest X where the dot keeps `MIN_GAP` from the letter and its centre stays within the body's extent across the slant. A letter with no such X gets no dot anchor.
- **Which letters:** a letter is listed only if its dot is clear in all four styles (gap at least MIN_GAP − 6, or the designer's precomposed position) and sits over the letter's body; the judgement calls among the clear ones are `EXCLUDED_ABOVE` / `EXCLUDED_BELOW` with a reason. The sheet's "Open" group is what remains undecided.
- **Height of the push below** (2026-12-27): the dot below is now at −70 on a baseline letter, 60 from a round one. The semibold styles measure the push there; regular and italic still measure it with the dot at −87 (`PUSH_TOP`), where the letters were approved, so there a dot below may be nearer than MIN_GAP.
- **MIN_GAP** is the designer's closest dot among ḃ ḋ ḣ in the style: 61 regular, 63 italic, 31 semibold, 40 semibold italic, read from the released fonts (the patch raises semibold's dots, stage 9-). A vertical line is judged by its own gap on o (38–40 below, 52–67 above), since it is taller than a dot.
- **Precomposed letters** of `data/precomposed_letters.py` (those without a mark on that side) whose base letter is listed inherit its dot anchor by `fit_base` (ḅ ḍ ḥ ķ above, ý ÿ ṕ … below).
- **Height, composed and precomposed:** the same since 2026-12-29. The dot below is at −70 everywhere (`TOP`, stage 9-), and U+0307 and the dots of the precomposed lowercase letters are level with i's (`FOOT`). Before, the precomposed dots stood 10–32 off the reference.

### No audible release: the left angle above U+031A (stage 7d, 2026-12-27)

U+031A (IPA "no audible release", p̚) is the only mark of the top-right corner class (the designer's `right`; class 3, in semibold class 5, added by the patch). It is placed like the release marks ʰ ⁿ ˡ: after the letter, never over it, with a width of its own. `BASES` in `font_patching_corneranchors.py`: the stops (`STOPS`: b c d g k p q t ɡ ɖ ɟ ɢ ʈ ʔ ʡ ɓ ɗ ɠ ʛ ʄ ƙ ƥ ƭ ƫ ƈ ʠ ȶ ȡ) and m n ŋ. In every style:

- **Y:** the foot of the mark's ink on the x-height (the top of x's ink).
- **X:** ʰ's left side space from the letter's advance, in the italics measured along the slant; farther right, in steps of 5, only where the letter's ink (a hook past the advance) would come within `MIN_INK` = 45.
- **Width** (`mark_widths`, added to the letter by stage 9c): ˡ's ink distance to a following `]`. Before ˈ, ʰ's distance to it, but at least `MIN_AFTER` = 120. Before a glyph that would still come within 25 (T, V, y … in regular), as much more as it needs, in steps of 20.

The mark's outline is moved to that place, so its anchor is (0, x-height) and a letter's is (advance + push, x-height); no slant term or K. On a letter without the anchor the mark stands at the same place, without the width. The designer's corner anchors on other letters are deleted.

### Above right: the comma U+0315 and the dot U+0358 (stage 7e, 2026-12-24)

Class 1 (`komb_OR`), one base anchor for the horn U+031B, U+0315 and U+0358 (`font_patching_aboveright.py`).

- **U+0315** on the consonants of `CONSONANTS` and `CAPITALS` (at the same height on both): at the letter's advance and the drawn height if its ink is then at least `MIN_GAP` = 22 from the letter's; otherwise moved right until it is.
- **U+0358** on O o: the designer's anchor (semibold: regular's relation, right edge − 46, 606 and right edge − 43, 396). The forms with a tone mark take the plain letter's anchor, moved with the letter's right edge below the accent.
- No anchors on superscript letters. The horn has no anchors of its own (shapers compose ơ ư).

### A second above mark on a precomposed letter (stage 9a, 2026-12-24)

The shaper composes a letter and its first mark (c + caron → č), so the second mark attaches to the precomposed glyph, which needs its own above anchor (`font_patching_stacking.py`). Letters with exactly one above mark, except the apostrophe carons ď ľ ť Ľ and the horn letters:

- **Y** = the glyph's top + 170 for lowercase (the designer's median; 166–173 in every style), + 190 for capitals and, since 2026-12-27, for lowercase letters with an ascender (ĥ ĺ ǩ ȟ ḧ ḱ ḹ ḟ ẛ ḃ ḋ ḣ; not ṫ ẗ), after which the second mark takes its flatter `.cap` form (not the hook above).
- **X** = the axis of the accent drawn on the letter: the style's own mark (ordinary or `.cap`) is laid on it, and its mark anchor there, + (Y − Y_there) tan θ, is the X. K is already in the mark anchors. Where the drawn accent is not the style's mark (ĩ ī ĭ ȋ Å, italic Ḉ), X = the base letter's above anchor (ı ȷ for i j), moved with the base inside the glyph (`fit_base`) and carried up the same way. So too on ḃ ḋ ḣ, whose dot stands beside the ascender.
- It replaces the designer's anchors. Where Unicode has the letter with both marks, `ccmp` splits it into the letter with its first accent and a mark, so that it is stacked by this rule too (19 capitals; since 2026-12-27 also ḗ ḕ ṓ ṑ ṍ ṏ ṹ ṻ ǟ ȫ ǖ ȭ ǡ ȱ, and since 2026-12-30 ǘ ǜ ǚ ḯ). The designer's glyph stands for ǻ, Ṥ Ṧ ṥ ṧ and the Vietnamese letters.
- The base letter's axis was the first version of X for every letter; it was dropped because the designer's accents are often off it (`ANCHOR-MODEL-HISTORY.md`).

### A second mark below on a precomposed letter (stage 9a, 2026-12-28)

Every Latin letter with exactly one mark below, a cedilla or an ogonek (not ģ), whatever is above it (ḏ̣ ç̣ ǫ̱), gets a below anchor (`set_stacking_below`), over the designer's:

- **Y** = the glyph's lowest point − 100, so a mark goes under the cedilla or ogonek.
- **X**, under a cedilla or ogonek: the final below anchor of the plain letter is reused, whichever stage set it. It is not a middle computed from the glyph, and the hook's own position is not read. X = X_plain + (Y − Y_plain) tan θ, plus the shift of the plain letter inside the glyph (`fit_base`, nearly always 0). Regular: o (253, −110), ǫ (U+01EB) (253, −300). Italic: o (201, −110), ǫ (164, −285).
- **X**, under any other mark (dot, macron, ring …): the axis of the mark drawn on the letter, found as for the marks above, carried down along the slant. If the drawn mark is not the style's own mark, the plain letter's anchor as above.

### A second above mark on a first mark (stage 9d, 2026-12-24)

Where no precomposed letter exists (ɔ̃́), or a CGJ keeps it apart, the first mark stays a glyph and the second attaches to it by mark-to-mark (`font_patching_marktomark.py`), by the rule of stage 9a: **Y** = the first mark's top + 170 (+ 190 if either mark is a `.cap` form); **X** = the first mark's mark-to-base anchor X + (Y − its Y) tan θ. The second mark attaches by its mark-to-base anchor. Every mark of the above class but the `.sups` forms.

**Double acute and double grave as second marks** (2026-12-29; ordinary forms only, on this path and on the lowercase letters of stage 9a): they hang lower from their anchors than the other marks, so as second marks they are raised until the foot is at the height of the single acute's or grave's: rise = (foot − anchor Y of the single) − (foot − anchor Y of the double), and the mark's own anchor goes to (X − rise tan θ, Y − rise). The rise is 26 to 35; the gap is then 29–36, as the single accents'. Over a plain letter they stay at their ordinary height.

Two marks below (d̪̥, 2026-12-28) follow the same rule downward, in a second subtable: **Y** = the first mark's lowest point − 100, **X** on its axis. Not the meteg, the iota subscript, the double arrow U+0362 or the low line U+0332 (an underline at one height).

### Ogonek, hooks, cedilla and overlays (stage 9a2, 2026-12-29)

One base anchor serves the ogonek U+0328 and the hooks U+0321 U+0322, another the overlays U+0334–U+0338, a third the cedilla U+0327. The part of the letter is chosen by hand per shape; X is measured on the style's own outlines, across the slant.

- **Ogonek:** as on the precomposed letter of the same shape. Letters with a stem (i ı ɨ ɪ l t r; the right stem of a d u n ɺ): as far from the stem's axis as in į. Round feet (e o ø œ æ ɔ ə ɛ ɐ ʊ s): as far from the foot's middle as in ǫ. ʌ and z: at the same fraction of the foot as in Ą and Ę. ʉ ɯ ɑ, whose stem ends in a roman spur in every style: the ogonek's upper end on the stem's axis, not on the spur, whose underside slopes up. V: the ogonek's upper tip wholly inside the point, raised as little as that takes (12, 17, 0, 0). Otherwise Y is the ogonek mark's own anchor Y.
- **Hooks:** the same base anchor; the mark anchors put the hook's stroke on the stem's axis, as in ɖ ɳ ɭ.
- **Overlays:** X = the stem's axis (i ı j l r t f ɾ I), else the middle of the letter's body. Y = half the x-height or capital height, but 252 on i ı u (the bar of ɨ ʉ), 262 on t (ŧ), 325 on l (the tilde of ɫ). a ɐ g: X and Y the middle of the bowl's counter, since a stroke closes the bowl at half the x-height. Letters: a–z, A–Z, ı ɐ ɡ λ ɾ.
- **Cedilla:** its upper end on the middle of the letter's foot (i ı ɨ ɪ o ø ɔ ə ɛ ʊ v z, I O U Ø V Z Ɔ Ɛ), of the first foot (the bowl of a u ʉ; A), or of the middle one (m M). Y is the mark's own anchor Y, raised where the cedilla would overlap the foot by less than 8 (up to 8 on flat feet; about 22 on italic z, whose foot is arched).

### Space before the next glyph (stage 9c, 2026-12-24)

U+0315 and U+031A add no width of their own. A chaining lookup in `mark` (`font_patching_overhang.py`) adds to the letter's advance: for U+0315, what the pair needs to keep `MIN_CLEAR` = 25 between the mark and the next glyph, nothing where it is clear; for U+031A, always the mark's width ("No audible release", above).

## 4. Where candidates fail

These need an outline rule (stages 7b, 7b2 and 7c) or a curated anchor (`data/fontanchors_human/{style}.py`):
- asymmetric letterforms, where the geometric centre is not the optical one;
- letters that overhang their advance width, such as f and j, in every italic style (the lane midline comes from W);
- the below-anchor of j, and of every letter whose descender curls left (f ſ ƒ ȷ ɟ ʄ ʝ): the counter apex of the hook (stage 7b2);
- the above-anchor of j in every style: the hook pulls the bbox midpoint left of the stem, so the stem-axis rule sets X (section 3, central-stem letters). Its Y (and i's) is the candidate's, from the dot: only marks that skip the ccmp dotless swap (U+033F) attach to i or j, so the anchor must clear the dot;
- Æ, whose top edge lies right of the glyph's midpoint: the above-anchor belongs where Ǣ and Ǽ put their accents (curated), the below-anchor under the common stroke (stage 7b2, as for æ);
- Œ and œ, whose anchors, above and below, belong on the stroke shared by the two letters, right of the midpoint (stage 7b2, as for ɶ);
- in semibold italic, the non-conforming glyphs listed in `ANCHOR-MODEL-HISTORY.md`, "Semibold italic" (D B X ȵ still open).

## 5. What the code implements

The stages that compute candidates. The outline rules, the inheritance and the second marks (stages 7b to 9g) are in section 3 and `PATCH-PIPELINE.md`.

- **Y:** `get_aya` / `get_bya` in `fontmetrics_helpers.py` implement section 2 with ε = 2. `anchor_audit.py` uses them.
- **Mark anchors:** `font_patching_capmarks.py` and `font_patching_addmarks.py` implement `C + Y tan θ − K` with K = 150 in semibold italic.
- **Audit X:** `anchor_audit.py` compares X in sheared coordinates against the centre of the sheared outline, not `W/2`, with K added back in semibold italic.
- **Patch, stage 5:** `font_patching_normalizeanchors.py` moves semibold's capitals to the capital reference, snaps designer anchors within 5 of a Y reference to it, and reports the rest without moving them.
- **Patch, stage 9b:** `font_patching_dotanchors.py` builds the dot lookup (section 3, "Dots"); `run_dot_lookup_sheet.py` tests every candidate.
- **Patch, stage 6:** `font_patching_heuristicanchors.py` writes `get_anchor_candidate` (rounded) into the patched font for each Latin/IPA base that lacks an above- or below-anchor. Curated anchors overrule it; existing anchors are not moved.
- **Patch, stage 7b:** after the curated anchors, `font_patching_stemaxis.py` moves the X of the central-stem letters onto the stem's axis (section 3), over designer and curated anchors alike.
- **Patch, stage 7b2:** `font_patching_letterrules.py`, the letter rules (section 3), X and Y.
- **Patch, stage 7c:** `font_patching_roundedletters.py`, the rounded letter rule and the peak rule, X only, in the same way.
- **Fontmetrics tables:** `get_anchor_candidate` in `fontmetrics_helpers.py` gives the candidate (X, Y) for the a? and b? rows: Y from `get_aya` / `get_bya`, X from section 3 at that Y (bbox midpoint in roman, `W/2 + Y tan θ − K` in italic styles). The marks tables show each mark's anchor in the original and in the patched font, and no candidate.

## 6. The second pass: which part, which centre

The metric candidate is the first pass: it knows only the box (roman) or the advance width (italic). The second pass corrects it where the shape says otherwise. It is implemented by the outline rules of section 3 (stages 7b, 7b2, 7c). Each rule is two labels per anchor, above and below separately:

1. **The part of the letter that the mark belongs to.** A person's judgement, kept in the tables of those stages: the whole letter; the upper part (to the first extreme on each side: æ z); a point or foot (A above, V W P below); one stem; two strokes; one bowl (β, the counter apex letters); the stroke that two letters share; another letter inside this one.
2. **The centre of that part.** Computed from the outline: the middle of its box, its centre of gravity, a stem's or stroke's axis, or halfway to the highest or lowest point.

The idea is that of `data/fontsemantics/SCHEMA.md` (deleted 2026-12-31, in git before `ca5dba4`): a label for each anchor, decided once by a person, with the midpoint types bbox, stem, bowl and vertex. What was missing there was how to compute the midpoint.

- **Lower part.** The mirror image of the upper part rule was tried below S B g ʒ Ʒ z Z s E (2027-01-01): it gives the middle of the letter, because the lower part is the widest, or fits other fonts less well. The parts that matter below are feet, points, stems and bowls.
- **Test of a rule.** Apply it to the outlines of other fonts and compare with where they put the mark (`place` and `misses` in `anchor_rules_sheet.py`). This is better evidence than comparing offsets, since each font draws its letters differently. The middle of the letter is the rule to beat.
- **Open:** `tex/anchor_rules_sheet.pdf`.

An older design, never implemented, shifted X by a fixed share of the letter's width set by tags (`has_left_weight`, `has_right_weight`, `is_symmetric`, `has_overhang_right`). The extractor still computes the tags; nothing reads them.

## Small capitals (2026-12-24, stage 9g)

- **Y above: 645**, the x-height's reference, in every style (clearance 183 over the small-cap height, 462). Not a scaled capital reference: the designer's 56 accented small capitals have the ordinary accents, not the flat ones, at the lowercase height. The anchor heights they imply have a median of 648 (regular, italic), 654 and 652 (semibold, semibold italic). The designer's own anchors were at 685 in regular and 645 in semibold.
- **Y below**: the capital's distance under the letter: -110; J and Q lower, by their own depth.
- **X**: the capital's final anchor at the same fraction of the letter's de-slanted width, `x = x0' + (X + K - Y tan θ - x0) / w * w' + Y' tan θ - K`. Against the designer's drawn accents: median difference 3 (regular), -10 (italic), -2 (semibold), -14 (semibold italic); median absolute difference 7, 12, 15, 22.
- **Raised after a small capital**: a mark whose foot would stand below 505 is raised so that it stands at 509, the designer's height for most accents: double acute 32-40, double grave about 28, hook 21, caron 7 in regular and italic and 11 in the semibold styles, circumflex 7 in regular, none in italic, 13 and 11 in the semibold styles, acute 5 in the semibold styles. The breve takes the designer's own height on ğ ă (13, 13, 29, 29 since U+0306 was raised on 2026-12-30).
- A second mark follows stage 9d. On ơ the above mark stands 35 (semibold styles 40) further left, on ư 20, clear of the horn: the tilde of ỡ keeps 21-28 from it (the designer's least distance is 19).
