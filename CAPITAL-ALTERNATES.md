# Capital alternates and capital anchors: detail and history

The report's "Capital alternates" section says briefly how the patch changes the capital forms of the above marks (`grave.cap`, `acute.cap`, …) and the above anchors of the capitals, and what the grids show. This file has the detail, moved out of the report on 2026-11-16. Code: `src/libertinus_analysis/font_patching_capmarks.py` (stage 4), `font_patching_addmarks.py` (stage 3), `font_patching_normalizeanchors.py` (stage 5); `data/fea/{style}/ccmp.fea` (stage 10).

## Which marks have a capital form

In the original fonts, `ccmp` substitutes only four capital alternates, for the grave, acute, circumflex and breve, although the designer also drew the caron, double acute, double grave, inverted breve, dieresis and hook above (and, in regular and semibold, the dot above).

The patched fonts substitute twelve, after every capital listed in `@capitals` of `data/fea/{style}/ccmp.fea` (stage 10): grave, acute, circumflex, tilde, breve, dot above, dieresis, hook above, double acute, caron, double grave and inverted breve.

Stage 3 adds the two forms that were missing:
- `dotaccent.cap` in italic and semibold italic: the dot of the precomposed İ U+0130;
- `tildecomb.cap` in every style (2026-11-08): the tilde of the precomposed tilded capitals (`tildecomb` itself, except in semibold italic, where the precomposed capitals use a taller tilde, that of Ã U+00C3).

The other above marks have no capital form and attach with their own anchors. The ring above U+030A has none by decision: the precomposed Å U+00C5 sets the ring on the apex, and the combining ring keeps its clearance; nor do the vertical lines above U+030D and U+033E.

`@capitals` lists A–Z, Æ, Œ, Ð, Ø, Đ, Ħ, Ł, the IPA and African capitals, the Greek and Cyrillic capitals, and the 59 precomposed capitals with a cedilla, ogonek, horn or below mark that stage 9 gives an above anchor (Ç Ą Ę Į Ų Ư Ḍ Ẹ Ọ …; added 2026-11-08, so that, e.g., Lithuanian Ą́ and Yoruba Ẹ́ take the capital acute like Á and É).

## After capitals that already have an above mark (2026-12-24)

A second above mark on a precomposed capital (Č̓, Ä́) takes its capital form too, except the hook above (`@accented_capitals` in `ccmp.fea`; since 2026-12-27 also on a precomposed lowercase letter with an ascender, ĥ́ ḱ̃, `@accented_ascenders`; since later on 2026-12-24 the same holds for a second or third mark on any letter that gives the first one its capital form, also after a mark without one: Ɔ̄́ had kept the ordinary acute, and Ɔ̃̉ had taken the flat hook), at the anchors of stage 9a (`ANCHOR-HEURISTICS.md`, "A second above mark"; `tex/stacking_anchors_sheet.pdf`).

## After letters with an ascender (2026-12-19)

Ten of the twelve alternates, and on some letters the dot above, are also substituted after the lowercase letters listed in `@ascenders` of `data/fea/{style}/ccmp.fea` (lookup `ccmp_capital_forms`): b d f h k l ß þ ð, the long s, the barred, hooked and tailed letters built on them, the tall IPA letters (ʃ ʄ ʆ ɧ ɮ ɺ ɸ β θ …; not ɠ ʠ since 2026-12-28, when their anchor was lowered to just clear the hook: there the ordinary accents stand below the ascenders' line, and the capital forms would come within 14–16 of the hook in semibold italic) and the precomposed letters with a mark below (ḅ ḍ ḥ ḳ ḷ ẖ …). They are the letters whose above anchor is at the ascender reference (885; 890 in the italics) or a little above it. `BASE_ASCENDER` in `ipa_unicode.py` mirrors the list for the report's grid.

- **Why.** The ordinary accent on an ascender rises to about 900 and stands above the line of the capitals' accents. The designer used `acute.cap` on ĺ in every style and `circumflex.cap` on ĥ in all but regular. Brill and STIX Two substitute capital forms after the same kinds of letters, Pagella after b d h k l; Gentium Plus, Junicode and Noto Serif do not. None does it after i j p t ŧ.
- **Gaps.** From the box of h to the mark, the acute goes from 46–58 to 35–40, the circumflex from 34–49 to 27–33, the caron from 40–49 to 34–39, the tilde from 56–69 to 23–40. Measured between the outlines, no letter and mark comes closer than 17 (regular ƥ, double grave); on O the same marks come within 26–31. The alternates lower the accents; they do not add clearance. Over the derived letters with an ascender the median gap shrinks for nearly every mark (regular acute 68 → 55, tilde 62 → 33). The exception is the double acute, the tightest ordinary mark, which gains in most letters (semibold 15 → 28).
- **Dot above, on some letters** (2026-12-20). `dotaccent.cap` is substituted only after the letters of `@ascenders_dot`: f l ß ð đ ħ ſ ƀ ɓ ƙ ƥ ƭ ɦ ɫ ɬ ɮ ʃ β θ …. The others (b d h k þ ɗ ⱨ ⱪ ȡ ɖ, and ḅ ḍ ḥ …) have a dot anchor in the dot lookup (stage 9b), which sets U+0307 beside the ascender at ȧ's height and does not know `dotaccent.cap`; there the ordinary dot stays. **A letter added to `DOT_ABOVE` in `data/dot_letters.py` must leave `@ascenders_dot` in the four `ccmp.fea` files**, else its dot jumps above the ascender. Composed f + dot is now near the designer's ḟ; bottom of the dot, ḟ / ordinary / capital form: regular 755 / 773 / 737, italic 736 / 778 / 740, semibold 723 / 767 / 723, semibold italic 725 / 773 / 730.
- **Not the hook above.** Its capital form would come within 3–8 of the ascender.
- **Not ʔ ʕ ʖ ʡ ʢ**, whose above anchor is at the capital reference: undecided, as for `@capitals`. Not i j t ŧ (lower anchors).
- A mark below between the letter and the accent (l̩̂) does not block the substitution.
- The precomposed letters are not affected; with them, ĺ differs from composed l + `acute.cap` by at most 13 units. The designer's ḱ ǩ ȟ ḧ and regular ĥ had their accents beside the ascender; since 2026-12-26 the patch redraws them, and ĥ in the other styles for consistency, to match the composed letters (stage 9-, `font_patching_accents.py`).

## Mark anchors of the capital alternates (stage 4)

The mark anchor of each capital alternate is set from the designer's precomposed capitals A–Z. The mark's outline is found in each precomposed glyph that is a capital plus that mark, which gives how far the designer moved it there.

- Y is the capital anchor reference (850) less the median height by which the mark is raised in the precomposed glyphs.
- X of a symmetric mark is the centre of its outline on its own axis, X = C + Y tan θ − K.
- X of the asymmetric accents puts the middle of the ink at one distance from the letter's anchor in every style (2026-12-29): acute 12, grave −31, double acute 40, double grave −40; minus is left. Reasons: `ANCHOR-MODEL-HISTORY.md`, "Stage 4: capital forms".
- K is 150 in semibold italic and 0 elsewhere.

The heights are fitted to the designer's precomposed capitals, as a choice for continuity (2026-12-29). Until that day the X of the asymmetric accents was too, by a median per style. Test sheet: `tex/cap_accent_offset_test_sheet.pdf`.

The precomposed placement is reproduced exactly where a capital's above anchor is on its candidate; where it is not, the composed mark is displaced by the same amount. Human-curated anchors (stage 7) overrule stage 4.

### Double-accented capitals (2026-12-24)

Ṓ Ḗ Ṍ Ǘ and 15 others are split into Ō + acute etc. (`ccmp_split_capitals`), so their second mark is a capital alternate, stacked by stage 9a; Ṥ Ṧ and the Vietnamese capitals are not (`ANCHOR-MODEL-HISTORY.md`; `tex/capital_stacks_test_sheet.pdf`).

### Composed against precomposed

Each composed capital (base, capital alternate, anchors) compared with the designer's precomposed glyph, over the capitals that have one. Vertically every capital alternate matches: the median difference is 0 in every style, and no single capital differs by more than 12. (Ỏ U+1ECE did: the designer's hook was 24 units higher than the composed one in all styles but semibold italic. Since 2026-12-27 the patch has the hook of Ỏ, and of semibold italic's other capitals, at the height of the composed one; stage 9-, `tex/hook_above_test_sheet.pdf`. Since 2026-12-30 both are 24 higher, foot at 690: `tex/horn_caron_test_sheet.pdf`.)

**These figures are of November 2026**, before the four asymmetric accents were given one distance in every style (2026-12-29), before the anchors of O C G Q, W F P A and others changed and before stage 9- moved the accents of many precomposed capitals (I, A, W, P F, every dot above, 2026-12-27 and 2026-12-29). They show how stage 4 was fitted, not the present patch, whose differences per letter and accent are in `tex/precomposed_redraw_sheet.pdf`.

The numbers are the median horizontal distance; n is the number of precomposed capitals, and * marks a curated anchor.

| mark | n | regular | italic | semibold | semibold italic |
|---|---|---|---|---|---|
| grave | 8 | 17 | 30* | 4 | 10 |
| acute | 17 | 9 | 14* | 16 | 28 |
| circumflex | 12–13 | 4 | 9* | 14 | 16 |
| tilde | 7–8 | 5 | 10 | 10 | 25 |
| breve | 6 | 2 | 6* | 10 | 10 |
| dot above | 20 | 9 | 13 | 10 | 15 |
| dieresis | 7 | 2 | 6 | 8 | 8 |
| hook above | 6 | 4 | 12 | 12 | 16 |
| double acute | 2 | 0 | 2* | 18 | 6 |
| caron | 12–15 | 7 | 6* | 16 | 11 |
| double grave | 6 | 12 | 4* | 15 | 15 |
| inverted breve | 6 | 2 | 10* | 12 | 9 |

### Notes by style

What these notes say of the X of the acute, grave, double acute and double grave, and of italic's circumflex, breve, caron and inverted breve, is the record of how they were fitted until 2026-12-29; stage 4 sets them in every style now, and none is curated.

- **Every style.** `dotaccent.cap` is curated since 2026-12-27 (below, "Dot above").
- **Regular.** The others are scripted (2026-11-08). The curated grave (−175, 723) was removed in favour of stage 4's (−162, 724), as in semibold italic: the median distance from the precomposed graves goes from 18 to 17 units, and the median offset from 18 units right to 6, since the graves vary letter by letter.
- **Italic.** Eight curated anchors (2026-11-07) overrule stage 4: grave −6 (stage 4: 17), acute −50 (−37), circumflex 15 (24), breve −14 (−1), caron −32 (−29), double acute −109 (−103), double grave −40 (−34), inverted breve −12 (−2). Each is fitted so that the accent lands, as a median over the capitals, where the designer drew it in the precomposed glyphs, with the capitals' actual above anchors (so the signed median is 0). The dieresis, hook above and tilde are scripted.
- **Semibold.** `dieresis.cap` was curated from 2026-11-12 to 2026-12-30; it is scripted again, like the others except the dot and the hook above. The designer's capital above anchors were near 805, with the capital alternates drawn to compensate; stage 5 moves the capitals to 850, the reference stage 4 computes from.
- **Semibold italic.** The acute was curated again on 2026-12-24 at (−226, 723), 31 right of stage 4's: with the final capital anchors stage 4's landed a median 31 left of the designer's acutes (7, −2 and 4 in semibold, italic and regular) and leaned 19 left of the axis; now the median is 0 and the lean 12 right, as in semibold. The median distance goes from 31 to 22 (E Y S W better, I M N O worse); l + acute goes from 3 left of ĺ to 28 right. `tex/acute_cap_test_sheet.pdf` is the approved proposal. `hookabovecomb.cap` is curated since 2026-12-17, 32 lower than the designer's capitals had it, as in the other styles. The rest is as decided on 2026-11-08, when all were scripted. The acute, grave, double acute and double grave had been curated on 2026-11-06 at the mark-axis position, X = C + Y tan θ + d − K with d from regular (−236, −194, −282, −214, against stage 4's −195, −168, −243, −167). Those reproduced the precomposed capitals only on the designer's capital anchors, which are left of the candidates (median k 173 against K = 150), because the designer drew the precomposed accents on those anchors. Stage 4 is preferred because the precomposed glyphs are used wherever they exist, so a composed capital without one should match them; and since H I J K L N O U V Y Æ were moved on 2026-11-07, it is also closer to them. The larger distances of the acute (28) and tilde (25) come from capitals whose above anchors are off their candidates (A, B, D, Q, R, W, X; V, Y and E for the tilde), not from the mark anchors.

### Notes by mark

- The grave, acute and their doubles are placed by eye, letter by letter, in the precomposed glyphs, so the implied X varies by up to 190 units over the bases (most for the acute, because of L), and one anchor is a compromise.
- Tilde. Unicode has no precomposed G̃, which Guarani writes, so G + U+0303 is composed. With the combining tilde it sat 25 to 47 units higher than the tilde of the precomposed Ñ U+00D1, Ã U+00C3, Õ U+00D5 beside it; `tildecomb.cap` matches their height exactly. Gentium Plus does the same with its `tildecomb.LP`.
- Dot above. `dotaccent.cap` is new in italic and semibold italic; in regular, stage 4 raises its anchor by 50 units to match the precomposed dotted capitals. Since 2026-12-27 it is curated in every style, 10 to 24 higher than stage 4 has it, so that the dot's foot is at 712 on capitals; the precomposed capitals have the same height (`tex/dot_above_test_sheet.pdf`).
- Not used as evidence, because the mark outline differs in the precomposed glyph: Ÿ U+0178 and Ẅ U+1E84 (dieresis), Ľ U+013D (comma-style caron), Ũ U+0168 in semibold italic (tilde), and Ĵ U+0134 in semibold italic.

## Above and below anchors of A–Z

Who set each A–Z anchor in the patched fonts (from `data/anchor_provenance/{style}.json`, 2026-12-31; `LATIN-ANCHORS.md` has the current owner and reason per letter): designer = the designer's anchor, unchanged; normalized = the designer's, with Y snapped to a reference in stage 5; heuristic = the stage 6 candidate (the designer had none, or it was deleted in stage 1); curated = stage 7; stem = the stem-axis rule (stage 7b); peak = the peak rule (stage 7c, owner `rounded`).

| style | side | designer | normalized | heuristic | curated | stem | peak |
|---|---|---|---|---|---|---|---|
| regular | above | B D E H J L P R S U V X Y Z | | F K M N W | A | I T | C G O Q |
| | below | B D E H L M N S V X | | J K Z | A F P R W | I T Y | C G O Q U |
| italic | above | B F J R V | | A E K M N P U W X Y Z | D H L S | I T | C G O Q |
| | below | K M V | A B D R S X Z | H J L N W | E F P | I T Y | C G O Q U |
| semibold | above | | J V W X Y Z | A E F H I K M N S | B D L P R U | T | C G O Q |
| | below | H | R S Z | A B E I J K L M N W X | D F P V | T Y | C G O Q U |
| semibold italic | above | B D M R S Z | | A E F H J K N P V X Y | L U W | I T | C G O Q |
| | below | B D E H K M X Z | | A J L R S V W | F N P | I T Y | C G O Q U |

Every capital's above anchor is at the capital reference, 850: stage 5 moves the semibold capitals (the designer's were near 805) and any capital in another style within 795–835 (Ŋ Ƅ Ƣ Ɋ Ћ Ỻ Ⱪ Ⱬ), and semibold's curated capitals are written at 850. The capitals beyond A–Z in the grids get their anchors the same ways, or inherit them: derived capitals (Ð Ø Đ Ħ Ł …) in stage 8 (`DERIVED-LETTERS.md`), precomposed capitals in stage 9.
