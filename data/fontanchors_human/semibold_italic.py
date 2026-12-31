# Anchor data
# 0 above. 2 below

anchors = {
    "bases": {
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
        # Dotted i letters: above as i (2026-11-08); marks that keep the dot (all marks on į ị, U+033F on ɨ) crowded it
        0x012F: { # į
            0: (180, 823), # was (132, 775)
        },
        0x1ECB: { # ị
            0: (180, 823), # was (132, 775)
        },
        0x0268: { # ɨ
            0: (180, 823), # was (137, 795)
        },
        0x0046: {  # F: below at the middle of the foot, along the slant, as Brill, Noto Serif and STIX Two; under the middle of the
                   # letter the mark stands beside the foot, below the open side (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (145, -110),
        },
        0x0057: {  # W: above at the middle of the letter's ink, along the slant, less K, as the other styles; the designer's (450, 850),
                   # regular's, is 26 left of it, and the candidate (492) 16 right (tex/cap_above_test_sheet.pdf, 2026-12-29)
            0: (476, 850),
        },
        0x0050: {  # P: below at the middle of the foot, as F
            2: (143, -110),
        },
        0x004C: { # L: above on the stem's axis, less K = 150 (2026-11-07), where the designer centred the acute of Ĺ (8 left)
            0: (209, 850),
        },
        0x004E: { # N: below at the middle between the axes of the two stems, halfway up, across the slant, as italic N and
                  # nearly as regular and semibold N (5 and 6 left); the upper left serif, longer than in the other styles,
                  # puts the candidate 14 left (tex/feet_below_test_sheet.pdf, 2026-12-27)
            2: (375, -110),
        },
        0x0055: { # U: above on the letter's axis, as italic V (2026-11-07): marks shaped with dot, macron, circumflex land on it (the midline between the stems); the designer's (346, 850), regular's, put them 30 left
            0: (376, 850),
        },
        0x0066: { # f
            0: (300, 890),  # above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant, less K; was (216, 890), the candidate; ḟ's dot implies 275 (tex/f_anchor_test_sheet.pdf, 2026-12-03)
            2: (14, -319),  # below: the counter apex, the lowest point of the lower hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below); was (62, -319) (tex/f_anchor_test_sheet.pdf, 2026-12-03)
        },
        0x017F: { # ſ long s: its descender is f's (f without the crossbar), so f's rule; ẜ ẝ inherit (stage 8)
            2: (18, -319),  # below: the counter apex, the lowest point of the lower hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; was stage 6's metric candidate, (121, -326), right of f's (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x029d: { # ʝ j with crossed tail
            2: (29, -252),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; Y: its own, under the crossed tail; was (103, -252) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x025F: { # ɟ dotless j with stroke: below curated, not inherited from ȷ (stage 8's stem-midline shift does not follow the hook, and in the italics it lowered Y to clear a hook that descends deeper than ȷ's, as deep as f's)
            2: (29, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; was (28, -341), inherited (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0284: { # ʄ dotless j with stroke and hook
            2: (-6, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; was (88, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x006a: { # j
            2: (24, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; was (67, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x00A0: { # no-break space, base for a floating mark, width = 274
            0: (118, 645), # x-height aspect; x = W/2 + Y tan 11.5 - K
            2: (127, -110),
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
        0x0071: { # q: below at the descender, on the stem's axis (at the bottom of its straight part, carried down at the
                  # slant, less K), as in regular and italic (2026-11-18); the designer's (348, -319) is regular's, 11 right
            2: (337, -319),
        },
        0x014A: { # Ŋ: above and below on the counter's midline (de-slanted 401, y 100-450), carried to each anchor's
                  # height at the slant, less K, at the reference Y (2026-11-18). Above was the candidate (390, 850);
                  # below the designer's (373, -109), at the baseline in the hook
            0: (424, 850),
            2: (348, -319),
        },
        0x014B: { # ŋ: above and below on the counter's midline (de-slanted 291, y 100-300), carried to each anchor's
                  # height at the slant, less K, at the reference Y (2026-11-18). Were (264, 645), regular's, and the
                  # candidate (222, -301)
            0: (272, 645),
            2: (238, -319),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (464, 850),
            2: (345, -110),
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (326, 645),
            2: (256, -110),
        },
        0x0186: { # Ɔ open O: above over the bowl, 24 left of the outline's axis (2026-11-08), so marks land as in
                  # regular (curated, 32 left) and semibold (designer, 39 left). The stage 6 candidate (357, 850)
                  # was 20 right of the axis (the ink sits left in its advance) and put marks visibly right.
            0: (313, 850),
        },
        0x018F: { # Schwa
            0: (335, 850), # mark axis through the centre of the top of the arc, - K (candidate 369 was 34 right)
        },
        0x0192: { # f with hook (florin); no designer anchors, stem ~19 deg
            0: (386, 890),  # mark axis 10 left of the apex centre (507) at the apex, - K (150)
            2: (45, -255),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; Y: its own, where its shallower hook ends; was (60, -255) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        # ư and its toned forms Ứ Ừ Ử Ữ (which reference ư at (0, 0)): below as u's (270, -110), shift 0 (2026-11-10; u's was 239 until it was deleted).
        # Stage 9 cannot inherit it: ư's stems lie on u's (shift 0 left, +1 right), but the bottom of the bowl was
        # redrawn about 15 wider on each side around the same midpoint (306, u 307), so the fit is 75%.
        # ự has a dot below and needs no below anchor.
        0x01B0: {2: (270, -110)},  # ư
        0x1EE9: {2: (270, -110)},  # ứ
        0x1EEB: {2: (270, -110)},  # ừ
        0x1EED: {2: (270, -110)},  # ử
        0x1EEF: {2: (270, -110)},  # ữ
        0x01B1: { # Upsilon
            0: (356, 850), # italic lane - K (150): semibold italic model
            2: (311, -110), # italic lane
        },
        0x01B2: { # V hook
            0: (348, 850), # italic lane - K (150): semibold italic model
            2: (303, -110) # italic lane
        },
        0x01B4: { # ƴ y with hook: redrawn narrower than y, its V ~100 left of y's (fit 20%), so not inherited; the designer's
                  # (270, 645) was regular's, 18 above marks overlapping. X: y's offset from the centre of its arms (-14),
                  # less 10 so that U+033F clears the hook (gap 1); Y the x-height reference (2026-11-11)
            0: (152, 645),
        },
        0x01B5: { # Z stroke
            0: (312, 850), # italic lane - K (150): semibold italic model
            2: (267, -110) # italic lane
        },
        # Redrawn derived letters that cannot inherit by outline match: anchors on the geometric centre of their major
        # strokes, measured in sheared coordinates and carried up the slant to the anchor's height (2026-11-10)
        0x0289: { # ʉ: midline of the two stems (294 at y 0, below the bar), less K (150 above, -12 below); the lane was pulled by the bar
            0: (275, 645),
            2: (284, -110),
        },
        0x027D: { # ɽ: above midway between the stem (142) and the ball (333), less K = 150; the slab serif and tail do not count
            0: (218, 645),
        },
        0x0290: { # ʐ: above on the midline of the top bar (103..422), less K = 150; the hook does not count
            0: (244, 645),
        },
        0x0291: { # ʑ: above on the midline of the top bar (60..407), less K = 150; the curl does not count
            0: (215, 645),
        },
        0x0237: { # ȷ dotless j: above on the stem's midline, as j (2026-11-07): j takes this dotless form before nearly every above mark, less K = 150; the designer's (140, 645) was regular's, 31 left
            0: (150, 645),  # 2026-11-12: X on the axis of the dot of j (stem-axis rule, stage 7b, which sets it over this value), was 171
            2: (36, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, plus 12 (K below), as f; was (93, -292) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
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
            2: (188, -110),  # below under the lowest point of the bowl, as ə (2026-11-07), plus 12 (K below)
        },
        0x025C: { # ɜ reversed open e
            2: (193, -110),  # below under the lowest point of the bowl, as ə (2026-11-07), plus 12 (K below)
        },
        0x0234: { # ȴ l with curl
            2: (121, -223),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026D: { # ɭ l with retroflex hook
            0: (205, 890),  # above over the stem midline, less K = 150 (2026-11-07)
            2: (120, -319),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026E: { # ɮ: below ʒ's below anchor (141) + the shift of the ezh (+90), as regular, plus 12 (K below) (2026-11-07)
            2: (231, -319),
        },
        0x0270: { # ɰ turned m with long leg: under the middle stem (2026-11-06); width differs from ɯ, so not derived.
                   # X = middle-stem centre + Y tan 11.5 + 12 (K below) = 388, less 2: at 388 U+034D also collides; Y = ɯ's candidate (same arches);
                   # no below mark collides except U+0347
            2: (386, -110),
        },
        0x0276: { # ɶ: above over the stroke shared by the o and the E less K = 150, regular's method (2026-11-07)
            0: (327, 645),
            2: (336, -110),  # below under the stroke shared with the E, as regular, plus 12 (K below) (2026-11-07)
        },
        0x0279: { # ɹ: above over the stem top less K = 150, regular's method (2026-11-07)
            0: (211, 645),
        },
        0x027A: { # ɺ: above over the stem at the ascender reference, less K = 150, as regular (2026-11-07)
            0: (313, 890),
        },
        0x027C: { # ɼ r with long leg: below on the stem's axis, at the descender reference
            2: (78, -319),
        },
        0x027E: { # ɾ: below under the stem, as r, plus 12 (K below) (2026-11-07)
            2: (132, -110),
        },
        0x0280: { # ʀ: above as R: R's patched offset from the centre of its upper ink, scaled by the widths less K = 150, regular's method (2026-11-07)
            0: (206, 645),
        },
        0x0283: { # ʃ: below under the stem, at the descender reference, plus 12 (K below) (2026-11-07)
            2: (88, -319),
        },
        0x028C: { # ʌ: below centre of the gap between the feet, as regular, plus 12 (K below) (2026-11-07)
            2: (209, -110),
        },
        0x028D: { # ʍ turned w: below centred on the middle foot, not the bbox midpoint
            2: (369, -110),
        },
        0x028E: { # ʎ turned y: X at the centre of the turned V: midpoint of the feet's outer edges at the baseline (across the slant), carried at the slant to the anchor's height, less K (150 above, -12 below) (2026-11-21; above was 286, below the candidate 256, pulled right by the advance lane)
            0: (283, 890),  # ascender reference
            2: (242, -110),
        },
        0x0292: { # ʒ: above, the candidate's X (211; the designer's 218 was regular's) at the x-height reference, as ʒ in
                  # the other styles: the candidate's Y (667) is raised by the top's 14-unit overshoot (2026-11-07)
            0: (211, 645),
        },
        0x0293: { # ʓ: above as ʒ's above anchor, at ʒ's Y; the tops match within a few units less K = 150, regular's method (2026-11-07)
            0: (213, 645),  # follows ʒ's candidate (211) + 2 (2026-11-07)
            2: (157, -415),  # below: ymin -328 minus the descender clearance (87), no overshoot correction (the curl is sharp); X the candidate's (ʒ matches 39-56%) (2026-11-07)
        },
        0x029F: { # ʟ: above over the stem, as L less K = 150, regular's method (2026-11-07)
            0: (137, 645),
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
        "uni027F.desc": {  # ɿ with descender, U+E27F, added in stage 2 (2026-11-09): below under the stem's centre
                            # (stem 99-218 at y -319, centre 158, plus 12 (K below)) at the descender reference, as q; above is inherited from ɿ in stage 8
            2: (170, -319),
        },
    },
}
