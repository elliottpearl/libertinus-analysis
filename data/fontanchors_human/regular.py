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
        # Dotted i letters: above as i (2026-11-08); marks that keep the dot (all marks on į ị, U+033F on ɨ) crowded it
        0x012F: { # į
            0: (142, 834), # was (132, 825)
        },
        0x1ECB: { # ị
            0: (142, 834), # was (132, 775)
        },
        0x0268: { # ɨ: above on the stem's axis, over the dot, as i (2026-11-10): ɨ is i moved 14 right (stage 8, 93%), so i's 142 + 14;
                  # the bar does not count. Was (142, 834), i's own, and the designer's (155, 795)
            0: (156, 834),
        },
        0x0041: {  # A
            0: (361, 850),  # above the centre of the cut apex (x 334..389); the designer's 354 is left of it, the candidate 346 further left.
                            # Only regular needs curation: its apex is cut at an angle; the others' is symmetric, and the
                            # candidate is on it (within 6; tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (339, -110), # centre between the serif feet, 115.5 and 562.5; Ạ has 338; the designer's 308 is left of it
        },
        0x0046: {  # F: below at the middle of the foot, along the slant, as Brill, Noto Serif and STIX Two; under the middle of the
                   # letter the mark stands beside the foot, below the open side (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (147, -110),
        },
        0x0050: {  # P: below at the middle of the foot, as F
            2: (154, -110),
        },
        0x0057: {  # W: below at the middle between the two vertices, along the slant (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (460, -110),
        },
        0x0052: {  # R
            2: (276, -110),  # 25 left of the middle of the feet, as the comparison fonts' roman R (20 to 48 left, but Noto Serif 2) and our
                             # semibold's (28 left); the candidate is at the middle (tex/feet_below_test_sheet.pdf, 2026-12-27)
        },
        0x0066: {  # f
            0: (255, 885),  # above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant; equals ḟ's dot (254); was (273, 885), the apex of the arch (tex/f_anchor_test_sheet.pdf, 2026-12-03)
            2: (136, -110),  # below: on the stem's midline, as in the comparison fonts' roman f (tex/f_anchor_test_sheet.pdf, 2026-12-03)
        },
        0x029d: { # ʝ j with crossed tail
            2: (56, -262),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; Y: its own, under the crossed tail; was (126, -262) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x025F: { # ɟ dotless j with stroke: below curated, not inherited from ȷ (stage 8's stem-midline shift does not follow the hook, and in the italics it lowered Y to clear a hook that descends deeper than ȷ's, as deep as f's)
            2: (65, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (74, -319), inherited (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0284: { # ʄ dotless j with stroke and hook
            2: (36, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (129, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x006a: { # j
            2: (58, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (109, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0071: {  # q: below at the descender, on the stem's axis (385.5)
            2: (386, -319),
        },
        0x0072: {  # r
            2: (140, -110),
        },
        0x0074: {  # t
            0: (139, 769),  # apex center; ascender clearance
            2: (175, -110),  # below: 12 right of the letter's middle, nearer the foot, as the comparison fonts (medians 17 and 11 right) (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x00A0: { # no-break space, base for a floating mark, width = 250
            0: (125, 645), # x-height aspect; x = W/2
            2: (125, -110),
        },
        0x00E4: { # ä: above centred on the dots (ink x 83-346, centre 214.5), so a symmetric mark stacks over them; the designer's
                  # (255, 834) is the X copied from o and u (also on à á è é ë ì ò ù ý ÿ), 40 right of the dots. Y kept: the
                  # stacking height is an open decision (ANCHOR-MODEL-HISTORY.md, "Stacked above marks"; 2026-11-19)
            0: (215, 834),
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
        0x014A: {  # Ŋ: above and below on the counter's midline (inner stem edges 191 and 526, y 100-450), at the
                   # reference Y; below over the hook, which curls left under the counter (2026-11-18). Was (346, 850)
                   # above; below the designer's (353, -109), at the baseline in the hook: dot below and macron below overlapped
            0: (359, 850),
            2: (359, -319),
        },
        0x014B: {  # ŋ eng: above and below on the counter's midline (inner stem edges 175 and 379), at the reference Y
                   # (2026-11-18). Was (264, 645) above and (265, -319) below, n's below anchor (confirmed 2026-11-07)
            0: (277, 645),
            2: (277, -319),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (469, 850),
            2: (381, -110),
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (372, 645),
            2: (295, -110),
        },
        0x0153: {  # œ oe ligature
            2: (408, -110),  # under the stroke shared by o and e
        },
        0x0186: { # Ɔ open O
            0: (290, 850), # xmid bowl, capital aspect
            2: (294, -110), # xmid bowl, baseline aspect
        },
        0x018F: { # Schwa
            0: (306,850), # centre of the top of the arc (was 327, bbox x mid, 21 right)
        },
        0x0192: {  # f with hook (florin), drawn like italic f with a ~7 deg stem
            0: (323, 885),  # apex, as f: 10 left of the apex centre (333)
            2: (60, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (84, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x01A9: { # Esh
            0: (268, 850), # xm above
            2: (277, -110), # xm below
        },
        0x01B1: { # Upsilon
            0: (329, 850), # xm above
            2: (327, -110), # ymin
        },
        0x01B2: { # V hook
            0: (369, 850), # xm above
            2: (324, -110) # ymin
        },
        0x01B5: { # Z stroke
            0: (320, 850), # Z
            2: (287, -110) # Z
        },
        0x0237: { # dotless j
            0: (152, 645),  # 2026-11-12: X on the stem's axis (stem-axis rule, stage 7b, which sets it over this value), was 152; above on the stem's midline, as j (2026-11-07): j takes this dotless form before nearly every above mark; the designer's (140, 645) was 12 left
            2: (58, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as italic f; was (109, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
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
            2: (184, -110),  # below under the lowest point of the bowl, as ə (2026-11-07)
        },
        0x0260: {  # ɠ g-hook
            2: (226, -319),
        },
        0x026E: {  # ɮ lezh
            2: (275, -319),  # below ezh anchor
        },
        0x0270: { # ɰ turned m with long leg: under the middle stem (2026-11-06); width differs from ɯ, so not derived.
                   # X = middle-stem centre; Y = ɯ's candidate (same arches); no below mark collides
            2: (378, -121),
        },
        0x0276: {  # ɶ OE ligature
            0: (361, 645),  # center of lig band
            2: (361, -110),
        },
        0x0279: { # ɹ: above over the stem top (188-267), mirroring r's below anchor on r's stem; the candidate (178) is pulled left
                  # by the arm at the bottom (2026-11-07; the designer's was a's (209, 645))
            0: (227, 645),
        },
        0x027A: {  # ɺ turned-r-long-leg
            0: (232, 885),  # ascender aspect; X over the stem (2026-11-07; was 208, 23 left of it)
        },
        0x027B: {  # ɻ turned-r-hook
            0: (248, 645),  # center of stem (2026-11-07: measured 209-286; was 238, 10 left)
        },
        0x027C: { # ɼ r with long leg: below on the stem's axis, at the descender reference
            2: (134, -319),
        },
        0x027E: { # ɾ: below under the stem, as r's below anchor; the designer's was a's (196, -110) (2026-11-07)
            2: (126, -110),
        },
        0x0280: { # ʀ: above as R's: R's (269, 850) is 3 left of the centre of its upper ink (y > 330); ʀ's centre (y > 215) is 228,
                  # and 3 scaled by the widths (473/587) is 2 (2026-11-07; the designer's was a's (209, 645))
            0: (226, 645),
        },
        0x0283: {  # ʃ esh
            2: (129, -319),  # descender aspect; X under the stem (2026-11-07; was 209, a's above X copied)
        },
        0x028C: {  # ʌ turned-v
            2: (229, -110),  # center of serifs
        },
        0x028D: { # ʍ turned w: below centred on the middle foot, not the bbox midpoint
            2: (378, -110),
        },
        0x028E: {  # ʎ turned y: X at the centre of the turned V: midpoint of the feet's outer edges at the baseline (across the slant), carried at the slant to the anchor's height (2026-11-21; above was 242, mirrored from y's below anchor, 2026-11-07; the designer's was a's 209)
            0: (248, 885),  # ascender reference
            2: (248, -110),
        },
        0x0293: { # ʓ: above as ʒ's (218, 645) plus the outline shift (+4); not inherited, the stem match finds no stems in an ezh (38%) (2026-11-07; the designer's was a's (209, 645))
            0: (222, 645),
        },
        0x0297: { # ʗ: above as c's (242, 645), whose top it shares, plus the shift of the top (+10, crossings at y 300-400)
                  # (2026-11-07; the designer's was a's (209, 645)). Only in regular: the other styles drew ʗ's top wider than c's
            0: (252, 645),
        },
        0x0299: { # ʙ: above as B's: B's (267, 850) is 4 right of the centre of its upper ink (y > 330); ʙ's centre (y > 215) is 238,
                  # and 4 scaled by the widths (479/588) is 3 (2026-11-07; the designer's was a's (209, 645))
            0: (241, 645),
        },
        0x029F: { # ʟ: above over the stem (98-173), as L's over its stem (2026-11-07; the designer's was a's (209, 645))
            0: (136, 645),
        },

        # Superscript consonants: above anchors only (2026-12-24: the above-right and corner anchors were removed;
        # U+0315, U+0358 and U+031A go on full-size letters, never on a superscript)
        0x02B0: {
            0: (155, 914),
        },
        0x02B1: {
            0: (151, 913),
        },
        0x02B2: {
            0: (73, 914),
        },
        0x02B3: {
            0: (128, 805),
        },
        0x02B4: {
            0: (120, 805),
        },
        0x02B5: {
            0: (143, 805),
        },
        0x02B6: {
            0: (142, 805),
        },
        0x02B7: {
            0: (229, 805),
        },
        0x02B8: {
            0: (171, 805),
        },
        0x02E0: {
            0: (155, 858),
        },
        0x02E1: {
            0: (79, 914),
        },
        0x02E4: {
            0: (131, 914),
        },
        0x1D47: {
            0: (139, 914),
        },
        0x1D4F: {
            0: (153, 914),
        },
        0x1D50: {
            0: (248, 805),
        },
        0x1D56: {
            0: (144, 805),
        },
        0x1D57: {
            0: (105, 901),
        },
        0x1D5A: {
            0: (240, 805),
        },
        0x1D5C: {
            0: (254, 805),
        },
        0x1D5D: {
            0: (168, 914),
        },
        0x1D5E: {
            0: (175, 812),
        },
        0x1D5F: {
            0: (176, 914),
        },

        0x1E91: {   # a right half ring
            0: (209, 645),  # a
            4: (410, 16),   # a
            5: (163, -3),   # a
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
        "uni027F.desc": {  # ɿ with descender, U+E27F, added in stage 2 (2026-11-09): below under the stem's centre
                            # (stem 182-257) at the descender reference, as q; above is inherited from ɿ in stage 8
            2: (220, -319),
        },
    },
}
