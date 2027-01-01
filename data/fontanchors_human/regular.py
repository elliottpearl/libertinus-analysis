# Anchor data, set by human operator
"""
anchor class index 0 above
    superscript capitals from compute_baseanchor0()

anchor class index 1 above-right

anchor class index 2 below

anchor class index 3 above-right (left-angle)
    superscript capitals
        test 2 values computed with compute_baseanchor3(), clearance 0/80. Rejected.
        test 3 values computed with compute_baseanchor3(), clearance -20/70. Accepted.

TODO: delete any human anchor for AE, Ezh and any letter whose only expected combinations are precomposed.        
"""

anchors = {

    "bases": {
        0x0067: {  # g
            0: (242, 645),  # above: 14 left of the letter's middle, over the bowl, as the comparison fonts' roman g; the ear widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x0061: {  # a
            2: (226, -110),  # below: 20 left of the letter's middle, as the comparison fonts' roman a (medians 19 left); the tail widens the letter to the right (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x03B2: { # β: below at the baseline reference under the lower bowl's centre (ink x range, y 0-120, right of the stem), not the
                  # candidate's descender (-319) under the bbox midpoint: β̞ β̥ are the common combos, and narrow marks clear the stem
                  # here with o's clearance; diaeresis below still meets the stem in the roman styles (report, "Beta and below marks"; 2026-11-19)
            2: (305, -110),
        },
        0x0041: {  # A
            0: (361, 850),  # above the centre of the cut apex (x 334..389); the designer's 354 is left of it, the candidate 346 further left.
                            # Only regular needs curation: its apex is cut at an angle; the others' is symmetric, and the
                            # candidate is on it (within 6; tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (339, -110), # centre between the serif feet, 115.5 and 562.5; Ạ has 338; the designer's 308 is left of it
        },
        0x0057: {  # W: below at the middle between the two vertices, along the slant (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (460, -110),
        },
        0x0052: {  # R
            2: (276, -110),  # 25 left of the middle of the feet, as the comparison fonts' roman R (20 to 48 left, but Noto Serif 2) and our
                             # semibold's (28 left); the candidate is at the middle (tex/feet_below_test_sheet.pdf, 2026-12-27)
        },
        0x0074: {  # t
            0: (139, 769),  # apex center; ascender clearance
            2: (175, -110),  # below: 12 right of the letter's middle, nearer the foot, as the comparison fonts (medians 17 and 11 right) (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x00C6: { # Æ: above between the macron of Ǣ and the acute of Ǽ, which the designer's (480, 850) misses
            0: (555, 850),
            2: (471, -110),  # 2026-12-25: under the stroke shared by A and E (429-513), as in every style; the
                             # designer's (549, -107) is 78 right of it
        },
        0x0152: { # Œ: below under the stroke shared by O and E (418-503), where the designer's above anchor
                  # is too, not the candidate's midpoint (436) (2026-12-25)
            2: (460, -110),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (381, -110),
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (295, -110),
        },
        0x0153: {  # œ oe ligature
            2: (408, -110),  # under the stroke shared by o and e
        },
        0x023F: {  # ȿ s-swash-tail
            2: (196, -283),  # ymin + meanline anchor
        },
        0x0188: { # ƈ c with hook: c's halfway rule on ƈ without its hook, over the bowl; the hook turns away from the
                  # marks, so Y is the x-height reference (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (233, 645),
        },
        0x025D: { # ɝ reversed open e with hook: above, ɜ's X (over the bowl, not the hook), as ɚ; Y just clears the hook,
                  # which stands over the axis: the common above marks keep o's gap (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (194, 798),
        },
        0x025A: { # ɚ schwa with hook
            0: (212, 645),  # above over the bowl: the centre of ɚ without its hook, which turns away from the marks (tex/hook_decisions_sheet.pdf, 2026-12-28)
        },
        0x026E: {  # ɮ lezh
            2: (275, -319),  # below ezh anchor
        },
        0x0276: {  # ɶ OE ligature
            0: (361, 645),  # center of lig band
            2: (361, -110),
        },
        0x0280: { # ʀ: above as R's: R's (269, 850) is 3 left of the centre of its upper ink (y > 330); ʀ's centre (y > 215) is 228,
                  # and 3 scaled by the widths (473/587) is 2 (2026-11-07; the designer's was a's (209, 645))
            0: (226, 645),
        },
        0x0297: { # ʗ: above as c's (242, 645), whose top it shares, plus the shift of the top (+10, crossings at y 300-400)
                  # (2026-11-07; the designer's was a's (209, 645)). Only in regular: the other styles drew ʗ's top wider than c's
            0: (252, 645),
        },
    },

    "marks": {
        0x0303: { # tilde
            0: (-149, 693),  # 2026-12-30: at the height of the drawn tilde (tex/accent_level_test_sheet.pdf), 4 higher; was 697
        },
        0x0309: { # hook above
            0: (-160, 769),  # 2026-12-30: at the height of the drawn hook (tex/accent_level_test_sheet.pdf), 4 lower, in every style; was 765
        },
        0x0308: { # diaeresis
            0: (-210, 643),  # 2026-12-30: at the height of the drawn diaeresis, one per style (tex/diaeresis_test_sheet.pdf); X on the mark's axis
        },
        0x0306: { # breve
            0: (-161, 674),  # 2026-12-30: at the height of the designer's ă ĕ ğ ŏ ŭ, which is even in every style (within 3); it stood 7 lower on ă. X on the mark's axis
        },
        0x030A: { # ring above
            0: (-182, 713),  # 2026-12-30: its foot at 500, one height in every style and on å ů ẘ ẙ (tex/ring_height_test_sheet.pdf); X on the mark's axis
        },
        0x0326: { # comma below
            2: (-235, -97),  # 20 left of the designer's place in every style, where the comparison fonts have the comma of ș ț (tex/accent_last_test_sheet.pdf, 2026-12-30); its top at -54 in every style, as on the letters drawn with a comma (TOP in data/precomposed_redraw.py; tex/accent_heights_test_sheet.pdf, 2026-12-30)
        },
        0x0324: { # diaeresis below
            2: (-218, -146), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: X -217 -> -218 on 2026-11-21, to stay on the axis of the new outline (U+0308's, stage 2); 2026-11-12: mark-zone consistency across styles: diaeresis below at +28, as the dot below (ṳ, its only precomposed letter, is unusually tight)
        },
        0x0323: { # dot below
            2: (-216, -146), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: 2026-11-12: mark-zone consistency across styles: dot below at +28 relative to the style's below marks, as the diaeresis below (the precomposed dots below are loose in regular, tight in the other styles)
        },
        # Above marks moved vertically by Delta y (2026-11-09): the median offset, composed (base + CGJ + mark)
        # minus the designer's precomposed glyphs, on x-height bases, where it is the same (within a few units)
        # on every base. A positive Delta y raises the anchor by that much, so the mark sits that much lower.
        # X then unchanged (k was within 10 of the mark-axis rule, k = K; since 2026-11-12 the rule has no threshold and X is on the axis); in the slanted styles X moves by Delta y tan theta.
        0x0304: { # macron
            0: (-212, 662), # 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -209; was (-209, 644); Delta y +18 (ā ē ī ō ū ȳ ḡ, all +18)
        },
        0x0307: { # dot above
            0: (-180, 622), # 2026-12-29: the dot's foot level with i's, as on the precomposed letters (tex/dot_reconcile_test_sheet.pdf), instead of the same clearance in every style; was (-180, 636); 2026-11-12: mark-zone consistency across styles: dot above at +30 relative to the style's above marks (the precomposed dots are loose in regular, tight in the other styles); was (-180, 622); was (-180, 667); Delta y -45 (ċ ė ġ ż ȧ ȯ ṁ ṅ ṗ ṙ ṡ ẇ ẋ ẏ, -44 to -46)
        },
        0x030B: { # double acute
            0: (-216, 725), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -219; was (-219, 714); Delta y +11 (ő ű)
        },
        0x030F: { # double grave
            0: (-121, 744), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -140; was (-140, 758); Delta y -14 (ȁ ȅ ȍ ȑ ȕ, -7 to -15; ȉ -41) (2026-12-03)
        },

        # Tall below marks (2026-11-08): anchor moved up so that the mark rises at most 62 above it,
        # as U+0329 and U+0348; they overlapped descenders at -319 and crowded baseline letters
        # (report, "Mark anchor model", stage 7). x unchanged.
        0x0318: { # left tack below
            2: (-249, -118), # was (-249, -146)
        },
        0x0319: { # right tack below
            2: (-249, -117), # was (-249, -146)
        },
        # Up and down tack below (2026-11-11): the boxes level, both tops 62 above the anchor
        # (48 below the baseline on x-height letters), as the left and right tacks and the
        # vertical line below; other fonts level the two boxes. X unchanged.
        0x031D: { # up tack below
            2: (-249, -128), # was (-249, -143)
        },
        0x031E: { # down tack below
            2: (-247, -128), # was (-247, -106)
        },
        0x031C: { # left half ring below
            2: (-216, -114), # was (-216, -146)
        },
        0x031F: { # plus sign below
            2: (-252, -115), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -249; was (-249, -145)
        },
        0x0339: { # right half ring below
            2: (-216, -114), # was (-216, -146)
        },
        0x0325: { # ring below
            2: (-217, -94), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -218; was (-218, -116); the precomposed Ḁ ḁ put the ring here (within 2)
        },
        0x034E: { # upwards arrow below
            2: (-228, -90), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -227; was (-227, -110)
        },
    },

    "marks_by_name": {
        "dieresis.cap": { # 2026-12-30: at the height of the drawn diaeresis, one per style (tex/diaeresis_test_sheet.pdf); X on the mark's axis
            0: (-238, 849),
        },
        "hookabovecomb.cap": { # 2026-12-30: the hook's foot at 690 on capitals, as on the precomposed ones (tex/horn_caron_test_sheet.pdf): 24 above stage 4's, along the slant
            0: (-166, 792),
        },
        "dotaccent.cap": { # 2026-12-27: the dot's foot at 712 on capitals, as on the precomposed ones (tex/dot_above_test_sheet.pdf): 10 above stage 4's, along the slant
            0: (146, 726),
        },
    },
    "bases_by_name": {
    },
}
