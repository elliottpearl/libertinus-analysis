"""
Stage 1 of the patch: the designer's base anchors it deletes, and the ones the anchor audit flags that it keeps.

DELETE: style -> glyph name -> anchor class -> ((x, y), reason). Stage 1 deletes each listed anchor,
always, and raises if the font has no such anchor or has it at other coordinates (an upstream change to
review). Later stages set the anchor again (a candidate, a curated or an inherited anchor); a deletion
does not say which. The reason says only what is wrong with the designer's anchor, from the vocabulary
below where it fits, or that a later rule sets the anchor whatever the designer's was (STEM_AXIS,
INHERITED).

A copied anchor (REGULAR_COPY, copied()) is deleted even where the model puts its own at the same place
(decided 2026-12-31): the designer's is good there only by accident, and the provenance file then names the
stage that sets the anchor, not the designer.

KEEP: the same shape; the reason says why the designer's anchor is right. It matters only with
DELETE_BAD_ANCHORS on in font_patching.py, when stage 1 also deletes the anchor audit's "bad" anchors
(data/fontanchors_audit/{style}.py), except these.

Anchor classes: 0 above, 2 below; 4 and 5 are ogonek and cedilla (regular ʅ only).
"""

ASCENDER = "ascender reference preferred"
BASELINE_ON_DESCENDER = "baseline reference on a descender letter"
BELOW_CAPITAL = "below the capital reference"
OFF_REFERENCE = "on no reference line"
FULL_DESCENDER = "full-descender reference on a letter that is not one"
DOT_CLEARANCE = "below the dot's clearance"
OFF_VERTEX = "off the letter's vertex (V), the middle between its two (W) or its apex (A)"
INSIDE = "inside the letter"
INSIDE_HOOK = "inside the hook"
SWAPPED = "above and below swapped"
OFF_STEM_AXIS = "off the stem's axis"
OFF_CENTRE = "off the letter's centre"
OFF_PRECOMPOSED = "off the marks of its own precomposed letters"
REGULAR_COPY = "regular's anchor, copied"
SLANT_NO_K = "set with the slant, without K"
TURNED = "the unturned letter's anchor, kept through the turn"
REDRAWN = "placed for the designer's outline, which stage 2 redraws"
UNREVIEWED = "no defect found; to review"
# Not a defect: a later rule sets the anchor whatever the designer's was
STEM_AXIS = "set by the stem-axis rule"                 # stage 7b; X only, so Y must already be right
INHERITED = "set by inheritance from its base letter"   # stage 8 (derived letters) or 9 (precomposed)


def copied(letter):
    return f"{letter}'s anchor, copied"


DELETE = {
    "regular": {
        "uni0268": {0: ((155, 795), INHERITED)},  # ɨ
        "r": {2: ((135, -110), STEM_AXIS)},  # r
        "f": {2: ((132, -110), STEM_AXIS)},  # f
        "q": {2: ((348, -319), "under neither the stem nor the letter's middle")},  # q
        "iogonek": {0: ((132, 825), INHERITED)},  # į
        "uni1ECB": {0: ((132, 775), INHERITED)},  # ị
        "uni0237": {0: ((140, 645), OFF_STEM_AXIS)},  # ȷ
        "N": {0: ((346, 850), OFF_CENTRE)},  # N
        "W": {0: ((450, 850), OFF_CENTRE)},  # W
        "F": {0: ((284, 850), OFF_CENTRE), 2: ((209, -110), STEM_AXIS)},  # F
        "h": {0: ((299, 645), ASCENDER)},  # h
        "k": {0: ((306, 784), ASCENDER), 2: ((290, -214), OFF_REFERENCE)},  # k
        "thorn": {0: ((278, 646), ASCENDER)},  # þ
        "d": {0: ((218, 645), ASCENDER)},  # d (overruled by a curated anchor until 2026-12-17)
        "Eng": {2: ((353, -109), BASELINE_ON_DESCENDER)},  # Ŋ
        "uni024A": {2: ((350, -113), BASELINE_ON_DESCENDER)},  # Ɋ
        "uni2C6C": {2: ((204, -111), BASELINE_ON_DESCENDER)},  # ⱬ
        "uni01A2": {0: ((359, 804), BELOW_CAPITAL)},  # Ƣ
        "uni01A3": {0: ((356, 646), OFF_CENTRE)},  # ƣ
        "uni025C": {2: ((184, -114), OFF_CENTRE)},  # ɜ
        "uni0194": {0: ((331, 805), BELOW_CAPITAL)},  # Ɣ
        "uni019C": {0: ((431, 801), BELOW_CAPITAL), 2: ((450, -108), OFF_CENTRE)},  # Ɯ
        "uni0263": {2: ((251, -277), OFF_REFERENCE)},  # ɣ
        "J": {2: ((109, -319), FULL_DESCENDER)},  # J
        "i": {0: ((137, 795), DOT_CLEARANCE), 2: ((136, -110), STEM_AXIS)},  # i
        "beta": {2: ((275, -114), INSIDE)},  # β
        "uni0267": {0: ((299, 565), INSIDE_HOOK), 2: ((240, -114), BASELINE_ON_DESCENDER)},  # ɧ
        "uni02AE": {0: ((278, -214), SWAPPED), 2: ((318, 542), SWAPPED)},  # ʮ
        "uni02AF": {0: ((278, -214), SWAPPED), 2: ((318, 542), SWAPPED)},  # ʯ
        "uni2132": {0: ((201, -203), SWAPPED), 2: ((276, 757), SWAPPED)},  # Ⅎ
        "uni026F": {0: ((407, 645), OFF_STEM_AXIS), 2: ((410, -114), OFF_STEM_AXIS)},  # ɯ
        "uni0250": {0: ((228, 645), OFF_CENTRE), 2: ((229, -114), OFF_CENTRE)},  # ɐ
        "uni0251": {0: ((228, 645), OFF_CENTRE)},  # ɑ
        "uni0252": {0: ((264, 645), OFF_CENTRE), 2: ((259, -114), OFF_CENTRE)},  # ɒ
        "uni027A": {2: ((203, -114), OFF_CENTRE)},  # ɺ
        "uni1EFA": {0: ((276, 804), OFF_CENTRE)},  # Ỻ
        "R": {2: ((258, -110), OFF_PRECOMPOSED)},  # R
        "w": {0: ((345, 646), OFF_PRECOMPOSED), 2: ((352, -110), OFF_PRECOMPOSED)},  # w
        "uni0279": {2: ((190, -114), TURNED)},  # ɹ
        "c": {2: ((236, -110), UNREVIEWED)},  # c
        "m": {2: ((408, -110), STEM_AXIS)},  # m
        "dotlessi": {0: ((132, 645), STEM_AXIS), 2: ((139, -108), STEM_AXIS)},  # ı
        "uni026A": {0: ((133, 645), STEM_AXIS), 2: ((139, -114), STEM_AXIS)},  # ɪ
        "Ccedilla": {0: ((371, 850), INHERITED)},  # Ç
        "Egrave": {2: ((279, -107), INHERITED)},  # È
        "Eacute": {2: ((279, -107), INHERITED)},  # É
        "Ecircumflex": {2: ((279, -107), INHERITED)},  # Ê
        "Edieresis": {2: ((279, -107), INHERITED)},  # Ë
        "ccedilla": {0: ((255, 834), INHERITED)},  # ç
        "Aogonek": {0: ((365, 850), INHERITED)},  # Ą
        "ccircumflex": {2: ((236, -110), INHERITED)},  # ĉ
        "cdotaccent": {2: ((236, -110), INHERITED)},  # ċ
        "ccaron": {2: ((236, -110), INHERITED)},  # č
        "emacron": {2: ((236, -110), INHERITED)},  # ē
        "ebreve": {2: ((236, -110), INHERITED)},  # ĕ
        "Edotaccent": {2: ((279, -110), INHERITED)},  # Ė
        "edotaccent": {2: ((236, -110), INHERITED)},  # ė
        "Eogonek": {0: ((273, 850), INHERITED)},  # Ę
        "eogonek": {0: ((231, 645), INHERITED)},  # ę
        "itilde": {2: ((136, -110), INHERITED)},  # ĩ
        "Iogonek": {0: ((146, 850), INHERITED)},  # Į
        "scaron": {2: ((183, -110), INHERITED)},  # š
        "uni018A": {0: ((306, 805), INHERITED)},  # Ɗ
        "oslashacute": {2: ((243, -110), INHERITED)},  # ǿ
        "uni0228": {0: ((273, 850), INHERITED)},  # Ȩ
        "uni0229": {0: ((224, 645), INHERITED)},  # ȩ
        "uni025F": {2: ((196, -110), INHERITED)},  # ɟ
        "uni0266": {0: ((299, 565), INHERITED), 2: ((240, -114), INHERITED)},  # ɦ
        "uni027B": {2: ((196, -110), INHERITED)},  # ɻ
        "uni027C": {0: ((222, 703), INHERITED)},  # ɼ
        "uni027D": {2: ((196, -110), INHERITED)},  # ɽ
        "uni0284": {0: ((209, 645), INHERITED)},  # ʄ
        "uni0285": {0: ((209, 645), INHERITED), 2: ((196, -110), copied("a")), 4: ((410, 16), REDRAWN), 5: ((167, -3), REDRAWN)},  # ʅ
        "uni0286": {2: ((196, -110), INHERITED)},  # ʆ
        "uni0288": {2: ((196, -110), INHERITED)},  # ʈ
        "uni0290": {2: ((196, -110), INHERITED)},  # ʐ
        "uni0291": {2: ((196, -110), INHERITED)},  # ʑ
        "uni0293": {0: ((209, 645), copied("a")), 2: ((196, -110), INHERITED)},  # ʓ
        "uni1E19": {0: ((231, 645), INHERITED)},  # ḙ
        "uni1E1B": {0: ((231, 645), INHERITED)},  # ḛ
        "uni1E2C": {0: ((146, 850), INHERITED)},  # Ḭ
        "uni1EB9": {0: ((231, 645), INHERITED)},  # ẹ
        "uni1ECA": {0: ((146, 850), INHERITED)},  # Ị
        "uni1ECD": {0: ((231, 645), INHERITED)},  # ọ
        "Thorn": {0: ((281, 850), copied("E"))},  # Þ
        "uni0195": {0: ((299, 645), copied("h")), 2: ((259, -111), copied("h"))},  # ƕ
        "uni025B": {0: ((209, 645), copied("a")), 2: ((212, -114), "copied, shared with ɑ ɓ ɕ ɖ ɗ ɘ")},  # ɛ
        "uni025D": {0: ((209, 645), copied("a"))},  # ɝ
        "uni0270": {0: ((209, 645), copied("a"))},  # ɰ
        "uni0274": {0: ((209, 645), copied("a"))},  # ɴ
        "uni0277": {0: ((209, 645), copied("a"))},  # ɷ
        "uni0278": {0: ((209, 645), copied("a")), 2: ((196, -110), copied("a"))},  # ɸ
        "uni027E": {0: ((209, 645), copied("a")), 2: ((196, -110), copied("a"))},  # ɾ
        "uni027F": {0: ((209, 645), copied("a"))},  # ɿ
        "uni0280": {2: ((196, -110), copied("a"))},  # ʀ
        "uni0281": {0: ((209, 645), copied("a")), 2: ((196, -110), copied("a"))},  # ʁ
        "uni0283": {0: ((209, 645), copied("a"))},  # ʃ
        "uni0287": {0: ((209, 645), copied("a")), 2: ((196, -110), copied("a"))},  # ʇ
        "uni028A": {0: ((209, 645), copied("a")), 2: ((258, -114), OFF_CENTRE)},  # ʊ
        "uni028C": {0: ((209, 645), copied("a"))},  # ʌ
        "uni028D": {0: ((209, 645), copied("a"))},  # ʍ
        "uni028E": {2: ((196, -110), copied("a"))},  # ʎ
        "uni028F": {0: ((209, 645), copied("a"))},  # ʏ
        "uni0294": {0: ((209, 645), copied("a"))},  # ʔ
        "uni0295": {0: ((209, 645), copied("a"))},  # ʕ
        "uni0296": {0: ((209, 645), copied("a")), 2: ((196, -110), copied("a"))},  # ʖ
        "uni0297": {2: ((196, -110), copied("a"))},  # ʗ
        "uni0299": {0: ((209, 645), copied("a")), 2: ((196, -110), copied("a"))},  # ʙ
        "uni029C": {0: ((209, 645), copied("a"))},  # ʜ
        "uni029D": {2: ((196, -110), copied("a"))},  # ʝ
        "uni029F": {2: ((196, -110), copied("a"))},  # ʟ
        "p": {2: ((179, -319), "under neither the stem nor the letter's middle")},  # p
        "uni0265": {2: ((219, -129), "beside the stem's descender")},  # ɥ
        "K": {0: ((336, 850), OFF_CENTRE), 2: ((342, -110), OFF_CENTRE)},  # K
        "M": {0: ((431, 850), OFF_CENTRE)},  # M
        "Z": {2: ((287, -110), OFF_CENTRE)},  # Z
        "n": {2: ((265, -110), OFF_CENTRE)},  # n
        "s": {0: ((206, 645), OFF_CENTRE)},  # s
        "u": {2: ((239, -110), OFF_CENTRE)},  # u
        "z": {2: ((207, -110), OFF_CENTRE)},  # z
        # the plain letter's anchor has moved, and the designer's stayed 6 to 32 off it (2026-12-31)
        "ograve": {2: ((243, -110), INHERITED)},  # ò
        "oacute": {2: ((243, -110), INHERITED)},  # ó
        "ocircumflex": {2: ((243, -110), INHERITED)},  # ô
        "otilde": {2: ((243, -110), INHERITED)},  # õ
        "odieresis": {2: ((243, -110), INHERITED)},  # ö
        "amacron": {2: ((196, -108), INHERITED)},  # ā
        "aogonek": {0: ((209, 645), INHERITED)},  # ą
        "omacron": {2: ((243, -110), INHERITED)},  # ō
        "obreve": {2: ((243, -110), INHERITED)},  # ŏ
        "ohungarumlaut": {2: ((243, -110), INHERITED)},  # ő
        "umacron": {2: ((239, -110), INHERITED)},  # ū
        "ohorn": {2: ((243, -110), INHERITED)},  # ơ
        "uni020D": {2: ((243, -110), INHERITED)},  # ȍ
        "uni020F": {2: ((243, -110), INHERITED)},  # ȏ
        "uni022B": {2: ((243, -110), INHERITED)},  # ȫ
        "uni022D": {2: ((243, -110), INHERITED)},  # ȭ
        "uni022F": {2: ((243, -110), INHERITED)},  # ȯ
        "uni0231": {2: ((243, -110), INHERITED)},  # ȱ
        "uni1E73": {0: ((255, 645), INHERITED)},  # ṳ
    },
    "italic": {
        "r": {2: ((113, -110), STEM_AXIS)},  # r
        "q": {2: ((169, -110), BASELINE_ON_DESCENDER)},  # q
        "F": {2: ((131, -111), STEM_AXIS)},  # F
        "ae": {2: ((327, -109), REGULAR_COPY)},  # æ
        "uni0237": {0: ((140, 645), REGULAR_COPY)},  # ȷ
        "H": {2: ((320, -107), OFF_CENTRE)},  # H
        "E": {0: ((413, 850), OFF_CENTRE), 2: ((269, -107), OFF_CENTRE)},  # E
        "W": {0: ((610, 850), OFF_CENTRE), 2: ((439, -107), OFF_VERTEX)},  # W
        "P": {0: ((426, 850), "left of the middle of the upper ink")},  # P
        "A": {0: ((505, 850), OFF_VERTEX)},  # A
        "N": {0: ((476, 850), OFF_CENTRE), 2: ((328, -109), OFF_CENTRE)},  # N
        "l": {2: ((115, -107), STEM_AXIS)},  # l
        "d": {0: ((218, 645), ASCENDER)},  # d
        "h": {0: ((409, 645), ASCENDER)},  # h
        "k": {0: ((405, 646), ASCENDER)},  # k
        "thorn": {0: ((278, 646), ASCENDER)},  # þ
        "uni018C": {0: ((209, 650), ASCENDER)},  # ƌ
        "uni2C6A": {0: ((275, 646), ASCENDER)},  # ⱪ
        "p": {2: ((248, -110), BASELINE_ON_DESCENDER)},  # p
        "eng": {2: ((265, -111), BASELINE_ON_DESCENDER)},  # ŋ
        "uni019C": {0: ((431, 801), BELOW_CAPITAL), 2: ((450, -108), REGULAR_COPY)},  # Ɯ
        "uni0254": {0: ((322, 654), OFF_REFERENCE)},  # ɔ
        "uni025B": {0: ((322, 654), OFF_REFERENCE), 2: ((212, -114), REGULAR_COPY)},  # ɛ
        "J": {2: ((109, -319), FULL_DESCENDER)},  # J
        "beta": {2: ((275, -114), INSIDE)},  # β
        "uni0266": {0: ((299, 565), INSIDE_HOOK)},  # ɦ
        "uni02AE": {0: ((278, -214), SWAPPED), 2: ((318, 542), SWAPPED)},  # ʮ
        "uni02AF": {0: ((278, -214), SWAPPED), 2: ((318, 542), SWAPPED)},  # ʯ
        "i": {2: ((136, -107), OFF_STEM_AXIS)},  # i
        "uni0252": {2: ((243, -114), OFF_CENTRE)},  # ɒ
        "uni0265": {0: ((258, 645), OFF_CENTRE), 2: ((219, -129), "beside the stem's descender")},  # ɥ
        "w": {0: ((348, 646), REGULAR_COPY)},  # w
        "Eng": {0: ((346, 804), REGULAR_COPY), 2: ((364, -109), BASELINE_ON_DESCENDER)},  # Ŋ
        "uni0184": {0: ((267, 805), REGULAR_COPY)},  # Ƅ
        "uni01A3": {0: ((336, 646), OFF_CENTRE)},  # ƣ
        "uni025C": {2: ((184, -114), REGULAR_COPY)},  # ɜ
        "uni0194": {0: ((331, 805), REGULAR_COPY)},  # Ɣ
        "uni0199": {2: ((263, -107), REGULAR_COPY)},  # ƙ
        "uni01A2": {0: ((355, 804), REGULAR_COPY), 2: ((350, -113), REGULAR_COPY)},  # Ƣ: both 4 left of regular's
        "uni0250": {2: ((229, -114), REGULAR_COPY)},  # ɐ
        "uni025E": {2: ((256, -114), REGULAR_COPY)},  # ɞ
        "uni0262": {0: ((265, 645), REGULAR_COPY)},  # ɢ
        "uni026F": {0: ((407, 645), REGULAR_COPY), 2: ((410, -114), REGULAR_COPY)},  # ɯ
        "uni0271": {0: ((383, 645), REGULAR_COPY)},  # ɱ
        "uni027A": {2: ((203, -114), REGULAR_COPY)},  # ɺ
        "uni028A": {2: ((258, -114), REGULAR_COPY)},  # ʊ
        "uni028B": {0: ((259, 645), REGULAR_COPY)},  # ʋ
        "uni028F": {2: ((239, -107), REGULAR_COPY)},  # ʏ
        "uni0295": {2: ((230, -107), REGULAR_COPY)},  # ʕ
        "uni2C69": {0: ((336, 798), REGULAR_COPY)},  # Ⱪ
        "uni2C6B": {0: ((320, 803), REGULAR_COPY)},  # Ⱬ
        "uni2C6C": {0: ((218, 646), REGULAR_COPY), 2: ((204, -111), REGULAR_COPY)},  # ⱬ
        "uni0279": {2: ((190, -114), TURNED)},  # ɹ
        "dotlessi": {0: ((267, 645), STEM_AXIS), 2: ((139, -108), REGULAR_COPY)},  # ı
        "uni026A": {0: ((128, 645), STEM_AXIS), 2: ((139, -114), STEM_AXIS)},  # ɪ
        "uni018A": {0: ((306, 805), INHERITED), 2: ((369, -107), INHERITED)},  # Ɗ
        "Ohorn": {2: ((310, -113), INHERITED)},  # Ơ
        "ohorn": {2: ((186, -107), INHERITED)},  # ơ
        "Oslashacute": {2: ((310, -113), INHERITED)},  # Ǿ
        "oslashacute": {2: ((186, -107), INHERITED)},  # ǿ
        "uni024D": {0: ((312, 646), INHERITED), 2: ((113, -110), INHERITED)},  # ɍ
        "uni1E72": {0: ((346, 850), INHERITED)},  # Ṳ
        "uni1E73": {0: ((255, 646), INHERITED)},  # ṳ
        "uni0195": {0: ((299, 645), copied("h")), 2: ((259, -111), copied("h"))},  # ƕ
        "a": {2: ((174, -108), "under the bowl, not between the bowl and the stem")},  # a
        "U": {0: ((486, 850), OFF_CENTRE)},  # U
        "Y": {0: ((435, 850), OFF_CENTRE)},  # Y
        "L": {2: ((252, -110), OFF_CENTRE)},  # L
        "K": {0: ((466, 850), OFF_CENTRE)},  # K
        "M": {0: ((557, 850), OFF_CENTRE)},  # M
        "Z": {0: ((450, 850), OFF_CENTRE)},  # Z
        "s": {0: ((327, 645), OFF_CENTRE)},  # s
        "u": {2: ((226, -111), OFF_CENTRE)},  # u
        "y": {0: ((367, 644), OFF_CENTRE)},  # y
        "X": {0: ((482, 850), OFF_CENTRE)},  # X
        # the plain letter's anchor has moved, and the designer's stayed 6 to 32 off it (2026-12-31)
        "ograve": {2: ((186, -107), INHERITED)},  # ò
        "oacute": {2: ((186, -107), INHERITED)},  # ó
        "ocircumflex": {2: ((186, -107), INHERITED)},  # ô
        "otilde": {2: ((186, -107), INHERITED)},  # õ
        "odieresis": {2: ((186, -107), INHERITED)},  # ö
        "omacron": {2: ((186, -107), INHERITED)},  # ō
        "obreve": {2: ((186, -107), INHERITED)},  # ŏ
        "ohungarumlaut": {2: ((186, -107), INHERITED)},  # ő
        "uni020D": {2: ((186, -107), INHERITED)},  # ȍ
        "uni020F": {2: ((186, -107), INHERITED)},  # ȏ
        "uni022B": {2: ((186, -107), INHERITED)},  # ȫ
        "uni022D": {2: ((186, -107), INHERITED)},  # ȭ
        "uni022F": {2: ((186, -107), INHERITED)},  # ȯ
        "uni0231": {2: ((186, -107), INHERITED)},  # ȱ
    },
    "semibold": {
        "W": {2: ((470, -107), OFF_VERTEX)},  # W
        "X": {2: ((318, -107), OFF_CENTRE)},  # X
        "S": {0: ((252, 802), BELOW_CAPITAL)},  # S
        "J": {2: ((109, -319), FULL_DESCENDER)},  # J
        "i": {0: ((137, 795), DOT_CLEARANCE), 2: ((136, -107), STEM_AXIS)},  # i
        "uni026F": {0: ((377, 645), OFF_STEM_AXIS), 2: ((380, -114), OFF_STEM_AXIS)},  # ɯ
        "uni0250": {2: ((228, -114), OFF_CENTRE)},  # ɐ
        "uni025B": {0: ((229, 645), OFF_CENTRE)},  # ɛ
        "uni029C": {2: ((351, -110), OFF_CENTRE)},  # ʜ
        "n": {0: ((264, 646), OFF_PRECOMPOSED), 2: ((265, -111), OFF_CENTRE)},  # n
        "uni0279": {2: ((190, -114), TURNED)},  # ɹ
        "dotlessi": {0: ((151, 645), STEM_AXIS), 2: ((135, -108), STEM_AXIS)},  # ı
        "uni026A": {0: ((146, 645), STEM_AXIS), 2: ((156, -114), STEM_AXIS)},  # ɪ
        "uni1EE4": {0: ((362, 833), INHERITED)},  # Ụ
        "uni1EE5": {0: ((272, 646), INHERITED)},  # ụ
        "u": {2: ((248, -111), OFF_CENTRE)},  # u
    },
    "semibold_italic": {
        "uni0268": {0: ((137, 795), INHERITED)},  # ɨ
        "r": {2: ((135, -110), REGULAR_COPY)},  # r
        "q": {2: ((348, -319), REGULAR_COPY)},  # q
        "iogonek": {0: ((132, 775), INHERITED)},  # į
        "uni1ECB": {0: ((132, 775), INHERITED)},  # ị
        "uni0237": {0: ((140, 645), REGULAR_COPY)},  # ȷ
        "E": {0: ((273, 850), OFF_CENTRE), 2: ((279, -110), OFF_CENTRE)},  # E
        "l": {2: ((135, -110), REGULAR_COPY)},  # l
        "ae": {2: ((327, -109), REGULAR_COPY)},  # æ
        "d": {0: ((218, 645), ASCENDER)},  # d
        "h": {0: ((469, 645), ASCENDER)},  # h
        "k": {0: ((306, 784), ASCENDER), 2: ((290, -214), OFF_REFERENCE)},  # k
        "thorn": {0: ((278, 646), ASCENDER)},  # þ
        "uni2C6A": {0: ((275, 646), ASCENDER)},  # ⱪ
        "eng": {2: ((265, -111), BASELINE_ON_DESCENDER)},  # ŋ
        "uni2C6C": {2: ((204, -111), BASELINE_ON_DESCENDER)},  # ⱬ
        "uni01A3": {0: ((356, 646), REGULAR_COPY)},  # ƣ
        "uni0194": {0: ((331, 805), BELOW_CAPITAL)},  # Ɣ
        "uni019C": {0: ((431, 801), BELOW_CAPITAL), 2: ((450, -108), REGULAR_COPY)},  # Ɯ
        "i": {0: ((137, 795), DOT_CLEARANCE), 2: ((136, -110), OFF_STEM_AXIS)},  # i
        "beta": {2: ((275, -114), INSIDE)},  # β
        "uni0266": {0: ((299, 565), INSIDE_HOOK)},  # ɦ
        "uni0267": {0: ((299, 565), INSIDE_HOOK), 2: ((240, -114), BASELINE_ON_DESCENDER)},  # ɧ
        "uni02AE": {0: ((278, -214), SWAPPED), 2: ((318, 542), SWAPPED)},  # ʮ
        "uni02AF": {0: ((278, -214), SWAPPED), 2: ((318, 542), SWAPPED)},  # ʯ
        "uni026F": {0: ((407, 645), OFF_STEM_AXIS), 2: ((410, -114), OFF_STEM_AXIS)},  # ɯ
        "K": {0: ((336, 850), OFF_PRECOMPOSED)},  # K
        "N": {0: ((346, 850), OFF_PRECOMPOSED)},  # N
        "n": {0: ((264, 646), OFF_PRECOMPOSED), 2: ((265, -110), OFF_PRECOMPOSED)},  # n
        "t": {2: ((133, -107), OFF_PRECOMPOSED)},  # t
        "u": {2: ((239, -110), OFF_PRECOMPOSED)},  # u
        "A": {0: ((354, 850), REGULAR_COPY), 2: ((308, -110), REGULAR_COPY)},  # A
        "P": {0: ((316, 850), "right of the middle of the upper ink")},  # P
        "V": {0: ((336, 850), REGULAR_COPY), 2: ((318, -110), REGULAR_COPY)},  # V
        "Y": {0: ((295, 850), REGULAR_COPY)},  # Y
        "F": {0: ((276, 850), OFF_CENTRE), 2: ((201, -110), STEM_AXIS)},  # F
        "W": {2: ((479, -110), REGULAR_COPY)},  # W
        "H": {0: ((361, 850), REGULAR_COPY)},  # H
        "O": {0: ((335, 850), REGULAR_COPY)},  # O
        "Q": {0: ((348, 850), REGULAR_COPY)},  # Q
        "R": {2: ((258, -110), REGULAR_COPY)},  # R
        "b": {2: ((234, -110), REGULAR_COPY)},  # b
        "y": {0: ((262, 645), REGULAR_COPY)},  # y
        "Eng": {0: ((359, 804), REGULAR_COPY), 2: ((373, -109), BASELINE_ON_DESCENDER)},  # Ŋ
        "uni0184": {0: ((267, 805), REGULAR_COPY)},  # Ƅ
        "uni01A2": {0: ((359, 804), REGULAR_COPY)},  # Ƣ
        "uni0252": {0: ((264, 645), REGULAR_COPY)},  # ɒ
        "uni025B": {0: ((209, 645), REGULAR_COPY), 2: ((212, -114), REGULAR_COPY)},  # ɛ
        "uni027A": {2: ((203, -114), REGULAR_COPY)},  # ɺ
        "uni0292": {0: ((218, 646), REGULAR_COPY)},  # ʒ
        "uni2C69": {0: ((336, 798), REGULAR_COPY)},  # Ⱪ
        "uni2C6B": {0: ((320, 803), REGULAR_COPY)},  # Ⱬ
        "J": {0: ((432, 850), SLANT_NO_K), 2: ((109, -319), FULL_DESCENDER)},  # J
        "a": {0: ((379, 645), SLANT_NO_K), 2: ((196, -110), REGULAR_COPY)},  # a
        "s": {0: ((326, 645), SLANT_NO_K)},  # s
        "uni0279": {2: ((190, -114), TURNED)},  # ɹ
        "uni025C": {0: ((194, 645), REGULAR_COPY), 2: ((184, -114), REGULAR_COPY)},  # ɜ: above, the candidate falls on the same place, by accident
        "uni028A": {2: ((258, -114), REGULAR_COPY)},  # ʊ
        "I": {0: ((150, 850), STEM_AXIS)},  # I
        "dotlessi": {0: ((132, 645), STEM_AXIS), 2: ((139, -108), OFF_STEM_AXIS)},  # ı
        "uni026A": {0: ((128, 645), STEM_AXIS), 2: ((139, -114), STEM_AXIS)},  # ɪ
        "Ccedilla": {0: ((371, 850), INHERITED)},  # Ç
        "ccedilla": {0: ((255, 834), INHERITED)},  # ç
        "amacron": {2: ((196, -108), INHERITED)},  # ā
        "Aogonek": {0: ((365, 850), INHERITED)},  # Ą
        "aogonek": {0: ((209, 645), INHERITED)},  # ą
        "emacron": {2: ((236, -110), INHERITED)},  # ē
        "ebreve": {2: ((236, -110), INHERITED)},  # ĕ
        "edotaccent": {2: ((236, -110), INHERITED)},  # ė
        "eogonek": {0: ((231, 645), INHERITED)},  # ę
        "itilde": {2: ((136, -110), INHERITED)},  # ĩ
        "Iogonek": {0: ((146, 850), INHERITED)},  # Į
        "Ohungarumlaut": {2: ((350, -110), INHERITED)},  # Ő
        "scaron": {2: ((183, -110), INHERITED)},  # š
        "umacron": {2: ((239, -110), INHERITED)},  # ū
        "uni0181": {0: ((327, 805), INHERITED)},  # Ɓ
        "uni018A": {0: ((306, 805), INHERITED), 2: ((369, -107), INHERITED)},  # Ɗ
        "ohorn": {2: ((243, -110), INHERITED)},  # ơ
        "uni01D1": {2: ((350, -110), INHERITED)},  # Ǒ
        "Oslashacute": {2: ((350, -110), INHERITED)},  # Ǿ
        "uni0228": {0: ((273, 850), INHERITED)},  # Ȩ
        "uni0229": {0: ((224, 645), INHERITED)},  # ȩ
        "uni022A": {2: ((350, -110), INHERITED)},  # Ȫ
        "uni1E19": {0: ((231, 645), INHERITED)},  # ḙ
        "uni1E1B": {0: ((231, 645), INHERITED)},  # ḛ
        "uni1E2C": {0: ((146, 850), INHERITED)},  # Ḭ
        "uni1E72": {0: ((346, 850), INHERITED)},  # Ṳ
        "uni1EB9": {0: ((231, 645), INHERITED)},  # ẹ
        "uni1ECA": {0: ((146, 850), INHERITED)},  # Ị
        "uni1ECD": {0: ((231, 645), INHERITED)},  # ọ
        "uni0195": {0: ((299, 645), copied("h")), 2: ((259, -111), copied("h"))},  # ƕ
        "g": {0: ((291, 645), "right of the upper bowl")},  # g
        "p": {2: ((179, -319), "under neither the stem nor the letter's middle")},  # p
        "uni0265": {2: ((219, -129), "beside the stem's descender")},  # ɥ
        "L": {2: ((260, -110), OFF_CENTRE)},  # L
        "S": {2: ((234, -110), REGULAR_COPY)},  # S
        "z": {2: ((207, -110), REGULAR_COPY)},  # z
        "X": {0: ((332, 850), REGULAR_COPY)},  # X
        "v": {0: ((256, 646), REGULAR_COPY)},  # v
        # the plain letter's anchor has moved, and the designer's stayed 6 to 32 off it (2026-12-31)
        "Ograve": {2: ((350, -110), INHERITED)},  # Ò
        "Oacute": {2: ((350, -110), INHERITED)},  # Ó
        "Ocircumflex": {2: ((350, -110), INHERITED)},  # Ô
        "Otilde": {2: ((350, -110), INHERITED)},  # Õ
        "Odieresis": {2: ((350, -110), INHERITED)},  # Ö
        "ccircumflex": {2: ((236, -110), INHERITED)},  # ĉ
        "cdotaccent": {2: ((236, -110), INHERITED)},  # ċ
        "ccaron": {2: ((236, -110), INHERITED)},  # č
        "Omacron": {2: ((350, -110), INHERITED)},  # Ō
        "Obreve": {2: ((350, -110), INHERITED)},  # Ŏ
        "Ohorn": {2: ((350, -110), INHERITED)},  # Ơ
        "uni020C": {2: ((350, -110), INHERITED)},  # Ȍ
        "uni020E": {2: ((350, -110), INHERITED)},  # Ȏ
        "uni022C": {2: ((350, -110), INHERITED)},  # Ȭ
        "uni022E": {2: ((350, -110), INHERITED)},  # Ȯ
        "uni0230": {2: ((350, -110), INHERITED)},  # Ȱ
        "uni1E73": {0: ((255, 645), INHERITED)},  # ṳ
    },
}

KEEP = {
    "regular": {
        "y": {2: ((242, -319), "under the vertex")},  # y
        "uni0269": {2: ((153, -114), "on the stem's axis")},  # ɩ
        "uni027F": {2: ((196, -110), "a baseline ɿ takes a below anchor not under its stem")},  # ɿ
        "uni029B": {0: ((209, 645), "only the rare double overline touches the hook")},  # ʛ
    },
    "italic": {
        "R": {2: ((248, -111), "left of the middle of the feet, along the slant, as in the comparison fonts")},  # R
        "K": {2: ((292, -110), "at the middle of the feet, along the slant, as in the comparison fonts")},  # K
        "A": {2: ((308, -108), "at the middle of the feet, along the slant, as in the comparison fonts")},  # A
        "h": {2: ((229, -111), "left of the middle of the feet, along the slant, as in the comparison fonts")},  # h
        "k": {2: ((223, -107), "left of the middle of the feet, along the slant, as in the comparison fonts")},  # k
        "n": {2: ((235, -111), "left of the middle of the feet, along the slant, as in the comparison fonts")},  # n
        "B": {0: ((447, 850), "the audit's flag rests only on Ḃ, whose dot is placed by hand")},  # B
        "g": {2: ((197, -319), "a little right of the lower loop's centre, as in every style")},  # g
        "p": {0: ((411, 646), "on the x-height reference, over the bowl")},  # p
        "w": {2: ((355, -110), "near the midpoint of the baseline vertices")},  # w
        "uni0269": {2: ((153, -114), "on the stem's axis")},  # ɩ
    },
    "semibold": {
        "J": {0: ((203, 806), "reviewed by eye; marks look right")},  # J
        "R": {2: ((292, -111), "reviewed by eye; Ṛ's dot agrees")},  # R
        "g": {2: ((229, -319), "a little right of the lower loop's centre, as in every style")},  # g
        "uni0237": {0: ((163, 645), "centred on the stroke")},  # ȷ
    },
    "semibold_italic": {
        "K": {2: ((342, -110), "left of the middle of the feet, along the slant, as in the comparison fonts")},  # K
        "h": {2: ((272, -110), "left of the middle of the feet, along the slant, as in the comparison fonts")},  # h
        "B": {0: ((267, 850), "over the upper bowl")},  # B
        "R": {0: ((269, 850), "reviewed by eye; marks look right")},  # R
        "g": {2: ((199, -319), "a little right of the lower loop's centre, as in every style")},  # g
        "p": {0: ((271, 646), "on the x-height reference, over the bowl")},  # p
        "q": {0: ((238, 645), "reviewed by eye; marks look right")},  # q
        "w": {2: ((352, -110), "near the midpoint of the baseline vertices")},  # w
        "y": {2: ((242, -319), "under the vertex")},  # y
        "uni0269": {2: ((153, -114), "on the stem's axis")},  # ɩ
        "uni2C6C": {0: ((218, 646), "reviewed by eye; marks look right")},  # ⱬ
    },
}
