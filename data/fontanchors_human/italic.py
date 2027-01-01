# Anchor data
# 0 above. 2 below

anchors = {
    "bases": {
        0x00E6: {  # æ
            0: (493, 645),  # above: over the middle of the letter's top quarter, as regular's designer anchor and nearly the comparison fonts (tex/accent_final_test_sheet.pdf, 2026-12-30)
        },
        0x0053: {  # S
            0: (390, 850),  # above: over the middle of the letter's upper half, 13 left of the whole letter's, where semibold italic's has it (tex/diaeresis_test_sheet.pdf, 2026-12-30)
        },
        0x007A: {  # z
            0: (346, 645),  # above: on the middle of the top stroke, as the comparison fonts nearly do; the candidate is the middle of the whole letter (tex/accent_rest_test_sheet.pdf, 2026-12-30)
        },
        0x03B2: { # β: below at the baseline reference under the lower bowl's centre (ink x range, y 0-120, right of the stem), not the
                  # candidate's descender (-319) under the bbox midpoint: β̞ β̥ are the common combos, and narrow marks clear the stem
                  # here with o's clearance; diaeresis below still meets the stem in the roman styles (report, "Beta and below marks"; 2026-11-19)
            2: (290, -110),
        },
        0x0044: { # D
            0: (471, 850),  # above: 23 left of the letter's middle, as the other styles (30, 26, 26), in the comparison fonts' range (tex/curated_check_test_sheet.pdf, 2026-12-31); set 2026-11-07
        },
        0x0048: { # H: above on the midline between the stems (2026-11-07). The designer's (481, 850), the same as V's,
                  # puts marks 23 left of it; the candidate (517) 13 right. Ĥ and Ḣ put theirs at 502-504
            0: (504, 850),
        },
        0x0256: {  # ɖ: above Y = 890 + 9 (ascender 707, d 698); X is the rounded letter rule's (its own ink centroid,
                   # set after stage 8, which cannot fit d inside the italic ɖ; 2026-12-17)
            0: (440, 899),
        },
        0x0079: { # y: below under the baseline vertex, along the slant, as regular; the designer's
                  # (368, -107) is regular's tucked position, which only suits the dot of ỵ
            2: (240, -319),
        },
        0x00C6: { # Æ: above between the macron of Ǣ and the acute of Ǽ, which the designer's (615, 850) misses
            0: (674, 850),
            2: (426, -110),  # 2026-12-25: under the stroke shared by A and E (de-slanted 449 at y 150), as in every style;
                             # the designer's (549, -107) is regular's, copied without the slant (504 from 2026-11-18)
        },
        0x0152: { # Œ: below under the stroke shared by O and E (de-slanted 418), where the designer's above anchor
                  # is in the other styles, not the candidate's midpoint (383) (2026-12-25)
            0: (599, 850),  # over the same stroke; the designer's (575, 850) is 24 left
            2: (395, -110),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (351, -110),
            # above: not curated since 2026-12-31, the candidate is the same
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            2: (263, -110),
        },
        0x0153: { # œ: above over the stroke shared by o and e (2026-11-07), as the designer's œ in the other styles
                  # (regular 405 on 405, semibold 430 on 427, semibold italic 415 on 416); the designer's (480, 645) is æ's, 27 left
            0: (507, 645),
            2: (351, -110),  # under the same stroke (de-slanted 374), not the candidate's midpoint (329) (2026-12-25)
        },
        0x01B7: { # Ezh: below at -319 as in the other styles: at the candidate's -296 five marks overlap
            2: (236, -319),
        },
        # Redrawn derived letters that cannot inherit by outline match: anchors on the geometric centre of their major
        # strokes, measured in sheared coordinates and carried up the slant to the anchor's height (2026-11-10)
        0x027D: { # ɽ: above midway between the stem (127) and the ball (317); the left slab serif and the tail do not count
            0: (359, 645),
        },
        0x0290: { # ʐ: above on the midline of the top bar (63..371); the hook does not count
            0: (354, 645),
        },
        0x0188: { # ƈ c with hook: c's halfway rule on ƈ without its hook, over the bowl; the hook turns away from the
                  # marks, so Y is the x-height reference (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (358, 645),
            2: (198, -110),  # below: the same rule (ƈ is slanted roman ƈ, not italic c)
        },
        0x025D: { # ɝ reversed open e with hook: above, ɜ's X (over the bowl, not the hook), as ɚ; Y just clears the hook,
                  # which stands over the axis: the common above marks keep o's gap (tex/hook_decisions_sheet.pdf, 2026-12-28)
            0: (341, 690),
        },
        0x025A: { # ɚ schwa with hook
            0: (362, 645),  # above over the bowl: the centre of ɚ without its hook, which turns away from the marks (tex/hook_decisions_sheet.pdf, 2026-12-28)
        },
        0x0234: { # ȴ l with curl
            2: (91, -214),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026D: { # ɭ l with retroflex hook
            2: (61, -287),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
            # above: not curated since 2026-12-31, inherited from l within 1
        },
        0x026E: { # ɮ: below ʒ's below anchor (130) + the shift of the ezh (+77 at its bowl; redrawn, 77-106), as regular (2026-11-07)
            2: (207, -319),
        },
        0x0276: { # ɶ: above over the stroke shared by the o and the E, regular's method (2026-11-07)
            0: (468, 645),
            2: (308, -110),  # below under the stroke shared with the E, as regular (2026-11-07)
        },
        0x0280: { # ʀ: above as R: R's patched offset from the centre of its upper ink, scaled by the widths, regular's method (2026-11-07)
            0: (346, 645),
        },
        0x028C: { # ʌ: below centre of the gap between the feet, as regular (2026-11-07)
            2: (210, -110),
        },
        0x0294: { # glottal stop, top 672: above the capline
            0: (376, 867), # 850 + 27 - 10 (bowl overshoot); x = W/2 + Y tan 12
        },
        0x0295: { # pharyngeal, top 683: above the capline
            0: (379, 878), # 850 + 38 - 10 (bowl overshoot); x = W/2 + Y tan 12
        },
    },
    "marks": {
        0x0302: { # circumflex
            0: (1, 689),  # 2026-12-30: at the height of the drawn circumflex of â ê î ô û (tex/accent_level_test_sheet.pdf), 8 higher, along the slant; was (3, 697)
        },
        0x0303: { # tilde
            0: (-7, 693),  # 2026-12-30: at the height of the drawn tilde (tex/accent_level_test_sheet.pdf), 4 higher, along the slant; was (-6, 697)
        },
        0x0309: { # hook above
            0: (-3, 769),  # 2026-12-30: at the height of the drawn hook (tex/accent_level_test_sheet.pdf), 4 lower, in every style; was (-4, 765)
        },
        0x0306: { # breve
            0: (-24, 674),  # 2026-12-30: at the height of the designer's ă ĕ ğ ŏ ŭ, which is even in every style (within 3); it stood 7 lower on ă. X on the mark's axis
        },
        0x030A: { # ring above
            0: (-35, 715),  # 2026-12-30: its foot at 500, one height in every style and on å ů ẘ ẙ (tex/ring_height_test_sheet.pdf); X on the mark's axis
        },
        0x0326: { # comma below
            2: (-255, -97),  # 20 left of the designer's place in every style, where the comparison fonts have the comma of ș ț (tex/accent_last_test_sheet.pdf, 2026-12-30); its top at -54 in every style, as on the letters drawn with a comma (TOP in data/precomposed_redraw.py; tex/accent_heights_test_sheet.pdf, 2026-12-30)
        },
        0x0324: { # diaeresis below
            2: (-237, -103), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: 2026-11-12: mark-zone consistency across styles: diaeresis below at +28, as the dot below (ṳ, its only precomposed letter, is unusually tight)
        },
        0x0323: { # dot below
            2: (-237, -103), # 2026-12-27: its top at -70 on a baseline letter, nearer the letter than the macron below (-87), in every style, as the precomposed letters (TOP in data/precomposed_redraw.py; tex/dot_macron_below_test_sheet.pdf); before: X -232 -> -233 on 2026-11-21, to stay on the axis of the new outline (U+02D9's dot, stage 2); 2026-11-12: mark-zone consistency across styles: dot below at +28 relative to the style's below marks, as the diaeresis below (the precomposed dots below are loose in regular, tight in the other styles)
        },
        # Above marks moved vertically by Delta y (2026-11-09): the median offset, composed (base + CGJ + mark)
        # minus the designer's precomposed glyphs, on x-height bases, where it is the same (within a few units)
        # on every base. A positive Delta y raises the anchor by that much, so the mark sits that much lower.
        # X moves with the slant (by Delta y tan theta) so that the mark stays on its axis: k is unchanged, within
        # 10 of the mark-axis rule (k = K). In regular and semibold X is unchanged. Since 2026-11-12 the rule has
        # no threshold, and X is on the axis (k = K).
        0x0307: { # dot above
            0: (-39, 679), # 2026-12-29: the dot's foot level with i's, as on the precomposed letters (tex/dot_reconcile_test_sheet.pdf), instead of the same clearance in every style; was (-41, 668); 2026-11-12: mark-zone consistency across styles: dot above at +30 relative to the style's above marks (the precomposed dots are loose in regular, tight in the other styles); was (-39, 678); 2026-11-12: X on the mark's axis, mark-axis rule at threshold 0, was -42; was (-40, 689); Delta y -11 (ċ ė ġ ż ȧ ȯ ṁ ṅ …, -10 to -15)
        },

        # Tall below marks (2026-11-08): anchor moved up so that the mark rises at most 62 above it,
        # as U+0329 and U+0348; they overlapped descenders at -319 and crowded baseline letters
        # (report, "Mark anchor model", stage 7). x unchanged.
        0x0318: { # left tack below
            2: (-273, -118), # was (-254, -148); x centred on the outline along the slant, as regular (2026-11-11)
        },
        0x0319: { # right tack below
            2: (-273, -117), # was (-315, -147); x centred on the outline along the slant, as regular (2026-11-11)
        },
        # Up and down tack below (2026-11-11): the boxes level, both tops 62 above the anchor
        # (48 below the baseline on x-height letters), as the left and right tacks and the
        # vertical line below; other fonts level the two boxes. X moved along the slant.
        0x031D: { # up tack below
            2: (-275, -128), # was (-278, -143)
        },
        0x031E: { # down tack below
            2: (-274, -128), # was (-269, -106)
        },
        0x031C: { # left half ring below
            2: (-246, -114), # was (-246, -146)
        },
        0x031F: { # plus sign below
            2: (-274, -115), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -278; was (-278, -145)
        },
        0x0339: { # right half ring below
            2: (-246, -114), # was (-246, -146)
        },
        0x0325: { # ring below
            2: (-237, -96), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -242; was (-242, -116); the precomposed Ḁ ḁ put the ring here (within 2)
        },
        0x034E: { # upwards arrow below
            2: (-246, -90), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -249; was (-249, -110)
        },
        0x030B: { # double acute above
            0: (-68, 725), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was -55; -52 = x-mid of bbox, with -5 offset for acute weght; y was 714,
                           # raised 11 by Delta y +11 (ő ű) (2026-11-09)
        },
        0x030F: { # double grave
            0: (32, 744), # 2026-12-29: X by the feet rule, feet evenly about the anchor, as the capital forms (tex/double_grave_test_sheet.pdf), was 11; was (14, 758); Delta y -14 (ȁ ȅ ȍ ȑ ȕ, -7 to -15; ȉ -41), X moved by Delta y tan theta (2026-12-03)
        },
        0x0330: { # tilde below
            2: (-219, -70), # 2026-11-12: X on the mark's axis (mark-axis rule for below marks), was -220; x-mid of bbox
        },
    },
    "marks_by_name": {
        "circumflex.cap": { # 2026-12-30: at the height of the drawn circumflex of Â Ê Î Ô Û (tex/accent_level_test_sheet.pdf), 5 above stage 4's, along the slant
            0: (23, 678),
        },
        "hookabovecomb.cap": { # 2026-12-30: the hook's foot at 690 on capitals, as on the precomposed ones (tex/horn_caron_test_sheet.pdf): 24 above stage 4's, along the slant
            0: (-24, 792),
        },
        "dotaccent.cap": { # 2026-12-27: the dot's foot at 712 on capitals, as on the precomposed ones (tex/dot_above_test_sheet.pdf): 12 above stage 4's, along the slant
            0: (-5, 840),
        },
    },
    "bases_by_name": {
    },
}
