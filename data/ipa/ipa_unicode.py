"""
ipa_unicode.py

Base and mark groups of Unicode characters for IPA and linguistic notation.

Includes:
- IPA and extended Latin base characters, in groups
- all combining marks, in groups
- marks and bases requiring anchors
- labels for use in LaTeX documents
- anchor class indices used by Libertinus (shared across all styles)

Loaded by `src/libertinus_analysis/ipa_loader.py'.

The dict of marks and their bases requiring anchors, `MARK_BASE`, 
was developed iteratively from a dict, `ipa_diacritic_bases`,
by asking several LLMs to suggest base subgroups used with 
combining marks for notation in lingistics. 
See Git history for the development path.
The idea is to identify all combining marks with their bases in notation
in linguistics, but omit marks that always have precomposed characters 
for their expected base and mark combinations, such as the Vietnamse horn.
Of course, anchors and combining marks may be useful to build precomposed
glyphs during the design stage of the font, but that is not my concern.
"""

def uniq(*groups):
    """Return a sorted, deduplicated list of codepoints."""
    out = set()
    for g in groups:
        out.update(g)
    return sorted(out)

# Bases
# Catalog of all bases for marks

# Latin (count: 74?)
BASE_LATIN = [
    # Basic Latin A–Z, a–z
    0x0041,0x0042,0x0043,0x0044,0x0045,0x0046,0x0047,0x0048,0x0049,0x004A,
    0x004B,0x004C,0x004D,0x004E,0x004F,0x0050,0x0051,0x0052,0x0053,0x0054,
    0x0055,0x0056,0x0057,0x0058,0x0059,0x005A,
    0x0061,0x0062,0x0063,0x0064,0x0065,0x0066,0x0067,0x0068,0x0069,0x006A,
    0x006B,0x006C,0x006D,0x006E,0x006F,0x0070,0x0071,0x0072,0x0073,0x0074,
    0x0075,0x0076,0x0077,0x0078,0x0079,0x007A,
    # Ligatures and special bases
    0x00C6,0x00E6,      # Æ æ
    0x0152,0x0153,      # Œ œ
    0x00D8,0x00F8,      # Ø ø
    0x00D0,0x00F0,      # Ð ð
    0x00DE,0x00FE,      # Þ þ
    0x00DF,             # ß
    0x014B,             # ŋ eng
    0x017F,             # ſ
    # Alphabetic bases without diacritics
    0x0110,0x0111,      # D with stroke
    0x0126,0x0127,      # H with stroke
    0x0131,             # dotless i
    0x0237,             # dotless j
    # 0x0132,0x0133,      # IJ ij
    0x0141,0x0142,      # L with stroke
    0x0181,0x0182,      # Africanist Latin consonants
    # Latin capitals added 2026-11-08 (their designer anchors were wrong; stage 6 fills them)
    0x014A,0x0184,0x01A2,0x024A,0x1EFA,0x2C69,0x2C6B,  # Ŋ Ƅ Ƣ Ɋ Ỻ Ⱪ Ⱬ
    0x2132,             # Ⅎ turned F
    0x2C6F,0x0245,      # Ɐ Ʌ turned A and V: stage 6 gives them the candidate, as turned letters (2026-11-14)
    0xAB64,0x2C7B,      # ꭤ ⱻ inverted alpha, turned small capital E: approved drafts in every style; stage 6 gives them the candidate, as turned letters (2026-11-14)
    0x1EFB,             # ỻ: no designer anchors; the candidate centres them between the l's, as Gentium and Noto do (2026-11-14)
    0x2C64,             # Ɽ R with tail: no designer anchors; stage 6 gives them (2026-11-10)
    0x01DD,             # ǝ turned e (African orthographies): no designer anchor below in any style, none at all in semibold; stage 6 fills the gaps (2026-12-04)
    # Letters with a stroke, bar or middle dot, derived in stage 8 (2026-11-11); stage 6 fills
    # what stage 8 cannot (a style where the letter was redrawn)
    0x013F,0x0140,      # Ŀ ŀ
    0x2C62,             # Ɫ (ɫ is in BASE_IPA)
    0x019A,0x023D,0x2C60,0x2C61,  # ƚ Ƚ Ⱡ ⱡ
    0x0166,0x0167,0x023E,0x2C66,  # Ŧ ŧ Ⱦ ⱦ
    0x01E4,0x01E5,      # Ǥ ǥ
    0x023A,0x2C65,      # Ⱥ ⱥ
    0x023B,0x023C,0xA793,  # Ȼ ȼ ꞓ
    0x0243,0x0180,      # Ƀ ƀ
    0x0244,             # Ʉ (2026-11-14)
    0x0246,0x0247,      # Ɇ ɇ
    0x0248,0x0249,      # Ɉ ɉ
    0x024C,0x024D,      # Ɍ ɍ
    0x024E,0x024F,      # Ɏ ɏ
    0x2C63,             # Ᵽ
    0x01B5,0x01B6,      # Ƶ ƶ
    0x1E9C,0x1E9D,      # ẜ ẝ
    0xA765,             # ꝥ
    # Letters with a hook, tail, curl, topbar or descender, derived in stage 8 (2026-11-11, "Group 4")
    0x01A4,0x01AC,0x01AE,  # Ƥ Ƭ Ʈ
    0x0183,0x018C,      # ƃ ƌ topbar
    0x01B3,0x01B4,      # Ƴ ƴ
    0x2C67,0x2C68,0x2C6A,0x2C6C,  # Ⱨ ⱨ ⱪ ⱬ descender
    0x2C6E,             # Ɱ
    0x1E9A,0x1EFF,0xAB52,  # ẚ ỿ ꭒ
]

# IPA (count: ?)
BASE_IPA = [
    # Latin Extended IPA-like (vowels, consonants, modifiers)
    0x0186,0x0187,0x0189,0x018A,0x018B,0x018E,0x018F,0x0190,0x0191,0x0192,
    0x0193,0x0194,0x0196,0x0197,0x0198,0x019C,0x019D,0x019F,0x01A9,0x01B7,  # 0x01A9 Esh added 2026-11-08
    0x02AE,0x02AF,  # turned h with fishhook (and tail), added 2026-11-08
    # Ligatures
    # 0x01AA,0x01BB,0x0184,0x018D,0x0195,0x029A,
    # Clicks
    # 0x01C0,0x01C1,0x01C2,0x01C3,0x0298,
    # Core IPA vowels
    0x0250,0x0251,0x0252,0x0253,0x0254,0x0255,0x0256,0x0257,0x0258,0x0259,
    0x025A,0x025B,0x025C,0x025D,0x025E,0x025F,
    # Core IPA consonants
    0x0260,0x0261,0x0262,0x0263,0x0264,0x0265,0x0266,0x0267,0x0268,0x0269,
    0x026A,0x026B,0x026C,0x026D,0x026E,0x026F,0x0270,0x0271,0x0272,0x0273,
    0x0274,0x0275,0x0276,0x0277,0x0278,0x0279,0x027A,0x027B,0x027C,0x027D,
    0x027E,0x027F,0x0280,0x0281,0x0282,0x0283,0x0284,0x0285,0x0286,0x0287,
    0x0288,0x0289,0x028A,0x028B,0x028C,0x028D,0x028E,0x028F,
    # IPA affricates, fricatives, ejectives, etc.
    0x0290,0x0291,0x0292,0x0293,0x0294,0x0295,0x0296,0x0297,0x0299,0x029B,
    0x029C,0x029D,
    0x02A1,0x02A2,  # ʡ ʢ epiglottal plosive and fricative, derived from ʔ ʕ in stage 8 (2026-11-11)
    0x0188,0x0199,0x01A5,0x01AB,0x01AD,0x02A0,  # ƈ ƙ ƥ ƫ ƭ ʠ: obsolete IPA, derived in stage 8 (2026-11-11)
    0x0221,0x0234,0x0235,0x0236,  # ȡ ȴ ȵ ȶ: Sinological curls, derived in stage 8 (2026-11-11)
    # 0x029E, 
    0x029F,
    # Greek letters used in IPA: β θ χ (Unicode has no Latin theta; the Latin beta U+A7B5 and
    # chi U+AB53 are for other orthographies, and IPA uses the Greek letters). θ and χ added 2026-11-09
    0x03B2, 0x03B8, 0x03C7,
    # Extended IPA / small caps / modifier-like bases
    # 0x1D00,0x1D01,0x1D02,0x1D03,0x1D04,0x1D05,0x1D06,0x1D07,0x1D08,0x1D09,
    # 0x1D0A,0x1D0B,0x1D0C,0x1D0D,0x1D0E,0x1D0F,0x1D10,0x1D11,0x1D12,0x1D13,
    # 0x1D14,0x1D15,
    # 0x1D16,0x1D17,0x1D18,0x1D19,0x1D1A,0x1D1B,0x1D1C,0x1D1D,0x1D1E,0x1D1F,
    # 0x1D20,0x1D21,0x1D22,0x1D23,0x1D24
]

"""
Modifiers and superscripts (count: 61)
    0x02B0,0x02B1,0x02B2,0x02B3,0x02B4,0x02B5,0x02B6,0x02B7,0x02B8,0x02E0,
    0x02E1,0x02E2,0x02E3,0x02E4,0x02C0,0x02C1,0x02C2,0x02C3,0x02C4,0x02C5,
    0x02D0,0x02D1,0x02D2,0x02D3,0x02D4,0x02D5,0x02D6,0x02D7,0x02DE,0x02DF,
    0x1D2C,0x1D2D,0x1D2E,0x1D2F,0x1D30,0x1D31,0x1D32,0x1D33,0x1D34,0x1D35,
    0x1D36,0x1D37,0x1D38,0x1D39,0x1D3A,0x1D3B,0x1D3C,0x1D3D,0x1D3E,0x1D3F,
    0x1D40,0x1D41,0x1D42,0x1D43,0x1D44,0x1D45,0x1D46,0x1D47,0x1D48,0x1D49,
    0x1D4A,0x1D4B,0x1D4C,0x1D4D,0x1D4E,0x1D4F,0x1D50,0x1D51,0x1D52,0x1D53,
    0x1D54,0x1D55,0x1D56,0x1D57,0x1D58,0x1D59,0x1D5A,0x1D5B,0x1D5C,0x1D5D,
    0x1D5E,0x1D5F,0x1D60,0x1D61
"""

# Superscript consonants (count: 25)
# Its combining marks: 
# dot above right (U+0358) and comma above right (U+0315) at anchor 1 (above-right);
# acute (U+0301) grave (U+0300) and circumflex (U+0302) at anchor 0 (above); 
# and right angle (U+031A) at anchor 3 (above-right)
BASE_SUPERSCRIPT_CONSONANT = [
    0x02B0,  # h                     , base_yMax
    0x02B1,  # h with hook           , base_yMax
    0x02B2,  # j (with dot)          , base_yMax
    0x02B3,  # r                     , superscript_meanline
    0x02B4,  # turned r              , superscript_meanline
    0x02B5,  # turned r w/ hook      , superscript_meanline
    0x02B6,  # inverted R            , superscript_meanline
    0x02B7,  # w                     , superscript_meanline
    0x02B8,  # y                     , superscript_meanline
    0x02E0,  # gamma ascender        , base_yMax
    0x02E1,  # l                     , base_yMax
    0x02E2,  # s                     , superscript_meanline
    0x02E3,  # x                     , superscript_meanline
    0x02E4,  # reversed glottal      , base_yMax
    0x1D47,  # b                     , base_yMax
    0x1D4F,  # k                     , base_yMax
    0x1D50,  # m                     , superscript_meanline
    0x1D56,  # p                     , superscript_meanline
    0x1D57,  # t                     , base_yMax
    0x1D5A,  # turned m              , superscript_meanline
    0x1D5B,  # v                     , superscript_meanline
    0x1D5C,  # hangar                , superscript_meanline
    0x1D5D,  # beta                  , base_yMax
    0x1D5E,  # gamma descender       , base_yMax
    0x1D5F,  # delta                 , base_yMax
]

# Greek (count: 48)
BASE_GREEK = [
    0x0391,0x0392,0x0393,0x0394,0x0395,0x0396,0x0397,0x0398,0x0399,0x039A,
    0x039B,0x039C,0x039D,0x039E,0x039F,0x03A0,0x03A1,0x03A3,0x03A4,0x03A5,
    0x03A6,0x03A7,0x03A8,0x03A9,
    0x03B1,0x03B2,0x03B3,0x03B4,0x03B5,0x03B6,0x03B7,0x03B8,0x03B9,0x03BA,
    0x03BB,0x03BC,0x03BD,0x03BE,0x03BF,0x03C0,0x03C1,0x03C3,0x03C4,0x03C5,
    0x03C6,0x03C7,0x03C8,0x03C9,
]

# Cyrillic (count: 66)
BASE_CYRILLIC = [
    0x0410,0x0411,0x0412,0x0413,0x0414,0x0415,0x0416,0x0417,0x0418,0x0419,
    0x041A,0x041B,0x041C,0x041D,0x041E,0x041F,0x0420,0x0421,0x0422,0x0423,
    0x0424,0x0425,0x0426,0x0427,0x0428,0x0429,0x042A,0x042B,0x042C,0x042D,
    0x042E,0x042F,
    0x0430,0x0431,0x0432,0x0433,0x0434,0x0435,0x0436,0x0437,0x0438,0x0439,
    0x043A,0x043B,0x043C,0x043D,0x043E,0x043F,0x0440,0x0441,0x0442,0x0443,
    0x0444,0x0445,0x0446,0x0447,0x0448,0x0449,0x044A,0x044B,0x044C,0x044D,
    0x044E,0x044F,
    0x0401,0x0451,  # Io
    0x0404,0x0454,  # Ukrainian Ye
    0x0407,0x0457,  # Yi
    0x040E,0x045E,  # Short U
    0x04D8,0x04D9,  # Schwa
    0x04E8,0x04E9,  # Barred O
    0x04BA,0x04BB,  # Bashkir Ha
    0x04C0,         # Palochka
    # 0x04CF          # Small palochka
]

PRECOMPOSED_CAPITAL_VOWELS = [
    0x00C0,0x00C1,0x00C2,0x00C3,0x00C4,0x00C5,0x00C8,0x00C9,0x00CA,0x00CB,
    0x00CC,0x00CD,0x00CE,0x00CF,0x00D2,0x00D3,0x00D4,0x00D5,0x00D6,0x00D9,
    0x00DA,0x00DB,0x00DC,0x0100,0x0102,0x0104,0x0112,0x0114,0x0116,0x0118,
    0x011A,0x0128,0x012A,0x012C,0x012E,0x0130,0x014C,0x014E,0x0150,0x0168,
    0x016A,0x016C,0x016E,0x0170,0x01CD,0x01CF,0x01D1,0x01D3,0x01D5,0x01D7,
    0x01D9,0x01DB,0x01DE,0x01E0,0x01EA,0x01EC,0x01FA,0x0200,0x0202,0x0204,
    0x0206,0x0208,0x020A,0x020C,0x020E,0x0214,0x0216,0x0226,0x0228,0x022A,
    0x022C,0x022E,0x1E00,0x1E14,0x1E16,0x1E18,0x1E1A,0x1E2C,0x1E2E,0x1E4C,
    0x1E4E,0x1E72,0x1E74,0x1E76,0x1E78,0x1E7A,0x1EA0,0x1EA2,0x1EA4,0x1EA6,
    0x1EA8,0x1EAA,0x1EAC,0x1EAE,0x1EB0,0x1EB2,0x1EB4,0x1EB6,0x1EB8,0x1EBA,
    0x1EBC,0x1EBE,0x1EC0,0x1EC2,0x1EC4,0x1EC6,0x1EC8,0x1ECA,0x1ECC,0x1ECE,
    0x1ED0,0x1ED2,0x1ED4,0x1ED6,0x1ED8,0x1EDA,0x1EDC,0x1EDE,0x1EE0,0x1EE2,
    0x1EE4,0x1EE6,0x1EE8,0x1EEA,0x1EEC,0x1EEE,0x1EF0
]

PRECOMPOSED_SMALL_VOWELS = [
    0x00E0,0x00E1,0x00E2,0x00E3,0x00E4,0x00E5,0x00E8,0x00E9,0x00EA,0x00EB,
    0x00EC,0x00ED,0x00EE,0x00EF,0x00F2,0x00F3,0x00F4,0x00F5,0x00F6,0x00F9,
    0x00FA,0x00FB,0x00FC,0x0101,0x0103,0x0105,0x0113,0x0115,0x0117,0x0119,
    0x011B,0x0129,0x012B,0x012D,0x012F,0x014D,0x014F,0x0151,0x0169,0x016B,
    0x016D,0x016F,0x0171,0x01CE,0x01D0,0x01D2,0x01D4,0x01D6,0x01D8,0x01DA,
    0x01DC,0x01DF,0x01E1,0x01EB,0x01ED,0x01FB,0x0201,0x0203,0x0205,0x0207,
    0x0209,0x020B,0x020D,0x020F,0x0215,0x0217,0x0227,0x0229,0x022B,0x022D,
    0x022F,0x1E01,0x1E15,0x1E17,0x1E19,0x1E1B,0x1E2D,0x1E2F,0x1E4D,0x1E4F,
    0x1E73,0x1E75,0x1E77,0x1E79,0x1E7B,0x1EA1,0x1EA3,0x1EA5,0x1EA7,0x1EA9,
    0x1EAB,0x1EAD,0x1EAF,0x1EB1,0x1EB3,0x1EB5,0x1EB7,0x1EB9,0x1EBB,0x1EBD,
    0x1EBF,0x1EC1,0x1EC3,0x1EC5,0x1EC7,0x1EC9,0x1ECB,0x1ECD,0x1ECF,0x1ED1,
    0x1ED3,0x1ED5,0x1ED7,0x1ED9,0x1EDB,0x1EDD,0x1EDF,0x1EE1,0x1EE3,0x1EE5,
    0x1EE7,0x1EE9,0x1EEB,0x1EED,0x1EEF,0x1EF1
]

PRECOMPOSED_CAPITAL_CONSONANTS = [
    0x00C7,0x00DD,0x0106,0x0108,0x010A,0x010C,0x010E,0x0110,0x011C,0x011E,
    0x0120,0x0122,0x0124,0x0134,0x0136,0x0139,0x013B,0x013D,0x013F,0x0141,
    0x0143,0x0145,0x0147,0x0154,0x0156,0x0158,0x015A,0x015C,0x015E,0x0160,
    0x0162,0x0164,0x0174,0x0176,0x0178,0x0179,0x017B,0x017D,0x01A0,0x01A4,
    0x01A7,0x01AC,0x01AE,0x01AF,0x01B2,0x01B3,0x01B5,0x01E4,0x01E6,0x01E8,
    0x01EE,0x1E02,0x1E04,0x1E08,0x1E0A,0x1E0C,0x1E0E,0x1E10,0x1E12,0x1E1E,
    0x1E20,0x1E22,0x1E24,0x1E26,0x1E28,0x1E2A,0x1E30,0x1E32,0x1E34,0x1E36,
    0x1E38,0x1E3A,0x1E3C,0x1E3E,0x1E40,0x1E42,0x1E44,0x1E46,0x1E48,0x1E4A,
    0x1E54,0x1E56,0x1E58,0x1E5A,0x1E5C,0x1E5E,0x1E60,0x1E62,0x1E64,0x1E66,
    0x1E68,0x1E6A,0x1E6C,0x1E6E,0x1E7C,0x1E7E,0x1E80,0x1E82,0x1E84,0x1E8A,
    0x1E8C,0x1E8E,0x1E90,0x1E92,0x1E94,0x1EF2,0x1EF4,0x1EF6,0x1EF8
]

PRECOMPOSED_SMALL_CONSONANTS = [
    0x00E7,0x00FD,0x00FF,0x0107,0x0109,0x010B,0x010D,0x010F,0x0111,0x011D,
    0x011F,0x0121,0x0123,0x0125,0x0135,0x0137,0x013A,0x013C,0x013E,0x0140,
    0x0142,0x0144,0x0146,0x0148,0x0149,0x0155,0x0157,0x0159,0x015B,0x015D,
    0x015F,0x0161,0x0163,0x0165,0x0175,0x0177,0x017A,0x017C,0x017E,0x0180,
    0x0183,0x0185,0x0188,0x018C,0x0199,0x019A,0x019E,0x01A1,0x01A3,0x01A5,
    0x01A8,0x01AB,0x01AD,0x01B0,0x01B4,0x01B6,0x01BA,0x01BD,0x01BE,0x01BF,
    0x01E5,0x01E7,0x01E9,0x01EF,0x028B,0x1E03,0x1E05,0x1E09,0x1E0B,0x1E0D,
    0x1E0F,0x1E11,0x1E13,0x1E1F,0x1E21,0x1E23,0x1E25,0x1E27,0x1E29,0x1E2B,
    0x1E31,0x1E33,0x1E35,0x1E37,0x1E39,0x1E3B,0x1E3D,0x1E3F,0x1E41,0x1E43,
    0x1E45,0x1E47,0x1E49,0x1E4B,0x1E55,0x1E57,0x1E59,0x1E5B,0x1E5D,0x1E5F,
    0x1E61,0x1E63,0x1E65,0x1E67,0x1E69,0x1E6B,0x1E6D,0x1E6F,0x1E7D,0x1E7F,
    0x1E81,0x1E83,0x1E85,0x1E8B,0x1E8D,0x1E8F,0x1E91,0x1E93,0x1E95,0x1EF3,
    0x1EF5,0x1EF7,0x1EF9
]

# characters with a small capital alt in Libertinus
base_small_capital = [
    # a-z
    0x0061,0x0062,0x0063,0x0064,0x0065,0x0066,0x0067,0x0068,0x0069,0x006A,
    0x006B,0x006C,0x006D,0x006E,0x006F,0x0070,0x0071,0x0072,0x0073,0x0074,
    0x0075,0x0076,0x0077,0x0078,0x0079,0x007A,
    0x00E6, # ae ligature
    0x00F0, # eth
    0x0153, # oe ligature
    0x00FE, # thorn
    0x0133, # ij ligature
    0x00DF, # Eszett {\addfontfeature{StylisticSet=1}\textsc{ß}}
    0x014B, # eng
    # y.alt
]

# small capitals by glyph name
base_small_capital_glyph = [
    # Basic Latin small caps
    "a.sc","b.sc","c.sc","d.sc","e.sc","f.sc","g.sc","h.sc","i.sc","j.sc",
    "k.sc","l.sc","m.sc","n.sc","o.sc","p.sc","q.sc","r.sc","s.sc","t.sc",
    "u.sc","v.sc","w.sc","x.sc","y.sc","z.sc",

    # precomposed small caps
    "agrave.sc","aacute.sc","acircumflex.sc","atilde.sc","adieresis.sc","aring.sc",
    "abreve.sc","aogonek.sc",
    "ccedilla.sc","cacute.sc","ccaron.sc",
    "dcaron.sc","dcroat.sc",
    "egrave.sc","eacute.sc","ecircumflex.sc","edieresis.sc","eogonek.sc","ecaron.sc",
    "gbreve.sc",
    "igrave.sc","iacute.sc","icircumflex.sc","idieresis.sc","idotaccent.sc",
    "lacute.sc","lslash.sc","lcaron.sc",
    "ntilde.sc","nacute.sc","ncaron.sc",
    "ograve.sc","oacute.sc","ocircumflex.sc","odieresis.sc","ohungarumlaut.sc",
    "otilde.sc","oslash.sc",
    "racute.sc","rcaron.sc",
    "sacute.sc","scedilla.sc","scaron.sc","uni0219.sc",
    "uni0163.sc","tbar.sc","tcaron.sc","uni021B.sc",
    "ugrave.sc","uacute.sc","ucircumflex.sc","udieresis.sc","uhungarumlaut.sc","uring.sc",
    "yacute.sc","ydieresis.sc",
    "zacute.sc","zdotaccent.sc","zcaron.sc",

    # Extended Latin small caps
    "ae.sc","aeacute.sc","uni01E3.sc",
    "oe.sc",
    "ij.sc","ijacute.sc",
    "eng.sc","Eng.UCStyle.sc",
    "eth.sc","thorn.sc",
    "germandbls.sc","germandbls.scalt",
    "tbar.sc","tcaron.sc","uni0163.sc","uni0219.sc","uni021B.sc",
]

# bases whose above anchor could be set from that of A-Z a-z 
BASE_ABOVE = [
    0x1E00,0x1E01,0x1E04,0x1E05,0x1E06,0x1E07,0x1E0C,0x1E0D,0x1E0E,0x1E0F,
    0x1E10,0x1E11,0x1E12,0x1E13,0x1E18,0x1E19,0x1E1A,0x1E1B,0x1E24,0x1E25,
    0x1E28,0x1E29,0x1E2A,0x1E2B,0x1E2C,0x1E32,0x1E33,0x1E34,0x1E35,0x1E36,
    0x1E37,0x1E3A,0x1E3B,0x1E3C,0x1E3D,0x1E42,0x1E43,0x1E46,0x1E47,0x1E48,
    0x1E49,0x1E4A,0x1E4B,0x1E5A,0x1E5B,0x1E5E,0x1E5F,0x1E62,0x1E63,0x1E6C,
    0x1E6D,0x1E6E,0x1E6F,0x1E70,0x1E71,0x1E72,0x1E73,0x1E74,0x1E75,0x1E76,
    0x1E77,0x1E7E,0x1E7F,0x1E88,0x1E89,0x1E92,0x1E93,0x1E94,0x1E95,0x1E96,
    0x1EA0,0x1EA1,0x1EB8,0x1EB9,0x1ECA,0x1ECC,0x1ECD,0x1EE4,0x1EE5,0x1EF4,
    0x1EF5,
    # 0x1E2D, 0x1ECB,0x1E9A,
]

# bases whose below anchor could be set from that of A-Z a-z 
BASE_BELOW = [
    0x1E02,0x1E03,0x1E0A,0x1E0B,0x1E14,0x1E15,0x1E16,0x1E17,0x1E1E,0x1E1F,
    0x1E20,0x1E21,0x1E22,0x1E23,0x1E26,0x1E27,0x1E2E,0x1E2F,0x1E30,0x1E31,
    0x1E3E,0x1E3F,0x1E40,0x1E41,0x1E44,0x1E45,0x1E4C,0x1E4D,0x1E4E,0x1E4F,
    0x1E50,0x1E51,0x1E52,0x1E53,0x1E54,0x1E55,0x1E56,0x1E57,0x1E58,0x1E59,
    0x1E60,0x1E61,0x1E64,0x1E65,0x1E66,0x1E67,0x1E6A,0x1E6B,0x1E78,0x1E79,
    0x1E7A,0x1E7B,0x1E7C,0x1E7D,0x1E80,0x1E81,0x1E82,0x1E83,0x1E84,0x1E85,
    0x1E86,0x1E87,0x1E8A,0x1E8B,0x1E8C,0x1E8D,0x1E8E,0x1E8F,0x1E90,0x1E97,
    0x1E98,0x1E99,0x1EA2,0x1EA3,0x1EA4,0x1EA5,0x1EA6,0x1EA7,0x1EA8,0x1EA9,
    0x1EAA,0x1EAB,0x1EAE,0x1EAF,0x1EB0,0x1EB1,0x1EB2,0x1EB3,0x1EB4,0x1EB5,
    0x1EBA,0x1EBB,0x1EBC,0x1EBD,0x1EBE,0x1EBF,0x1EC0,0x1EC1,0x1EC2,0x1EC3,
    0x1EC4,0x1EC5,0x1EC8,0x1EC9,0x1ECE,0x1ECF,0x1ED0,0x1ED1,0x1ED2,0x1ED3,
    0x1ED4,0x1ED5,0x1ED6,0x1ED7,0x1EDA,0x1EDB,0x1EDC,0x1EDD,0x1EDE,0x1EDF,
    0x1EE0,0x1EE1,0x1EE6,0x1EE7,0x1EE8,0x1EE9,0x1EEA,0x1EEB,0x1EEC,0x1EED,
    0x1EEE,0x1EEF,0x1EF2,0x1EF3,0x1EF6,0x1EF8,0x1EF8,0x1EF9,
    0x1E91,
]

# letters with a full ascender, after which the above marks take their capital forms too:
# @ascenders in data/fea/{style}/ccmp.fea (2026-12-19); the dot above only after @ascenders_dot
BASE_ASCENDER = [ord(c) for c in (
    "bdfhklßþðđħķļŀłſƀƃƌƒƙƚƥƭȡȴɓɖɗɠɦɧɫɬɭɮɸɺʃʄ"
    "ʆʎʠβθꝥḅḇḍḏḑḓḥḩḫḳḵḷḻḽẖẜẝⱡⱨⱪỻ"
)]

# bases to test for capital alternates
BASE_CAP = [
    # The Latin and IPA capitals of @capitals in data/fea/{style}/ccmp.fea,
    # after which the above marks take their capital forms (2026-11-08).
    # Not shown: the Greek and Cyrillic capitals of @capitals, whose
    # combinations with marks are all precomposed.
    # Latin A--Z
    0x0041,0x0042,0x0043,0x0044,0x0045,0x0046,0x0047,0x0048,0x0049,0x004A,
    0x004B,0x004C,0x004D,0x004E,0x004F,0x0050,0x0051,0x0052,0x0053,0x0054,
    0x0055,0x0056,0x0057,0x0058,0x0059,0x005A,
    # ligature, stroke, bar
    0x00C6, # AE
    0x00DE, # Thorn (2026-11-18)
    0x0152, # OE
    0x00D0, # Eth
    0x00D8, # O slash
    0x0110, # D stroke
    0x0126, # H bar
    0x0141, # L slash
    # stroke, bar, middle dot: derived in stage 8 (2026-11-11)
    0x013F, # L middle dot
    0x2C62, # L middle tilde
    0x023D, # L bar
    0x2C60, # L double bar
    0x0166, # T stroke
    0x023E, # T diagonal stroke
    0x01E4, # G stroke
    0x023A, # A stroke
    0x023B, # C stroke
    0x0243, # B stroke
    0x0244, # U bar
    0x0246, # E stroke
    0x0248, # J stroke
    0x024C, # R stroke
    0x024E, # Y stroke
    0x2C63, # P stroke
    # hook, tail, descender: derived in stage 8 (2026-11-11)
    0x01A4, # P hook
    0x01AC, # T hook
    0x01AE, # T retroflex hook
    0x2C67, # H descender
    0x2C6E, # M hook
    0x2C64, # R with tail (2026-11-10)
    # IPA/UPA and African capitals
    0x0181, # B hook
    0x0182, # B topbar
    0x0186, # open O
    0x0187, # C hook
    0x0189, # African D
    0x018A, # D hook
    0x018B, # D topbar
    0x018E, # reversed E
    0x018F, # Schwa
    0x0190, # open E
    0x0191, # F hook
    0x0193, # G hook
    0x0194, # Gamma
    0x0196, # Iota
    0x0197, # I bar
    0x0198, # K hook
    0x019C, # turned M
    0x019D, # N left hook
    0x019F, # O middle tilde
    0x01A9, # Esh
    0x01B1, # Upsilon
    0x01B2, # V hook
    0x01B3, # Y hook
    0x01B5, # Z stroke
    0x01B7, # Ezh
    0x014A, # Eng
    0x0184, # tone six
    0x01A2, # OI
    0x024A, # Q hook tail
    0x1EFA, # Middle Welsh LL
    0x2C69, # K descender
    0x2C6B, # Z descender
    0x2132, # turned F
    0x2C6F, # turned A
    0x0245, # turned V
    # precomposed capitals that stage 9 gives an above anchor (PRECOMPOSED_ABOVE)
    0x00C7, # Latin Capital Letter C With Cedilla
    0x0104, # Latin Capital Letter A With Ogonek
    0x0118, # Latin Capital Letter E With Ogonek
    0x0122, # Latin Capital Letter G With Cedilla
    0x012E, # Latin Capital Letter I With Ogonek
    0x0136, # Latin Capital Letter K With Cedilla
    0x013B, # Latin Capital Letter L With Cedilla
    0x0145, # Latin Capital Letter N With Cedilla
    0x0156, # Latin Capital Letter R With Cedilla
    0x015E, # Latin Capital Letter S With Cedilla
    0x0162, # Latin Capital Letter T With Cedilla
    0x0172, # Latin Capital Letter U With Ogonek
    0x01AF, # Latin Capital Letter U With Horn
    0x01EA, # Latin Capital Letter O With Ogonek
    0x0218, # Latin Capital Letter S With Comma Below
    0x021A, # Latin Capital Letter T With Comma Below
    0x0228, # Latin Capital Letter E With Cedilla
    0x1E00, # Latin Capital Letter A With Ring Below
    0x1E04, # Latin Capital Letter B With Dot Below
    0x1E06, # Latin Capital Letter B With Line Below
    0x1E0C, # Latin Capital Letter D With Dot Below
    0x1E0E, # Latin Capital Letter D With Line Below
    0x1E10, # Latin Capital Letter D With Cedilla
    0x1E12, # Latin Capital Letter D With Circumflex Below
    0x1E18, # Latin Capital Letter E With Circumflex Below
    0x1E1A, # Latin Capital Letter E With Tilde Below
    0x1E24, # Latin Capital Letter H With Dot Below
    0x1E28, # Latin Capital Letter H With Cedilla
    0x1E2A, # Latin Capital Letter H With Breve Below
    0x1E2C, # Latin Capital Letter I With Tilde Below
    0x1E32, # Latin Capital Letter K With Dot Below
    0x1E34, # Latin Capital Letter K With Line Below
    0x1E36, # Latin Capital Letter L With Dot Below
    0x1E3A, # Latin Capital Letter L With Line Below
    0x1E3C, # Latin Capital Letter L With Circumflex Below
    0x1E42, # Latin Capital Letter M With Dot Below
    0x1E46, # Latin Capital Letter N With Dot Below
    0x1E48, # Latin Capital Letter N With Line Below
    0x1E4A, # Latin Capital Letter N With Circumflex Below
    0x1E5A, # Latin Capital Letter R With Dot Below
    0x1E5E, # Latin Capital Letter R With Line Below
    0x1E62, # Latin Capital Letter S With Dot Below
    0x1E6C, # Latin Capital Letter T With Dot Below
    0x1E6E, # Latin Capital Letter T With Line Below
    0x1E70, # Latin Capital Letter T With Circumflex Below
    0x1E72, # Latin Capital Letter U With Diaeresis Below
    0x1E74, # Latin Capital Letter U With Tilde Below
    0x1E76, # Latin Capital Letter U With Circumflex Below
    0x1E7E, # Latin Capital Letter V With Dot Below
    0x1E88, # Latin Capital Letter W With Dot Below
    0x1E92, # Latin Capital Letter Z With Dot Below
    0x1E94, # Latin Capital Letter Z With Line Below
    0x1EA0, # Latin Capital Letter A With Dot Below
    0x1EB8, # Latin Capital Letter E With Dot Below
    0x1ECA, # Latin Capital Letter I With Dot Below
    0x1ECC, # Latin Capital Letter O With Dot Below
    0x1EE4, # Latin Capital Letter U With Dot Below
    0x1EF0, # Latin Capital Letter U With Horn And Dot Below
    0x1EF4, # Latin Capital Letter Y With Dot Below
]

# Unicode characters that never take combining marks
BASE_NO_MARK = [
    0x01B8,0x01B9,0x01F1,0x01F2,0x01F3,0x01C4,0x01C5,0x01C6,0x01C7,0x01C8,
    0x01C9,0x01CA,0x01CB,0x01CC,
    0x0195,0x01F6,  # ƕ Ƕ hwair: Gothic transliteration, no marks in any orthography (2026-11-11)
]

# Precomposed characters that might support another combining mark, 
# and therefore require an anchor for that combining mark.
BASE_PRECOMPOSED_ANCHOR_RELEVANT = [
    0x00E0,0x00E1,0x00E2,0x00E3,0x0101,0x00E5,0x1EA1,0x1EB7,0x1EA7,0x1EAF,
    0x1EB1,0x1EB5,0x1EA5,0x1EA7,0x1EAB,0x00E8,0x00E9,0x00EA,0x1EBD,0x0113,
    0x1EB9,0x1EC7,0x1EBF,0x1EC1,0x1EC5,0x00EC,0x00ED,0x00EE,0x0129,0x012B,
    0x1ECB,0x00F2,0x00F3,0x00F4,0x00F5,0x014D,0x1ECD,0x1ED9,0x1ED1,0x1ED3,
    0x1ED7,0x00F9,0x00FA,0x00FB,0x0169,0x016B,0x1EE5,0x1EF3,0x00FD,0x0177,
    0x1EF9,0x0233,0x1EF5,0x1E0D,0x1E37,0x1E47,0x1E5B,0x1E63,0x1E6D,0x1E93,
]

# Base subgroups, for linguistics

VOWELS = [
    # a e i o u y æ œ ɐ ɑ ɒ ɛ ɜ ɞ ə ɘ ɤ ɯ ʊ ʌ ʏ ø ɶ
    0x0061,0x0065,0x0069,0x006F,0x0075,0x0079,0x00E6,0x0153,0x0250,0x0251,
    0x0252,0x025B,0x025C,0x025E,0x0259,0x0258,0x0264,0x026F,0x028A,0x028C,
    0x028F,0x0275,0x0276,
]
SYLLABIC_SONORANTS = [
    # m n l r
    0x006D,0x006E,0x006C,0x0072,
]
PALATALIZABLE = [
    # t d n s z ɕ ʑ l r ɟ ɡ ɣ
    0x0074,0x0064,0x006E,0x0073,0x007A,0x0255,0x0291,0x006C,0x0072,0x025F,
    0x0261,0x0263,
]
RETROFLEX_CONSONANTS = [
    # t d s z ʈ ɖ ʂ ʐ ɳ ɽ ɭ
    0x0074,0x0064,0x0073,0x007A,0x0288,0x0256,0x0282,0x0290,0x0273,0x027D,
    0x026D,
]
EMPHATIC_TRANSLIT = [
    # f k g q x
    0x0066,0x006B,0x0067,0x0071,0x0078,
]
CORONALS = [
    # t d s z n
    0x0074,0x0064,0x0073,0x007A,0x006E,
]
VOICELESS_SONORANTS = [
    # m n ɲ ŋ l ɫ ɬ ɮ r ɹ ɺ ɻ ʀ ʁ ʋ ɥ ʎ ʝ ʟ
    0x006D,0x006E,0x0272,0x014B,0x006C,0x026B,0x026C,0x026E,0x0072,0x0279,
    0x027A,0x027B,0x0280,0x0281,0x028B,0x0265,0x028E,0x029D,0x029F,
]
NONCORONAL_OBSTRUENTS = [
    # ɓ ɗ ɠ ʛ ɡ ɢ ɣ q x ɦ ʀ ʁ ʋ
    0x0253,0x0257,0x0260,0x029B,0x0261,0x0262,0x0263,0x0071,0x0078,0x0266,
    0x0280,0x0281,0x028B,
]
VOICELESSABLE = [
    # b d g v z ʒ m n l r w j ɱ ɲ ɳ ŋ
    0x0062,0x0064,0x0067,0x0076,0x007A,0x0292,0x006D,0x006E,0x006C,0x0072,
    0x0077,0x006A,0x0271,0x0272,0x0273,0x014B,
]
SYLLABIC_EXTENDED = [
    # ɫ ɭ ɮ ɱ ɲ ɳ ɴ
    0x026B,0x026D,0x026E,0x0271,0x0272,0x0273,0x0274,
]
VOICED_BY_CARON_BELOW = [
    # p t k f s ʃ ɕ c q
    0x0070,0x0074,0x006B,0x0066,0x0073,0x0283,0x0255,0x0063,0x0071,
]

CONSONANTS = uniq(
    CORONALS,
    NONCORONAL_OBSTRUENTS,
    VOICELESS_SONORANTS,
    SYLLABIC_SONORANTS,
    SYLLABIC_EXTENDED,
    RETROFLEX_CONSONANTS,
    EMPHATIC_TRANSLIT,
    VOICELESSABLE,
    VOICED_BY_CARON_BELOW,
)

SIBILANTS = [
    # s       z       ʃ       ʒ       ɕ       ʑ
    0x0073, 0x007A, 0x0283, 0x0292, 0x0255, 0x0291,
]

DORSALS = [
    # k       g       q       ɢ       ɣ       ʁ
    0x006B, 0x0067, 0x0071, 0x0262, 0x0263, 0x0281,
]

LABIALS = [
    # p       b       m       ɱ       ɸ       β
    0x0070, 0x0062, 0x006D, 0x0271, 0x0278, 0x03B2,
]

# A-Z, a-z, CONSONANTS, VOWELS (count: 106)
BASE_HEURISTICS = [
    0x0041,0x0042,0x0043,0x0044,0x0045,0x0046,0x0047,0x0048,0x0049,0x004A,
    0x004B,0x004C,0x004D,0x004E,0x004F,0x0050,0x0051,0x0052,0x0053,0x0054,
    0x0055,0x0056,0x0057,0x0058,0x0059,0x005A,0x0061,0x0062,0x0063,0x0064,
    0x0065,0x0066,0x0067,0x0068,0x0069,0x006A,0x006B,0x006C,0x006D,0x006E,
    0x006F,0x0070,0x0071,0x0072,0x0073,0x0074,0x0075,0x0076,0x0077,0x0078,
    0x0079,0x007A,0x00E6,0x014B,0x0153,0x0250,0x0251,0x0252,0x0253,0x0255,
    0x0256,0x0257,0x0258,0x0259,0x025B,0x025C,0x025E,0x0260,0x0261,0x0262,
    0x0263,0x0264,0x0265,0x0266,0x026B,0x026C,0x026D,0x026E,0x026F,0x0271,
    0x0272,0x0273,0x0274,0x0275,0x0276,0x0278,0x0279,0x027A,0x027B,0x027D,
    0x0280,0x0281,0x0282,0x0283,0x0288,0x028A,0x028B,0x028C,0x028E,0x028F,
    0x0290,0x0292,0x029B,0x029D,0x029F,0x03B2,
]

# Marks
# Catalog of all combining marks in Unicode, with support in Libertinus

# anchor 0 (count: 21)
MARK_ABOVE = [
    0x0300,0x0301,0x0302,0x0303,0x0304,0x0306,0x0307,0x0308,0x0309,0x030A,
    0x030B,0x030C,0x030D,0x030F,0x0310,0x0311,0x0312,0x033D,0x033E,0x033F,
    # 0x0305,  # overline
    0x030E,  # double vertical line above
    0x0346,  # bridge above
    0x034A,  # not tilde above
    0x034B,  # homothetic above
    0x034C,  # almost equal to above
    0x0350,  # right arrowhead above
    0x0351,  # left half ring above
    0x0352,  # fermata above
    0x0357,  # right half ring above
    0x035B,  # zigzag above
]

# anchor 1
MARK_ABOVE_RIGHT = [
    0x0315, # comma above right
    # 0x031B, # horn (Vietnamese)
    0x0358, # dot above right
]

# anchor 2
MARK_BELOW = [
    0x0316,0x0317,0x0318,0x0319,0x031C,0x0320,0x0323,0x0324,0x0325,0x0326,
    0x0329,0x032A,0x032B,0x032C,0x032D,0x032E,0x032F,
    0x031D,  # left tack below
    0x031E,  # right tack below
    0x031F,  # plus sign below
    0x0330,  # tilde below
    0x0331,  # macron below
    # 0x0332,  # low line
    0x0333,  # double low line
    0x0339,  # right half ring below
    0x033A,  # bridge below
    0x033B,  # square below
    0x033C,  # seagull below
    0x0347,  # equals sign below
    0x0348,  # double vertical line below
    0x0349,  # left angle below
    0x034D,  # left right arrow below
    0x034E,  # upwards arrow below
]

# greek
MARK_GREEK = [
    0x0300,0x0301,0x0303,0x0304,0x0306,0x0307,0x0308,0x0323, 
    # Greek specific
    0x0313,  # comma (above)
    0x0314,  # reversed comma (above)
    # 0x0340 grave tone above, deprecated
    # 0x0341 acute tone above , deprecated
    0x0342,  # perispomeni (above)
    # 0x0344,  # dialytika + tonos (above), deprecated by normalization
    # 0x0343,  # koronis, deprecated by normalization
    0x0345,  # ypogegrammeni (canonical below)
]

# Complete list of Greek mark–mark pairs requiring mkmk anchors
# Above–above (10 total):
# 0313 + 0301
# 0314 + 0301
# 0313 + 0300
# 0314 + 0300
# 0313 + 0342
# 0314 + 0342
# 0308 + 0301
# 0313 + 0308
# 0314 + 0308
# 0301 + 0308 (reordered to #7)
# Below–below (1 optional):
# 0345 + 0323 (rare)

# anchor 3
MARK_LEFT_ANGLE = [
    0x031A,  # left angle above
]

# anchor 4
MARK_BELOW_RIGHT = [
    0x0321,  # left half ring below
    0x0322,  # right half ring below
    0x0328,  # ogonek
]

# anchor 5
MARK_CEDILLA = [
    0x0327,
]

# anchor 6
MARK_OVERLAY = [
    0x0334, # tilde overlay
    0x0335, # short stroke overlay
    0x0336, # long stroke overlay
    0x0337, # short solidus overlay
    0x0338, # long solidus overlay
]

MARK_DOUBLE = [
    0x035C,  # double breve below
    0x035D,  # double breve above
    0x035E,  # double macron above
    0x035F,  # double macron below
    0x0360,  # double tilde above
    0x0361,  # double inverted breve above
    0x0362,  # double rightwards arrow below
]

# Deprecated or disfavored marks, in Unicode, 
# and not used in practice in linguistics
MARK_LEGACY = [
    0x0340,  # deprecated grave tone mark
    0x0341,  # deprecated acute tone mark
    0x0343,  # deprecated Greek koronis
    # modifiers preferred
    0x0363,0x0364,0x0365,0x0366,0x0367,0x0368,0x0369,0x036A,0x036B,0x036C,
    0x036D,0x036E,0x036F,
]

MARK_LINE = [
    0x0305,  # overline
    0x0332,  # low line
]

MARK_SUPERSCRIPT_CONSONANT = [
    0x0301, # acute
    0x0300, # grave
    0x0302, # circumflex
]

# Common combining marks in linguistics
MARK_COMMON = [
    0x0300,  # grave
    0x0301,  # acute
    0x0302,  # circumflex
    0x0303,  # tilde above
    0x0304,  # macron
    0x030A,  # ring above
    0x031F,  # plus below (ATR)
    0x0320,  # minus below (RTR)
    0x0323,  # dot below
    0x0325,  # ring below
    0x0329,  # syllabic mark
    0x032A,  # bridge below (dental)
    0x032C,  # caron below (voiced)
    0x0330,  # tilde below (creaky)
    0x0333,  # double macron below
    0x033A,  # inverted bridge below (apical)
    0x033B,  # square below (laminal)
]

# Rare combining marks in linguistics
MARK_RARE = [
    # above
    0x0305, # overline (length, tone)
    0x030E, # double vertical line above (UPA)
    0x0346, # bridge above (UPA)
    0x034A, # not tilde above (UPA)
    0x034B, # homothetic above (UPA)
    0x034C, # almost equal above (UPA)
    0x0350, # right arrowhead above (UPA)
    0x0351, # left half ring above (UPA)
    0x0352, # fermata above (UPA)
    0x0357, # right half ring above (UPA)
    0x035B, # zigzag above (UPA)
    # below
    0x0316, # grave below (UPA tone)
    0x0317, # acute below (UPA tone)
    0x0318, # left tack below (advanced)
    0x0319, # right tack below (retracted)
    0x031C, # left half ring below (UPA)
    0x0324, # diaeresis below (breathy voice)
    0x0326, # comma below (IPA)
    0x032B, # inverted double arch below (UPA)
    0x032D, # circumflex below (UPA)
    0x032E, # breve below (UPA)
    0x032F, # inverted breve below (tone)
    0x0331, # macron below (Africanist)
    0x0339, # right half ring below (retroflex)
    0x033C, # seagull below (labialization)
    0x0347, # equals sign below (Africanist)
    0x0348, # double vertical line below (UPA)
    0x0349, # left angle below (UPA)
    0x034D, # left-right arrow below (UPA)
    0x034E, # upwards arrow below (UPA)
]

mark_capital_glyph = [
    "grave.cap",
    "acute.cap",
    "circumflex.cap",
    "caron.cap",
    "breve.cap",
    "hungarumlaut.cap",
    "uni030F.cap", # double grave
    "breveinvertedcmb.cap",
#    "breve.cyrcap",
#    "breve.cyr",
    "dieresis.cap",
    "hookabovecomb.cap",
    "dotaccent.cap",
]

mark_superscript_glyph = [
    "gravecomb.sups",
    "acutecomb.sups",
    "uni0302.sups", # circumflex
    "tildecomb.sups",
    "uni0304.sups", # macron
]

# marks in precomposed small cap glyphs
MARK_SC = [
    0x0300, # grave
    0x0301, # acute
    0x0302, # circumflex
    0x0303, # tilde
    0x0304, # macron (not precomposed, but should be) 
    0x0306, # breve
    0x0307, # dot above
    0x0308, # diaeresis
    0x0309, # hook above
    0x030A, # ring
    0x030B, # double acute
    0x030C, # caron
    0x030F, # double grave
    0x0311, # inverted breve
]

# Marks with a capital form (.cap), substituted after a capital by ccmp.
# The first four are the designer's; the patch adds the rest (dotaccent.cap
# only in the italic styles; tildecomb.cap 2026-11-08).
MARK_CAP = [
    0x0300, # grave
    0x0301, # acute
    0x0302, # circumflex
    0x0303, # tilde
    0x0306, # breve
    0x0307, # dot above
    0x0308, # diaeresis
    0x0309, # hook above
    0x030B, # double acute
    0x030C, # caron
    0x030F, # double grave
    0x0311, # inverted breve
]

# Above- and below combining marks used in linguistics, with their bases.
# Common marks are used in IPA, tone, phonation, ATR/RTR, transliteration.
# Rare marks are used in in UPA, Slavicist, Africanist, and historical phonetics.
# Omits marks whose combined forms are always precomposed characters, e.g. 0x031B horn. 
MARK_BASE = {
    # Common marks
    # above
    0x0300: uniq(VOWELS, SYLLABIC_SONORANTS, NONCORONAL_OBSTRUENTS),
    0x0301: uniq(VOWELS, PALATALIZABLE, SYLLABIC_SONORANTS, NONCORONAL_OBSTRUENTS),
    0x0302: uniq(VOWELS, NONCORONAL_OBSTRUENTS),
    0x0303: uniq(VOWELS, NONCORONAL_OBSTRUENTS),
    0x0304: uniq(VOWELS, SYLLABIC_SONORANTS, NONCORONAL_OBSTRUENTS),
    0x030A: VOICELESS_SONORANTS,
    # below
    0x031F: VOWELS,  # ATR
    0x0320: VOWELS,  # RTR
    0x0323: uniq(RETROFLEX_CONSONANTS, EMPHATIC_TRANSLIT, VOWELS, NONCORONAL_OBSTRUENTS),
    0x0325: uniq(VOICELESSABLE, NONCORONAL_OBSTRUENTS, VOWELS),
    0x0329: uniq(SYLLABIC_SONORANTS, NONCORONAL_OBSTRUENTS, SYLLABIC_EXTENDED),
    0x032A: CORONALS,
    0x032C: VOICED_BY_CARON_BELOW,
    0x0330: uniq(VOWELS, NONCORONAL_OBSTRUENTS),
    0x0333: VOWELS,
    0x033A: CORONALS,
    0x033B: CORONALS,
    # Rare marks
    # above
    0x0305: VOWELS,                # overline (length, tone)
    0x030E: VOWELS,                # double vertical line above (UPA)
    0x0346: CONSONANTS,            # bridge above (UPA)
    0x034A: CONSONANTS,            # not tilde above (UPA)
    0x034B: CONSONANTS,            # homothetic above (UPA)
    0x034C: CONSONANTS,            # almost equal above (UPA)
    0x0350: CONSONANTS,            # right arrowhead above (UPA)
    0x0351: CONSONANTS,            # left half ring above (UPA)
    0x0352: VOWELS,                # fermata above (UPA)
    0x0357: CONSONANTS,            # right half ring above (UPA)
    0x035B: CONSONANTS,            # zigzag above (UPA)
    # below
    0x0316: VOWELS,                # grave below (UPA tone)
    0x0317: VOWELS,                # acute below (UPA tone)
    0x0318: CONSONANTS,            # left tack below (advanced)
    0x0319: CONSONANTS,            # right tack below (retracted)
    0x031C: CONSONANTS,            # left half ring below (UPA)
    0x0324: VOWELS,                # diaeresis below (breathy voice)
    0x0326: CONSONANTS,            # comma below (IPA)
    0x032B: CONSONANTS,            # inverted double arch below (UPA)
    0x032D: CONSONANTS,            # circumflex below (UPA)
    0x032E: VOWELS,                # breve below (UPA)
    0x032F: VOWELS,                # inverted breve below (tone)
    0x0331: VOWELS,                # macron below (Africanist)
    0x0339: CONSONANTS,            # right half ring below (retroflex)
    0x033C: LABIALS,               # seagull below (labialization)
    0x0347: VOWELS,                # equals sign below (Africanist)
    0x0348: CONSONANTS,            # double vertical line below (UPA)
    0x0349: CONSONANTS,            # left angle below (UPA)
    0x034D: CONSONANTS,            # left-right arrow below (UPA)
    0x034E: CONSONANTS,            # upwards arrow below (UPA)
}

# Bases of common marks
# Sorted deduped union of base lists (per MARK_BASE) of common marks (MARK_COMMON)
BASE_COMMON = [
    # a b c d e f g i j k l m n o p q r s t u v w x y z
    0x0061,0x0062,0x0063,0x0064,0x0065,0x0066,0x0067,0x0069,0x006A,0x006B,
    0x006C,0x006D,0x006E,0x006F,0x0070,0x0071,0x0072,0x0073,0x0074,0x0075,
    0x0076,0x0077,0x0078,0x0079,0x007A,
    # æ œ
    0x00E6,0x0153,
    # ŋ
    0x014B,
    # ɓ ɖ ɠ ʛ ɡ ɢ ɣ ɤ ɥ ɦ ɧ ɨ ɩ ɪ ɫ ɬ ɭ ɮ ɯ ɰ ɱ ɲ ɳ ɴ
    0x0250,0x0251,0x0252,0x0253,0x0256,0x0257,0x0258,0x0259,0x025B,0x025C,
    0x025E,0x025F,0x0260,0x0261,0x0262,0x0263,0x0264,0x0265,0x0266,0x026B,
    0x026C,0x026D,0x026E,0x026F,0x0271,0x0272,0x0273,0x0274,0x0275,0x0276,
    0x0279,0x027A,0x027B,
    # ʀ ʁ ʂ ʃ ʄ ʅ ʆ ʇ ʈ ʉ ʊ ʋ ʌ ʍ ʎ ʏ
    0x0280,0x0281,0x0282,0x0283,0x028B,0x028C,0x028E,0x028F,
    # ʐ ʑ ʒ ʝ ʟ
    0x0290,0x0291,0x0292,0x029D,0x029F,
]

# Bases of rare marks
# Sorted deduped union of base lists (per MARK_BASE) of rare marks (MARK_RARE)
BASE_RARE = uniq(
    VOWELS,
    CONSONANTS,
    LABIALS,
)

# === Unified base coverage for anchor extraction ===
# Glyphs in this set will be included in the fontmetrics.
# Everything else will be skipped entirely.

BASE_COVERAGE = set().union(
    BASE_LATIN,
    BASE_IPA,
    BASE_SUPERSCRIPT_CONSONANT,
    BASE_RARE,
    BASE_GREEK,
    BASE_CYRILLIC,
    BASE_PRECOMPOSED_ANCHOR_RELEVANT,       # precomposed bases that may take marks
    PRECOMPOSED_CAPITAL_VOWELS,
    PRECOMPOSED_SMALL_VOWELS,
    PRECOMPOSED_CAPITAL_CONSONANTS,
    PRECOMPOSED_SMALL_CONSONANTS,
)

# Remove bases that explicitly never take marks
BASE_COVERAGE.difference_update(BASE_NO_MARK)

# Convert to sorted list for stable iteration (optional)
BASE_COVERAGE = sorted(BASE_COVERAGE)


# "label" is a printable semantic label for the group
# "items" is the python symbol name of the group list
from data import precomposed_letters as _precomposed
from data import derived_letters as _derived

# derived_by_name in the test sheets: glyph name -> (codepoint to type, base
# letter to list it under). ɨ's dotless form is reached through ccmp, by
# typing ɨ before an above mark; U+E27F is a PUA codepoint of the patch.
_DERIVED_BY_NAME_CP = {"uni0268.dotless": (0x0268, 0x0069), "uni027F.desc": (0xE27F, 0x027F)}

def _derived_sheet(cls, only=None, donors=False):
    """
    Stage 8's letters that may inherit anchor class cls (0 above, 2 below) in
    some style, each base letter followed by its derived letters: ordered by
    base letter, then by codepoint. With only, just those derived letters.
    With donors, the set of base letters (the anchor donors) instead.
    """
    def has(classes):
        styles = classes.values() if isinstance(classes, dict) else [classes]
        return any(cls in c for c in styles)

    by_base = {}
    for cp, (base_cp, classes) in _derived.derived.items():
        if has(classes):
            by_base.setdefault(base_cp, set()).add(cp)
    for cp, (base_cp, ys) in _derived.derived_y.items():
        if cls in ys:
            by_base.setdefault(base_cp, set()).add(cp)
    for name, (base_name, classes) in _derived.derived_by_name.items():
        if name in _DERIVED_BY_NAME_CP and has(classes):
            cp, base_cp = _DERIVED_BY_NAME_CP[name]
            by_base.setdefault(base_cp, set()).add(cp)
    if only is not None:
        by_base = {b: ds & set(only) for b, ds in by_base.items() if ds & set(only)}
    if donors:
        return set(by_base)
    return [c for base_cp in sorted(by_base) for c in [base_cp, *sorted(by_base[base_cp])]]

# The "Base and mark shaping -- Complete" grids leave out the letters whose anchors stage 8 or stage 9
# sets: they have their own grids, after their base letters (2026-11-11)
_STAGE_8_9 = (set(_derived.derived) | set(_derived.derived_y)
              | set(_precomposed.PRECOMPOSED_ABOVE) | set(_precomposed.PRECOMPOSED_BELOW))
BASE_LATIN_COMPLETE = [c for c in BASE_LATIN if c not in _STAGE_8_9]
BASE_IPA_COMPLETE = [c for c in BASE_IPA if c not in _STAGE_8_9]

DERIVED_ABOVE = _derived_sheet(0)
DERIVED_BELOW = _derived_sheet(2)
# the base letters in those sheets: their cells use CGJ and are shown in gray, as the model
DERIVED_ABOVE_DONORS = _derived_sheet(0, donors=True)
DERIVED_BELOW_DONORS = _derived_sheet(2, donors=True)


def _precomposed_sheet(cps):
    """
    Stage 9's letters ordered as the derived sheets: by base letter (the first
    character of the full canonical decomposition), then by codepoint.
    """
    import unicodedata
    return sorted(cps, key=lambda cp: (ord(unicodedata.normalize("NFD", chr(cp))[0]), cp))


PRECOMPOSED_ABOVE_SHEET = _precomposed_sheet(_precomposed.PRECOMPOSED_ABOVE)
PRECOMPOSED_BELOW_SHEET = _precomposed_sheet(_precomposed.PRECOMPOSED_BELOW)

# Group 4 of 2026-11-11 (hooks, tails, curls, topbars, descenders), for its own test sheet
# (tex/derived-group4.tex)
DERIVED_GROUP4 = [
    0x01A4, 0x0183, 0x018C, 0x01B3, 0x01B4, 0x0199, 0x0188, 0x1E9A, 0xAB52, 0x01AC,
    0x01A5, 0x02A0, 0x01AD, 0x01AB, 0x01AE, 0x0221, 0x0234, 0x0235, 0x0236, 0x2C64,
    0x2C67, 0x2C68, 0x2C69, 0x2C6A, 0x2C6E, 0x1EFF,
]
DERIVED_GROUP4_ABOVE = _derived_sheet(0, DERIVED_GROUP4)
DERIVED_GROUP4_BELOW = _derived_sheet(2, DERIVED_GROUP4)

unicode_groups = {
    # === Base Unicode blocks ===
    "BASE_LATIN": {
        "label": "Latin",
        "items": BASE_LATIN,
    },
    "BASE_IPA": {
        "label": "IPA",
        "items": BASE_IPA,
    },
    # for the "Complete" grids: without the letters of stages 8 and 9
    "BASE_LATIN_COMPLETE": {
        "label": "Latin",
        "items": BASE_LATIN_COMPLETE,
    },
    "BASE_IPA_COMPLETE": {
        "label": "IPA",
        "items": BASE_IPA_COMPLETE,
    },
    "BASE_SUPERSCRIPT_CONSONANT": {
        "label": "Superscript consonant",
        "items": BASE_SUPERSCRIPT_CONSONANT,
    },
    "BASE_GREEK": {
        "label": "Greek",
        "items": BASE_GREEK,
    },
    "BASE_CYRILLIC": {
        "label": "Cyrillic",
        "items": BASE_CYRILLIC,
    },
    "BASE_SMALL_CAPITAL": {
        "label": "Small capital (Libertinus)",
        "items": base_small_capital,
    },
    "BASE_NO_MARK": {
        "label": "No marks",
        "items": BASE_NO_MARK,
    },
    "BASE_PRECOMPOSED_ANCHOR_RELEVANT": {
        "label": "Precomposed bases needing anchors",
        "items": BASE_PRECOMPOSED_ANCHOR_RELEVANT,
    },
    "BASE_CAP": {
        "label": "Capitals",
        "items": BASE_CAP,
    },
    "BASE_ASCENDER": {
        "label": "Letters with an ascender",
        "items": BASE_ASCENDER,
    },
    "BASE_ABOVE": {
        "label": "Precomposed bases that can inherit an above anchor",
        "items": BASE_ABOVE,
    },
    "BASE_BELOW": {
        "label": "Precomposed bases that can inherit a below anchor",
        "items": BASE_BELOW,
    },
    # Stage 9's lists (data/precomposed_letters.py), for the test sheets, ordered by base letter
    "PRECOMPOSED_ABOVE": {
        "label": "Precomposed characters that inherit an above anchor in stage 9",
        "items": PRECOMPOSED_ABOVE_SHEET,
    },
    "PRECOMPOSED_BELOW": {
        "label": "Precomposed characters that inherit a below anchor in stage 9",
        "items": PRECOMPOSED_BELOW_SHEET,
    },
    # Stage 8's lists (data/derived_letters.py), with their base letters, for the test sheets
    "DERIVED_ABOVE": {
        "label": "Derived letters that may inherit an above anchor in stage 8, after their base letters",
        "items": DERIVED_ABOVE,
    },
    "DERIVED_BELOW": {
        "label": "Derived letters that may inherit a below anchor in stage 8, after their base letters",
        "items": DERIVED_BELOW,
    },
    "DERIVED_GROUP4_ABOVE": {
        "label": "Group 4, above",
        "items": DERIVED_GROUP4_ABOVE,
    },
    "DERIVED_GROUP4_BELOW": {
        "label": "Group 4, below",
        "items": DERIVED_GROUP4_BELOW,
    },

    # === Precomposed blocks ===
    "PRECOMPOSED_CAPITAL_VOWELS": {
        "label": "Precomposed capital vowels",
        "items": PRECOMPOSED_CAPITAL_VOWELS,
    },
    "PRECOMPOSED_SMALL_VOWELS": {
        "label": "Precomposed small vowels",
        "items": PRECOMPOSED_SMALL_VOWELS,
    },
    "PRECOMPOSED_CAPITAL_CONSONANTS": {
        "label": "Precomposed capital consonants",
        "items": PRECOMPOSED_CAPITAL_CONSONANTS,
    },
    "PRECOMPOSED_SMALL_CONSONANTS": {
        "label": "Precomposed small consonants",
        "items": PRECOMPOSED_SMALL_CONSONANTS,
    },

    # === Semantic base subgroups ===
    "VOWELS": {
        "label": "Vowels",
        "items": VOWELS,
    },
    "SYLLABIC_SONORANTS": {
        "label": "Syllabic sonorants",
        "items": SYLLABIC_SONORANTS,
    },
    "PALATALIZABLE": {
        "label": "Palatalizable consonants",
        "items": PALATALIZABLE,
    },
    "RETROFLEX_CONSONANTS": {
        "label": "Retroflex consonants",
        "items": RETROFLEX_CONSONANTS,
    },
    "EMPHATIC_TRANSLIT": {
        "label": "Emphatic transliteration consonants",
        "items": EMPHATIC_TRANSLIT,
    },
    "CORONALS": {
        "label": "Coronal consonants",
        "items": CORONALS,
    },
    "VOICELESS_SONORANTS": {
        "label": "Voiceless sonorants",
        "items": VOICELESS_SONORANTS,
    },
    "NONCORONAL_OBSTRUENTS": {
        "label": "Non-coronal obstruents",
        "items": NONCORONAL_OBSTRUENTS,
    },
    "VOICELESSABLE": {
        "label": "Voicelessable consonants",
        "items": VOICELESSABLE,
    },
    "SYLLABIC_EXTENDED": {
        "label": "Extended syllabic consonants",
        "items": SYLLABIC_EXTENDED,
    },
    "VOICED_BY_CARON_BELOW": {
        "label": "Voiced by caron below",
        "items": VOICED_BY_CARON_BELOW,
    },
    "CONSONANTS": {
        "label": "All consonants",
        "items": CONSONANTS,
    },
    "SIBILANTS": {
        "label": "Sibilants",
        "items": SIBILANTS,
    },
    "DORSALS": {
        "label": "Dorsal consonants",
        "items": DORSALS,
    },
    "LABIALS": {
        "label": "Labial consonants",
        "items": LABIALS,
    },

    # === Derived base groups ===
    "BASE_COMMON": {
        "label": "Bases requiring anchors for common marks",
        "items": BASE_COMMON,
    },
    "BASE_RARE": {
        "label": "Bases requiring anchors for rare marks",
        "items": BASE_RARE,
    },
    "BASE_COVERAGE": {
        "label": "Base coverage",
        "items": BASE_COVERAGE,
    },
    "BASE_HEURISTICS": {
        "label": "Bases with semantic data for anchor positioning",
        "items": BASE_HEURISTICS,
    },

    # === Mark groups ===
    "MARK_ABOVE": {
        "label": "Above",
        "items": MARK_ABOVE,
    },
    "MARK_ABOVE_RIGHT": {
        "label": "Above-right",
        "items": MARK_ABOVE_RIGHT,
    },
    "MARK_BELOW": {
        "label": "Below",
        "items": MARK_BELOW,
    },
    "MARK_BELOW_RIGHT": {
        "label": "Below-right",
        "items": MARK_BELOW_RIGHT,
    },
    "MARK_LEFT_ANGLE": {
        "label": "Left angle (above)",
        "items": MARK_LEFT_ANGLE,
    },
    "MARK_CEDILLA": {
        "label": "Cedilla",
        "items": MARK_CEDILLA,
    },
    "MARK_OVERLAY": {
        "label": "Overlay",
        "items": MARK_OVERLAY,
    },
    "MARK_DOUBLE": {
        "label": "Double marks",
        "items": MARK_DOUBLE,
    },
    "MARK_LEGACY": {
        "label": "Legacy marks",
        "items": MARK_LEGACY,
    },
    "MARK_LINE": {
        "label": "Line marks",
        "items": MARK_LINE,
    },
    "MARK_SUPERSCRIPT_CONSONANT": {
        "label": "Superscript consonant marks",
        "items": MARK_SUPERSCRIPT_CONSONANT,
    },
    "MARK_CAP" : {
        "label": "Marks with capital alternates",
        "items": MARK_CAP,
    },
    "MARK_SC" : {
        "label": "Marks on small capitals",
        "items": MARK_SC,
    },
    "MARK_GREEK": {
        "label": "Greek marks",
        "items": MARK_GREEK,
    },
    "MARK_COMMON": {
        "label": "Common combining marks",
        "items": MARK_COMMON,
    },
    "MARK_RARE": {
        "label": "Rare combining marks",
        "items": MARK_RARE,
    },
}

# GPOS class index of mark in Libertinus fonts
mark_class_index = {
    # above 0
    0x0300: 0, 0x0301: 0, 0x0302: 0, 0x0303: 0, 0x0304: 0, 0x0306: 0, 
    0x0307: 0, 0x0308: 0, 0x0309: 0, 0x030A: 0, 0x030B: 0, 0x030C: 0, 
    0x030D: 0, 0x030F: 0, 0x0310: 0, 0x0311: 0, 0x0312: 0, 0x0313: 0, 
    0x033D: 0, 0x033E: 0, 0x033F: 0,
    0x030E: 0, 0x0346: 0, 0x034A: 0, 0x034B: 0, 0x034C: 0, 0x0350: 0, 
    0x0351: 0, 0x0352: 0, 0x0357: 0, 0x035B: 0,

    # above right 1
    0x0315: 1, 0x0358: 1,

    # below 2
    0x0316: 2, 0x0317: 2, 0x0318: 2, 0x0319: 2, 0x031C: 2, 0x0320: 2, 
    0x0323: 2, 0x0324: 2, 0x0325: 2, 0x0326: 2, 0x0329: 2, 0x032A: 2, 
    0x032B: 2, 0x032C: 2, 0x032D: 2, 0x032E: 2, 0x032F: 2,
    0x031D: 2, 0x031E: 2, 0x031F: 2, 0x0330: 2, 0x0331: 2, 0x0333: 2, 
    0x0339: 2, 0x033A: 2, 0x033B: 2, 0x033C: 2, 0x0347: 2, 0x0348: 2, 
    0x0349: 2, 0x034D: 2, 0x034E: 2,

    # left angle 3
    0x031A: 3,

    # below right 4
    0x0321: 4, 0x0322: 4, 0x0328: 4,

    # cedilla 5
    0x0327: 5,

    # overlay 6
    0x0334: 6, 0x0335: 6, 0x0336: 6, 0x0337: 6, 0x0338: 6,
}
