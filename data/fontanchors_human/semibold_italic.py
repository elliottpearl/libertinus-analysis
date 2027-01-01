# Anchor data
# 0 above. 2 below

anchors = {
    "bases": {
        0x0044: {  # D
            0: (321, 850),  # above: 26 left of the letter's middle, as semibold (regular 30, italic 23), in the comparison fonts' range (tex/curated_check_test_sheet.pdf, 2026-12-31)
            2: (304, -110),  # below: 9 left of the letter's middle, as italic (11), in the comparison fonts' range (the same sheet)
        },
        0x00E6: {  # æ
            0: (358, 645),  # above: over the middle of the letter's top quarter, as regular's designer anchor and nearly the comparison fonts (tex/accent_final_test_sheet.pdf, 2026-12-30)
        },
        0x007A: {  # z
            0: (201, 645),  # above: on the middle of the top stroke, as the comparison fonts nearly do; the candidate is the middle of the whole letter (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x03B2: { # β: below at the baseline reference under the lower bowl's centre (ink x range, y 0-120, right of the stem), not the
                  # candidate's descender (-319) under the bbox midpoint: β̞ β̥ are the common combos, and narrow marks clear the stem
                  # here with o's clearance; diaeresis below still meets the stem in the roman styles (report, "Beta and below marks"; 2026-11-19)
            2: (356, -110),
        },
        0x0057: {  # W: above at the middle of the letter's ink, along the slant, less K, as the other styles; the designer's (450, 850),
                   # regular's, is 26 left of it, and the candidate (492) 16 right (tex/cap_above_test_sheet.pdf, 2026-12-29)
            0: (476, 850),
        },
        0x0055: { # U: above on the letter's axis, as italic V (2026-11-07): marks shaped with dot, macron, circumflex land on it (the midline between the stems); the designer's (346, 850), regular's, put them 30 left
            0: (376, 850),
        },
        0x00C6: { # Æ: above between the macron of Ǣ and the acute of Ǽ, which the designer's (500, 850) misses
            0: (545, 850),
            2: (476, -110),  # 2026-12-25: under the stroke shared by A and E (de-slanted 486 at y 150, less K), as in every
                             # style; the designer's (549, -107) is regular's, copied
        },
        0x0152: { # Œ: below under the stroke shared by O and E (de-slanted 457, less K), where the designer's above anchor
                  # is too, not the candidate's midpoint (417) (2026-12-25)
            2: (447, -110),
        },
        0x0153: { # œ: below under the stroke shared by o and e (de-slanted 434, less K), as the designer's above anchor,
                  # not the candidate's midpoint (393) (2026-12-25)
            2: (424, -110),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (345, -110),
            # above: not curated since 2026-12-31, the candidate is the same
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (256, -110),
        },
        0x01B1: { # Upsilon
            2: (311, -110), # italic lane
        },
        0x01B4: { # ƴ y with hook: redrawn narrower than y, its V ~100 left of y's (fit 20%), so not inherited; the designer's
                  # (270, 645) was regular's, 18 above marks overlapping. X: y's offset from the centre of its arms (-14),
                  # less 10 so that U+033F clears the hook (gap 1); Y the x-height reference (2026-11-11)
            0: (152, 645),
        },
        # Redrawn derived letters that cannot inherit by outline match: anchors on the geometric centre of their major
        # strokes, measured in sheared coordinates and carried up the slant to the anchor's height (2026-11-10)
        0x027D: { # ɽ: above midway between the stem (142) and the ball (333), less K = 150; the slab serif and tail do not count
            0: (218, 645),
        },
        0x0290: { # ʐ: above on the midline of the top bar (103..422), less K = 150; the hook does not count
            0: (244, 645),
        },
        0x0188: { # ƈ c with hook: c's halfway rule on ƈ without its hook, over the bowl; the hook turns away from the
                  # marks, so Y is the x-height reference (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (238, 645),
        },
        0x025D: { # ɝ reversed open e with hook: above, ɜ's X (over the bowl, not the hook), as ɚ; Y just clears the hook,
                  # which stands over the axis: the common above marks keep o's gap (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (208, 710),
        },
        0x025A: { # ɚ schwa with hook
            0: (224, 645),  # above over the bowl: the centre of ɚ without its hook, which turns away from the marks (tex/hook_decisions_sheet.pdf, 2026-12-28)
        },
        0x0234: { # ȴ l with curl
            2: (121, -223),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026D: { # ɭ l with retroflex hook
            2: (120, -319),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026E: { # ɮ: below ʒ's below anchor (141) + the shift of the ezh (+90), as regular, plus 12 (K below) (2026-11-07)
            2: (231, -319),
        },
        0x0276: { # ɶ: above over the stroke shared by the o and the E less K = 150, regular's method (2026-11-07)
            0: (327, 645),
            2: (336, -110),  # below under the stroke shared with the E, as regular, plus 12 (K below) (2026-11-07)
        },
        0x0280: { # ʀ: above as R: R's patched offset from the centre of its upper ink, scaled by the widths less K = 150, regular's method (2026-11-07)
            0: (206, 645),
        },
        0x028C: { # ʌ: below centre of the gap between the feet, as regular, plus 12 (K below) (2026-11-07)
            2: (209, -110),
        },
    },
    "marks": {
        0x0301: { # acute
            0: (-190, 688),  # 2026-12-30: at the height of the drawn acute of é í ó (tex/accent_level_test_sheet.pdf), 6 lower, along the slant; was (-191, 682)
        },
        0x0341: { # acute tone mark
            0: (-190, 688),  # 2026-12-30: at the height of the drawn acute (tex/accent_level_test_sheet.pdf), as U+0301; was (-191, 682)
        },
        0x0308: { # diaeresis
            0: (-247, 651),  # 2026-12-30: at the height of the drawn diaeresis, one per style (tex/diaeresis_test_sheet.pdf); X on the mark's axis
        },
        0x0326: { # comma below
            2: (-236, -86),  # 20 left of the designer's place in every style, where the comparison fonts have the comma of ș ț (tex/accent_last_test_sheet.pdf, 2026-12-30); its top at -54 in every style, as on the letters drawn with a comma (TOP in data/precomposed_redraw.py; tex/accent_heights_test_sheet.pdf, 2026-12-30)
        },
        0x0324: { # diaeresis below
            2: (-213, -99), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: 2026-11-12: mark-zone consistency across styles: diaeresis below at +28, as the dot below (ṳ, its only precomposed letter, is unusually tight)
        },
        0x0323: { # dot below
            2: (-210, -103), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: 2026-11-12: mark-zone consistency across styles: dot below at +28 relative to the style's below marks, as the diaeresis below (the precomposed dots below are loose in regular, tight in the other styles)
        },
        # Above marks moved vertically by Delta y (2026-11-09): the median offset, composed (base + CGJ + mark)
        # minus the designer's precomposed glyphs, on x-height bases, where it is the same (within a few units)
        # on every base. A positive Delta y raises the anchor by that much, so the mark sits that much lower.
        # X moves with the slant (by Delta y tan theta) so that the mark stays on its axis: k is unchanged, within
        # 10 of the mark-axis rule (k = K). In regular and semibold X is unchanged. Since 2026-11-12 the rule has
        # no threshold, and X is on the axis (k = K).
        0x0304: { # macron
            0: (-225, 613), # 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -216; was (-209, 645); Delta y -32 (ā ē ī ō ȳ, -32; the precomposed macron is drawn 32 higher)
        },
        0x0307: { # dot above
            0: (-180, 679), # 2026-12-29: the dot's foot level with i's, as on the precomposed letters (tex/dot_reconcile_test_sheet.pdf), instead of the same clearance in every style; was (-183, 662); 2026-11-12: mark-zone consistency across styles: dot above at +30 relative to the style's above marks (the precomposed dots are loose in regular, tight in the other styles); was (-180, 678); 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -178; was (-180, 667); Delta y +11 (ċ ė ġ ż ȧ ṁ ṅ …, +11 to +12)
        },
        0x0306: { # breve
            0: (-162, 674),  # 2026-12-30: at the height of the designer's ă ĕ ğ ŏ ŭ, which is even in every style (within 3); it stood 7 lower on ă. X on the mark's axis
        },
        0x030A: { # ring above
            0: (-175, 715), # 2026-12-30: its foot at 500, one height in every style and on å ů ẘ ẙ (tex/ring_height_test_sheet.pdf), was 714; 2026-11-12: mark-zone consistency across styles: ring up 16, to +3 like the other styles (å is not evidence: a and A are discarded); was (-172, 731); 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -179; was (-184, 708); Delta y +23 (å ẙ +23, ẘ +16)
        },
        0x030B: { # double acute
            0: (-208, 725), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -217; was (-219, 714); Delta y +11 (ő)
        },
        0x030F: { # double grave
            0: (-106, 744), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -143; was (-140, 758); Delta y -14 (ȁ ȅ ȍ ȑ ȕ, -7 to -15; ȉ -41), X moved by Delta y tan theta (2026-12-03)
        },

        # Tall below marks (2026-11-08): anchor moved up so that the mark rises at most 62 above it,
        # as U+0329 and U+0348; they overlapped descenders at -319 and crowded baseline letters
        # (report, "Mark anchor model", stage 7). x unchanged.
        0x0318: { # left tack below
            2: (-249, -118), # was (-224, -148); x centred on the outline along the slant, K -12, as regular (2026-11-11)
        },
        0x0319: { # right tack below
            2: (-261, -118), # was (-285, -147); x centred on the outline along the slant, K -12, as regular (2026-11-11)
        },
        # Up and down tack below (2026-11-11): the boxes level, both tops 62 above the anchor
        # (48 below the baseline on x-height letters), as the left and right tacks and the
        # vertical line below; other fonts level the two boxes. X moved along the slant.
        0x031D: { # up tack below
            2: (-248, -140), # was (-249, -143)
        },
        0x031E: { # down tack below
            2: (-249, -116), # was (-247, -106)
        },
        0x031C: { # left half ring below
            2: (-216, -114), # was (-216, -146)
        },
        0x031F: { # plus sign below
            2: (-251, -116), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -249; was (-249, -145)
        },
        0x0339: { # right half ring below
            2: (-216, -114), # was (-216, -146)
        },
        0x0325: { # ring below
            2: (-212, -96), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -218; was (-218, -116); the precomposed Ḁ ḁ put the ring here (within 2)
        },
        0x034E: { # upwards arrow below
            2: (-223, -90), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -227; was (-227, -110)
        },
        0x0330: { # tilde below
            2: (-183, -70), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -196; x-mid of bbox
        },
        0x0331: { # macron below: the outline is semibold's (y -79..-35) but the anchor was regular's (-244, -110),
                  # 75 below the outline's top instead of 23 as in every other style, so the mark sat 52 higher
                  # (gap to n 25, against 86-96 in the other styles). Y = top - 23, as semibold;
                  # X + 52 tan 11.5 to stay on the axis (2026-11-06). The precomposed glyphs put it only 27 lower.
            2: (-228, -58), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -233
        },
        # Mark-axis snap (2026-11-06): X = C + Y tan 11.5 + d - 150, d = regular's
        # offset from the axis; checked against the precomposed glyphs
        # (median distance of the mark from them, before -> after).
        0x0309: { # hook above
            0: (-141, 769), # 2026-12-30: at the height of the drawn hook (tex/accent_level_test_sheet.pdf), 4 lower along the slant, in every style; was (-142, 765); before, (-160, 765); precomposed 26 -> 8 (5 glyphs)
        },
        0x0311: { # inverted breve
            0: (-226, 645), # 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -223; was (-205, 645); precomposed 19 -> 3 (5 glyphs)
        },
        0x0314: { # reversed comma above
            0: (-91, 605), # was (-76, 605); precomposed 19 -> 4 (1 glyph)
        },
        # Koronis (2026-11-11): the designer drew it as a horn-sized outline right of the origin
        # (bbox 170..358 x 397..575), with U+0313's anchor (-96, 605), so k was 371. Placed as
        # regular's and italic's U+0313 (= U+0343): anchor 135 above the outline's bottom, and
        # 21.4 left of its ink centroid along the slant, with K = 150. The outline is left as it
        # is (to-do: audit referenced commas and horns).
        0x0343: { # Greek koronis
            0: (128, 532), # was (-96, 605)
        },
    },
    "marks_by_name": {
        "dotaccent.cap": { # 2026-12-27: the dot's foot at 712 on capitals, as on the precomposed ones (tex/dot_above_test_sheet.pdf): 22 above stage 4's, along the slant
            0: (-148, 828),
        },
        "hookabovecomb.cap": {
            0: (-187, 792),  # 2026-12-30: the hook's foot at 690 on capitals, as on the precomposed ones (tex/horn_caron_test_sheet.pdf):
                             # 24 above the place of 2026-12-17, along the slant. That one was 32 below stage 4's,
                             # which follows the designer's precomposed capitals, higher in this style than in the others
        },
    },
    "bases_by_name": {
    },
}
