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
        0x0044: { # D: above (2026-11-07). The designer's (396, 850) is 70-80 left of the marks of Ď (467) and Ḋ (478)
                  # at y 850; the candidate (514, 850) rejected, 40 right of them. The upper-ink centroid (y > 330) is 490,
                  # and regular's designer D sits 22 left of its centroid, giving 468. X: mean of Ď, Ḋ, 468.
            0: (471, 850),
        },
        0x0045: { # E: below (2026-11-07). The designer's (269, -110) pulled left toward the evidence, at y -110:
                  # Ḙ 230, Ẹ 222, Ḛ 198 (mark centres, which the mark anchors reproduce), candidate 240 (mean 222).
                  # X: midway between the designer and that mean.
            2: (246, -110),
        },
        0x0046: {  # F: below at the middle of the foot, along the slant, as Brill, Noto Serif and STIX Two; under the middle of the
                   # letter the mark stands beside the foot, below the open side (tex/cap_anchors_test_sheet.pdf, 2026-12-29)
            2: (112, -110),
        },
        0x0050: {  # P: below at the middle of the foot, as F
            2: (121, -110),
        },
        0x0048: { # H: above on the midline between the stems (2026-11-07). The designer's (481, 850), the same as V's,
                  # puts marks 23 left of it; the candidate (517) 13 right. Ĥ and Ḣ put theirs at 502-504
            0: (504, 850),
        },
        0x004C: { # L: above on the stem's axis (2026-11-07), not 75 right as the designer's (389, 850), where the designer centred the acute of Ĺ (10 right)
            0: (314, 850),
        },
        0x0256: {  # ɖ: above Y = 890 + 9 (ascender 707, d 698); X is the rounded letter rule's (its own ink centroid,
                   # set after stage 8, which cannot fit d inside the italic ɖ; 2026-12-17)
            0: (440, 899),
        },
        0x0066: { # f
            0: (451, 890),  # above: the counter apex, the highest point of the underside of the upper arch, right of the stem, carried to the anchor's height at the style's slant; was (346, 890), the candidate; ḟ's dot implies 407 (tex/f_anchor_test_sheet.pdf, 2026-12-03)
            2: (8, -319),  # below: the counter apex, the lowest point of the lower hook's upper edge, left of the stem, carried to the anchor's height at the style's slant; was (30, -319), the counter apex upright (tex/f_anchor_test_sheet.pdf, 2026-12-03)
        },
        0x017F: { # ſ long s: its descender is f's (f without the crossbar), so f's rule; ẜ ẝ inherit (stage 8)
            2: (13, -319),  # below: the counter apex, the lowest point of the lower hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was stage 6's metric candidate, (82, -319), right of f's (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x029d: { # ʝ j with crossed tail
            2: (2, -254),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; Y: its own, under the crossed tail; was (77, -254) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x025F: { # ɟ dotless j with stroke: below curated, not inherited from ȷ (stage 8's stem-midline shift does not follow the hook, and in the italics it lowered Y to clear a hook that descends deeper than ȷ's, as deep as f's)
            2: (-9, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (24, -358), inherited (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0284: { # ʄ dotless j with stroke and hook
            2: (-33, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (61, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x006a: { # j
            2: (-11, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (0, -319) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x0071: { # q: below at the descender reference, under the stem (2026-11-07), as regular's curated q (386, -319).
                  # Fonts with the anchor at descender depth centre it on the stem (Noto Serif, DejaVu Serif,
                  # Libertinus regular patch and semibold italic designer); those that centre under the bowl
                  # (Gentium, Charis, Andika, Pagella, Junicode, the designer's (169, -110)) put it at the baseline.
                  # The candidate (178, -319) at the lane midline is under neither. X: stem axis (368 at y 0) + Y tan 12.
            2: (300, -319),
        },
        0x0079: { # y: below under the baseline vertex, along the slant, as regular; the designer's
                  # (368, -107) is regular's tucked position, which only suits the dot of ỵ
            2: (240, -319),
        },
        0x00A0: { # no-break space, base for a floating mark, width = 250
            0: (262, 645), # x-height aspect; x = W/2 + Y tan 12
            2: (102, -110),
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
        0x014B: { # ŋ eng: above and below on the counter's midline (de-slanted 267, y 100-300), carried to each anchor's
                  # height at the slant, at the reference Y (2026-11-18). Above was (411, 645), n's anchor widened with
                  # ŋ (2026-11-07); below was the candidate (177, -319), under the hook's lowest point
            0: (404, 645),
            2: (199, -319),
        },
        0x014A: { # Ŋ: above and below on the counter's midline (de-slanted 337, y 100-450), carried to each anchor's
                  # height at the slant, at the reference Y (2026-11-18). Above was the candidate (495, 850); below the
                  # designer's (364, -109), regular's, in the hook
            0: (518, 850),
            2: (270, -319),
        },
        0x01A2: { # Ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (622, 850),
            2: (351, -110),
        },
        0x01A3: { # ƣ gha: as in Gentium Plus and Charis SIL (2026-11-18): above at the centre of the whole
                  # letter (the anchor-model candidate), below at the baseline, midway between the bowl's left
                  # edge and the descending stem; no mark collides (test sheet tex/gha_anchor_test_sheet.pdf)
            0: (482, 645),
            2: (263, -110),
        },
        0x0153: { # œ: above over the stroke shared by o and e (2026-11-07), as the designer's œ in the other styles
                  # (regular 405 on 405, semibold 430 on 427, semibold italic 415 on 416); the designer's (480, 645) is æ's, 27 left
            0: (507, 645),
            2: (351, -110),  # under the same stroke (de-slanted 374), not the candidate's midpoint (329) (2026-12-25)
        },
        0x016B: { # u with macron
            0: (396, 785),  # translated from o with macron
        },
        0x0192: { # f with hook (florin); no designer anchors, stem ~19 deg
            0: (525, 890),  # mark axis 10 left of the apex centre (494) at the apex
            2: (14, -257),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; Y: its own, where its shallower hook ends; was (35, -257) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
        },
        0x01B1: { # Upsilon
            0: (513, 850), # italic lane
            2: (310, -110), # italic lane
        },
        0x01B2: { # V hook
            0: (506, 850), # italic lane
            2: (302, -110), # italic lane
        },
        0x01B5: { # Z stroke
            0: (489, 850), # italic lane
            2: (286, -110), # italic lane
        },
        0x01B7: { # Ezh: below at -319 as in the other styles: at the candidate's -296 five marks overlap
            2: (236, -319),
        },
        0x0268: { # ɨ: above on the stem's axis, over the dot, as i (2026-11-10): ɨ is i moved 14 right (stage 8, 93%), so i's
                  # (312, 810) + 14. The stage 6 lane (316) was pulled by the bar, which widens the advance by 12
            0: (326, 810),
        },
        # Redrawn derived letters that cannot inherit by outline match: anchors on the geometric centre of their major
        # strokes, measured in sheared coordinates and carried up the slant to the anchor's height (2026-11-10)
        0x0289: { # ʉ: midline of the two stems (264.5 at y 0, below the bar); the stage 6 lane was pulled by the bar
            0: (402, 645),
            2: (241, -110),
        },
        0x027D: { # ɽ: above midway between the stem (127) and the ball (317); the left slab serif and the tail do not count
            0: (359, 645),
        },
        0x0290: { # ʐ: above on the midline of the top bar (63..371); the hook does not count
            0: (354, 645),
        },
        0x0291: { # ʑ: above on the midline of the top bar (62..372); the curl does not count
            0: (354, 645),
        },
        0x0237: { # ȷ dotless j: above on the stem's midline, as j (2026-11-07): j takes this dotless form before nearly every above mark; the designer's (140, 645) was regular's, unslanted, 143 left
            0: (270, 645),  # 2026-11-12: X on the axis of the dot of j (stem-axis rule, stage 7b, which sets it over this value), was 283
            2: (-11, -319),  # below: the counter apex, the lowest point of the hook's upper edge, left of the stem, carried to the anchor's height at the style's slant, as f; was (70, -281) (tex/f_dot_below_test_sheet.pdf, 2026-12-22)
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
            2: (161, -110),  # below under the lowest point of the bowl, as ə (2026-11-07)
        },
        0x025C: { # ɜ reversed open e
            2: (143, -110),  # below under the lowest point of the bowl, as ə (2026-11-07)
        },
        0x0234: { # ȴ l with curl
            2: (91, -214),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026D: { # ɭ l with retroflex hook
            0: (312, 890),  # above over the stem midline, as l should be (l itself is 20 left of its stem) (2026-11-07)
            2: (61, -287),  # below: under the stem side of the tail, where l's stem would put it: l's own below anchor is under its curled foot (2026-12-27), which this letter does not have
        },
        0x026E: { # ɮ: below ʒ's below anchor (130) + the shift of the ezh (+77 at its bowl; redrawn, 77-106), as regular (2026-11-07)
            2: (207, -319),
        },
        0x0270: { # ɰ turned m with long leg: under the middle stem (2026-11-06); width differs from ɯ, so not derived.
                   # X = middle-stem centre + Y tan 12; Y = ɯ's candidate (same arches); no below mark collides
            2: (362, -123),
        },
        0x0276: { # ɶ: above over the stroke shared by the o and the E, regular's method (2026-11-07)
            0: (468, 645),
            2: (308, -110),  # below under the stroke shared with the E, as regular (2026-11-07)
        },
        0x0279: { # ɹ: above over the stem top, regular's method (2026-11-07)
            0: (275, 645),
        },
        0x027A: { # ɺ: above over the stem at the ascender reference, as regular (2026-11-07)
            0: (456, 890),
        },
        0x027B: { # ɻ turned r with hook
            0: (389, 645),  # above over the stem midline, as ɹ; not inherited (stem match 58%), the candidate (352) was 37 left (2026-11-07)
        },
        0x027C: { # ɼ r with long leg: below on the stem's axis, at the descender reference
            2: (53, -319),
        },
        0x027E: { # ɾ: below under the stem, as r (2026-11-07)
            2: (104, -110),
        },
        0x0280: { # ʀ: above as R: R's patched offset from the centre of its upper ink, scaled by the widths, regular's method (2026-11-07)
            0: (346, 645),
        },
        0x0283: { # ʃ: below under the stem, at the descender reference (2026-11-07)
            2: (61, -319),
        },
        0x028C: { # ʌ: below centre of the gap between the feet, as regular (2026-11-07)
            2: (210, -110),
        },
        0x028D: { # ʍ turned w: below centred on the middle foot, not the bbox midpoint
            2: (361, -110),
        },
        0x028E: { # ʎ turned y: X at the centre of the turned V: midpoint of the feet's outer edges at the baseline (across the slant), carried at the slant to the anchor's height (2026-11-21; above unchanged, below was the candidate 231)
            0: (442, 890),  # ascender reference
            2: (229, -110),
        },
        0x0293: { # ʓ ezh with curl
            2: (133, -399),  # below: ymin -312 minus the descender clearance (87), no overshoot correction (the curl is sharp); X the candidate's (ʒ matches 26-35%) (2026-11-07)
        },
        0x0294: { # glottal stop, top 672: above the capline
            0: (376, 867), # 850 + 27 - 10 (bowl overshoot); x = W/2 + Y tan 12
        },
        0x0295: { # pharyngeal, top 683: above the capline
            0: (379, 878), # 850 + 38 - 10 (bowl overshoot); x = W/2 + Y tan 12
        },
        0x0299: { # ʙ: above as B: B's patched offset from the centre of its upper ink, scaled by the widths, regular's method (2026-11-07)
            0: (371, 645),
        },
        0x029F: { # ʟ: above over the stem, as L, regular's method (2026-11-07)
            0: (277, 645),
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
        "uni027F.desc": {  # ɿ with descender, U+E27F, added in stage 2 (2026-11-09): below under the stem's centre
                            # (stem 109-181 at y -319) at the descender reference, as q; above is inherited from ɿ in stage 8
            2: (145, -319),
        },
    },
}
