# Anchor data

anchors = {

    "bases": {
        0x00E6: {  # æ
            0: (368, 645),  # above: over the middle of the letter's top quarter, as regular's designer anchor and nearly the comparison fonts (tex/accent_final_test_sheet.pdf, 2026-12-30)
        },
        0x0055: {  # U
            0: (351, 850),  # above: on the middle between the stems, as in the other styles; the candidate is 12 left of it (tex/accent_last_test_sheet.pdf, 2026-12-30)
        },
        0x0074: {  # t
            2: (180, -110),  # below: 12 right of the letter's middle, nearer the foot, as the comparison fonts (medians 17 and 11 right) (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x0067: {  # g
            0: (249, 645),  # above: 14 left of the letter's middle, over the bowl, as the comparison fonts' roman g; the ear widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x0052: {  # R
            0: (288, 850),  # above: 32 left of the letter's middle, as regular's; the comparison fonts have 24 to 74 left (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x03B2: { # β: below at the baseline reference under the lower bowl's centre (ink x range, y 0-120, right of the stem), not the
                  # candidate's descender (-319) under the bbox midpoint: β̞ β̥ are the common combos, and narrow marks clear the stem
                  # here with o's clearance; diaeresis below still meets the stem in the roman styles (report, "Beta and below marks"; 2026-11-19)
            2: (338, -110),
        },
        # Dotted i letters: above as i (2026-11-08); marks that keep the dot (all marks on į ị, U+033F on ɨ) crowded it
        0x0268: { # ɨ
            0: (156, 837), # was (152, 818)
        },
        0x0042: { # B: no designer anchors. Above at the centroid of the ink above y 330 (2026-11-06),
                  # where regular's designer B, P, R sit (within 4); the bbox midpoint (300) ignores the
                  # narrower upper bowl. Only semibold needs curation (all styles checked by eye, 2026-12-01): the
                  # candidate is bad because it takes in the lower bowl, and the designer's anchors are good in
                  # regular (267), italic (447) and semibold italic (267); semibold has none
            0: (283, 850),
        },
        0x0044: { # D: no designer anchors. Below 27 left of the bbox midpoint (352), as regular's designer anchor, since the
                  # stem side is the heavier; the comparison fonts put it 10 to 46 left (tex/accent_shift_test_sheet.pdf, 2026-12-26)
            2: (325, -110),
            0: (325, 850),  # above: 27 left of the letter's middle, as below; the comparison fonts have 2 to 32 left (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x0046: {  # F: below at the middle of the foot, along the slant, as Brill, Noto Serif and STIX Two; under the middle of the
                   # letter the mark stands beside the foot, below the open side (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (162, -110),
        },
        0x0050: {  # P: below at the middle of the foot, as F
            2: (165, -110),
            0: (291, 850),  # above: the centroid of the ink above y 330, as B; no designer anchor, and the candidate (278) takes in
                            # the open side; regular's designer anchor is on it, and the candidate within 5 in the italics
        },
        0x0056: {  # V: below at the vertex (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (312, -110),
        },
        0x004C: { # L: above on the stem's axis (2026-11-07), where the designer centred the acute of Ĺ (8 left)
            0: (161, 850),
        },
        0x0061: {  # a
            2: (235, -110),  # below: 20 left of the letter's middle, as the comparison fonts' roman a (medians 19 left); the tail widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x0066: {  # f
            0: (268, 885),  # above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant; equals ḟ's dot (266); was (226, 885), the candidate (tex/f_anchor_test_sheet.pdf, 2026-12-03)
            2: (154, -110),  # below: on the stem's midline, as in the comparison fonts' roman f; was (226, -110), the candidate, 70 right of the stem (tex/f_anchor_test_sheet.pdf, 2026-12-03)
        },
        0x029d: { # ʝ j with crossed tail
            2: (72, -252),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; Y: its own, under the crossed tail; was (132, -252) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x025F: { # ɟ dotless j with stroke: below curated, not inherited from ȷ (stage 8's stem-midline shift does not follow the hook, and in the italics it lowered Y to clear a hook that descends deeper than ȷ's, as deep as f's)
            2: (88, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (76, -319), inherited (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0284: { # ʄ dotless j with stroke and hook
            2: (52, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (141, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0237: { # ȷ dotless j
            2: (58, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (78, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x006a: { # j
            2: (58, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (109, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0072: { # r: below under the stem, as r in the other styles; the designer's (212, -110) was 60 right of it (2026-11-07)
            2: (152, -110),
        },
        0x00A0: { # no-break space, base for a floating mark, width = 250
            0: (125, 645), # x-height aspect; x = W/2
            2: (125, -110),
        },
        0x00C6: { # Æ: above between the macron of Ǣ and the acute of Ǽ, which the designer's (510, 850) misses;
                  # below under the common stroke, not the candidate's midpoint (446)
            0: (555, 850),
            2: (510, -110),
        },
        0x0152: { # Œ: below under the stroke shared by O and E (389-512), where the designer's above anchor
                  # is too, not the candidate's midpoint (432) (2026-12-25)
            2: (450, -110),
        },
        0x0153: { # œ: below under the stroke shared by o and e (428), as the designer's above anchor,
                  # not the candidate's midpoint (402) (2026-12-25)
            2: (428, -110),
        },
        0x0071: { # q: below at the descender, on the stem's axis, as in regular and italic (2026-11-18); was the candidate
                  # (273, -319), the bbox midpoint, 117 left of the stem
            2: (390, -319),
        },
        0x014A: { # Ŋ: above and below on the counter's midline (inner stem edges 221 and 511), at the reference Y
                  # (2026-11-18); were the candidates (328, 850) and (328, -267), the bbox midpoint
            0: (366, 850),
            2: (366, -319),
        },
        0x014B: { # ŋ: above and below on the counter's midline (inner stem edges 208 and 360), at the reference Y
                  # (2026-11-18); were the candidates (248, 645) and (248, -281)
            0: (284, 645),
            2: (284, -319),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (454, 850),
            2: (359, -110),
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (358, 645),
            2: (265, -110),
        },
        0x018F: { # Schwa
            0: (331, 850), # centre of the top of the arc (was 353, bbox x mid, 22 right)
        },
        0x0192: { # f with hook (florin); no designer anchors, stem ~7 deg
            0: (336, 885),  # apex, as regular f: 10 left of the apex centre (346)
            2: (88, -255),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; Y: its own, where its shallower hook ends; was (104, -255) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x01A9: { # Esh
            0: (283, 850), # xm above
            2: (298, -110) # xm below
        },
        0x01B1: { # Upsilon
            0: (361, 850), # xm above
            2: (333, -110), # ymin
        },
        0x01B2: { # V hook
            0: (369, 850), # xm above
            2: (324, -110) # ymin
        },
        0x01B5: { # Z stroke
            0: (316, 850), # Z
            2: (316, -110) # Z
        },
        0x0188: { # ƈ c with hook: c's halfway rule on ƈ without its hook, over the bowl; the hook turns away from the
                  # marks, so Y is the x-height reference (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (242, 645),
        },
        0x025D: { # ɝ reversed open e with hook: above, ɜ's X (over the bowl, not the hook), as ɚ; Y just clears the hook,
                  # which stands over the axis: the common above marks keep o's gap (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (217, 731),
        },
        0x01B4: { # ƴ y with hook: above, y's X at the x-height reference, as in the other styles; the hook turns away from
                  # the marks, which keep o's gap (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (265, 645),
        },
        0x025A: { # ɚ schwa with hook
            0: (226, 645),  # above over the bowl: the centre of ɚ without its hook, which turns away from the marks (tex/hook_decisions_sheet.pdf, 2026-12-28)
            2: (199, -110),  # below under the lowest point of the bowl, as ə (2026-11-07)
        },
        0x025C: { # ɜ reversed open e
            2: (204, -110),  # below under the lowest point of the bowl, as ə (2026-11-07)
        },
        0x026E: { # ɮ: below ʒ's below anchor (193) + the shift of the ezh (+90), as regular (2026-11-07)
            2: (283, -319),
        },
        0x0270: { # ɰ turned m with long leg: under the middle stem (2026-11-06); width differs from ɯ, so not derived.
                   # X = middle-stem centre; Y = ɯ's candidate (same arches); no below mark collides except U+0347
            2: (390, -125),
        },
        0x0276: { # ɶ: above over the stroke shared by the o and the E, regular's method (2026-11-07)
            0: (338, 645),
            2: (338, -110),  # below under the stroke shared with the E, as regular (2026-11-07)
        },
        0x0279: { # ɹ: above over the stem top, regular's method (2026-11-07)
            0: (205, 645),
        },
        0x027A: { # ɺ: above over the stem at the ascender reference, as regular (2026-11-07)
            0: (271, 885),
        },
        0x027C: { # ɼ r with long leg: below on the stem's axis, at the descender reference
            2: (141, -319),
        },
        0x027E: { # ɾ: below under the stem, as r (2026-11-07)
            2: (138, -110),
        },
        0x0280: { # ʀ: above as R: R's patched offset from the centre of its upper ink, scaled by the widths, regular's method (2026-11-07)
            0: (241, 645),
        },
        0x0283: { # ʃ: below under the stem, at the descender reference (2026-11-07)
            2: (141, -319),
        },
        0x028C: { # ʌ: below centre of the gap between the feet, as regular (2026-11-07)
            2: (209, -110),
        },
        0x028E: { # ʎ turned y: X at the centre of the turned V: midpoint of the feet's outer edges at the baseline (across the slant), carried at the slant to the anchor's height (2026-11-21; above was 230, below the candidate 243)
            0: (243, 885),  # ascender reference
            2: (243, -110),
        },
        0x0293: { # ʓ: above as ʒ's above anchor, at ʒ's Y; the tops match within a few units, regular's method (2026-11-07)
            0: (231, 645),
            2: (236, -415),  # below: ymin -328 minus the descender clearance (87), no overshoot correction (the curl is sharp); X the candidate's (ʒ matches 32-49%) (2026-11-07)
        },
        0x029F: { # ʟ: above over the stem, as L, regular's method (2026-11-07)
            0: (148, 645),
        },
    },

    "marks": {
        0x0302: { # circumflex
            0: (-128, 696),  # 2026-12-30: at the height of the drawn circumflex (tex/accent_level_test_sheet.pdf), 4 higher; was 700
        },
        0x0326: { # comma below
            2: (-235, -81),  # 20 left of the designer's place in every style, where the comparison fonts have the comma of ș ț (tex/accent_last_test_sheet.pdf, 2026-12-30); its top at -54 in every style, as on the letters drawn with a comma (TOP in data/precomposed_redraw.py; tex/accent_heights_test_sheet.pdf, 2026-12-30)
        },
        0x032E: { # breve below
            2: (-240, -104), # 2026-11-12: mark-zone consistency across styles: breve below down 6, to +1 like the other styles
        },
        0x0308: { # diaeresis
            0: (-186, 647),  # 2026-12-30: at the height of the drawn diaeresis, one per style (tex/diaeresis_test_sheet.pdf); X on the mark's axis. This takes back 3 of the 9 it was raised on 2026-11-12
        },
        0x0324: { # diaeresis below
            2: (-218, -99), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: 2026-11-12: mark-zone consistency across styles: diaeresis below at +28, as the dot below (ṳ, its only precomposed letter, is unusually tight)
        },
        0x0323: { # dot below
            2: (-216, -104), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: 2026-11-12: mark-zone consistency across styles: dot below at +28 relative to the style's below marks, as the diaeresis below (the precomposed dots below are loose in regular, tight in the other styles)
        },
        # Above marks moved vertically by Delta y (2026-11-09): the median offset, composed (base + CGJ + mark)
        # minus the designer's precomposed glyphs, on x-height bases, where it is the same (within a few units)
        # on every base. A positive Delta y raises the anchor by that much, so the mark sits that much lower.
        # X then unchanged (k was within 10 of the mark-axis rule, k = K; since 2026-11-12 the rule has no threshold and X is on the axis); in the slanted styles X moves by Delta y tan theta.
        0x0303: { # tilde
            0: (-136, 693), # 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -133; was (-133, 679); Delta y +14 (ã ẽ ĩ ñ õ ũ ṽ ỹ, all +14)
        },
        0x0304: { # macron
            0: (-200, 613), # 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -205; was (-205, 625); Delta y -12 (ā ē ī ō ū ȳ ḡ, all -12)
        },
        0x0307: { # dot above
            0: (-168, 658), # 2026-12-29: the dot's foot level with i's, as on the precomposed letters (tex/dot_reconcile_test_sheet.pdf), instead of the same clearance in every style; was (-168, 661); 2026-11-12: mark-zone consistency across styles: dot above at +30 relative to the style's above marks (the precomposed dots are loose in regular, tight in the other styles); was (-168, 678); 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -169; was (-169, 699); Delta y -21 (ċ ė ġ ż ȧ ȯ ṁ ṅ …, -20 to -23)
        },
        0x030B: { # double acute
            0: (-204, 725), # 2026-12-30: at the height of the drawn ő ű (tex/accent_level_test_sheet.pdf), 8 higher; was 733. 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -197 (the designer's)
        },
        0x030F: { # double grave
            0: (-106, 744), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -127; was (-127, 758); Delta y -14 (ȁ ȅ ȍ ȑ ȕ, -7 to -15; ȉ -41) (2026-12-03)
        },
        0x0309: { # hook above
            0: (-162, 769), # 2026-12-30: at the height of the drawn hook (tex/accent_level_test_sheet.pdf), 4 lower, in every style; was 765. 2026-12-01: 13 higher on the page, as in the other styles (492-661 on o) and 4 above the precomposed letters as there; was (-162, 778), from the top_punkt merge (682 + 96), which put it 9 below the precomposed letters
        },

        # Half rings above (2026-11-08): the designer's anchors were class 1 (top_punkt, y 547, 549), raised 96 by
        # stage 1, so they sat 156-158 above the mark's bottom against regular's 126-136, and the marks landed
        # 20-32 low (40-53 above the letter). Now regular's anchor-to-outline offsets (from the outline's centre
        # and bottom), so they land as in regular.
        0x0351: { # left half ring above
            0: (90, 623), # was (100, 643)
        },
        0x0357: { # right half ring above
            0: (82, 613), # was (100, 645)
        },
        # Tall below marks (2026-11-08): anchor moved up so that the mark rises at most 62 above it,
        # as U+0329 and U+0348; they overlapped descenders at -319 and crowded baseline letters
        # (report, "Mark anchor model", stage 7). x unchanged.
        0x0318: { # left tack below
            2: (-249, -118), # was (-224, -148); x centred on the outline, as regular (2026-11-11)
        },
        0x0319: { # right tack below
            2: (-249, -118), # was (-285, -147); x centred on the outline, as regular (2026-11-11)
        },
        # Up and down tack below (2026-11-11): the boxes level, both tops 62 above the anchor
        # (48 below the baseline on x-height letters), as the left and right tacks and the
        # vertical line below; other fonts level the two boxes. X unchanged.
        0x031D: { # up tack below
            2: (-249, -129), # was (-249, -143)
        },
        0x031E: { # down tack below
            2: (-247, -128), # was (-247, -106)
        },
        0x031C: { # left half ring below
            2: (-216, -114), # was (-216, -146)
        },
        0x031F: { # plus sign below
            2: (-251, -116), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -249; was (-249, -146)
        },
        0x0339: { # right half ring below
            2: (-216, -114), # was (-216, -146)
        },
        0x0325: { # ring below
            2: (-216, -96), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -218; was (-218, -116)
        },
        0x034E: { # upwards arrow below
            2: (-228, -90), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -227; was (-227, -110)
        },
        0x0300: { # grave
            0: (-127, 683), # designer (-127, 713); y as acute. x was -156 with no reason (2026-11-06):
                            # -127 is on the mark-axis model, precomposed 37 -> 10 (7 glyphs)
        },
        0x0301: { # acute
            0: (-180, 683), # was (-180, 713)
        },
        # Grave and acute tone marks, added by stage 3 at y 713, 30 below the curated grave and acute;
        # given their anchors, as in regular, where the tone marks share the grave's and acute's (2026-11-11)
        0x0340: { # grave tone mark
            0: (-127, 683), # was (-127, 713)
        },
        0x0341: { # acute tone mark
            0: (-180, 683), # was (-180, 713)
        },
        0x0306: { # breve
            0: (-149, 674),  # 2026-12-30: at the height of the designer's ă ĕ ğ ŏ ŭ, which is even in every style (within 3); it stood 10 lower on ă. X on the mark's axis
        },
        0x030A: { # ring above
            0: (-170, 715), # was (-170, 742) after stage 1; height of the ring in ů
        },
        0x030D: { # vertical line above
            0: (-137, 688), # was (-137, 719), as U+030E; same as the other styles
        },
        # Mark-axis snap (2026-11-06): X = C + d, d = regular's offset from the axis;
        # checked against the precomposed glyphs (median distance, before -> after).
        0x0311: { # inverted breve
            0: (-220, 645), # 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -217; was (-205, 645); precomposed 11 -> 4 (5 glyphs)
        },
        0x0330: { # tilde below
            2: (-192, -70), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -200; was (-213, -70); precomposed 13 -> 4 (6 glyphs)
        },
        # Koronis (2026-11-11): the designer's uni0343 is a reference to the horn uni031B, moved
        # up, and had no mark anchor, so it attached to nothing. Placed as regular's and italic's
        # U+0313 (= U+0343): anchor 135 above the outline's bottom and 21.2 left of its ink
        # centroid. The outline is left as it is (to-do: audit referenced commas and horns).
        0x0343: { # Greek koronis
            0: (-92, 539), # was none
        },
    },
    "marks_by_name": {
        "hookabovecomb.cap": { # 2026-12-30: the hook's foot at 690 on capitals, as on the precomposed ones (tex/horn_caron_test_sheet.pdf): 24 above stage 4's, along the slant
            0: (-166, 792),
        },
        "dotaccent.cap": { # 2026-12-27: the dot's foot at 712 on capitals, as on the precomposed ones (tex/dot_above_test_sheet.pdf): 24 above stage 4's, along the slant
            0: (147, 836),
        },
    },
    "bases_by_name": {
        "uni027F.desc": {  # ɿ with descender, U+E27F, added in stage 2 (2026-11-09): below under the stem's centre
                            # (stem 172-290) at the descender reference, as q; above is inherited from ɿ in stage 8
            2: (231, -319),
        },
    },
}
