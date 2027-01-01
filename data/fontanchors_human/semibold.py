# Anchor data

anchors = {

    "bases": {
        0x0280: { # ʀ
            0: (223, 645),  # above: 12 left of the letter's middle, as the other styles (12, 15, 11); the candidate is on it (tex/curated_check_test_sheet.pdf, 2026-12-31)
        },
        0x00E6: {  # æ
            0: (368, 645),  # above: over the middle of the letter's top quarter, as regular's designer anchor and nearly the comparison fonts (tex/accent_final_test_sheet.pdf, 2026-12-30)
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
        0x0050: {  # P
            0: (291, 850),  # above: the centroid of the ink above y 330, as B; no designer anchor, and the candidate (278) takes in
                            # the open side; regular's designer anchor is on it, and the candidate within 5 in the italics
        },
        0x0056: {  # V: below at the vertex (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (312, -110),
        },
        0x0061: {  # a
            2: (235, -110),  # below: 20 left of the letter's middle, as the comparison fonts' roman a (medians 19 left); the tail widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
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
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (359, -110),
            # above: not curated since 2026-12-31, the candidate is the same
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (265, -110),
        },
        0x01B1: { # Upsilon
            0: (361, 850), # xm above
            2: (333, -110), # ymin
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
        },
        0x026E: { # ɮ: below ʒ's below anchor (193) + the shift of the ezh (+90), as regular (2026-11-07)
            2: (283, -319),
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
    },
}
