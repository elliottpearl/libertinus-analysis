"""
Stage 9f (2026-12-24): corrections of the small-cap kerning (tex/small_caps_test_sheet.pdf).

Values that disagree with the comparison fonts (Gentium Plus, Noto Serif, STIX Two, Junicode,
Pagella, Brill: medians, rounded) are replaced; the designer's others are kept. They go in a pair
subtable before the class table, so that nothing spills over to class mates: in regular and
italic in the lookup of the small capitals, in the semibold styles in the one Latin lookup
(semibold italic's is semibold's, stage 9e, which must run first).
The accented small capitals, and accented capitals before small ones, get the plain letter's
values, reduced where an accent would come within MIN_GAP; in regular and italic the lookup
ignores marks as the Latin one does. The widths of small-cap D and E are in stage 2b.
"""

import unicodedata as ud

import uharfbuzz as hb
from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue

from .font_patching_kerning import LEFT_PUNCT, LOWER, MIN_GAP, UPPER, Gaps, latin_lookup

SMALL_PUNCT = ".,-’)]"


def _pairs(table):
    return {a + b: v for key, v in table.items() for a in key.split()[0] for b in key.split()[1]}


# First letters, second letters: value. An upper-case first letter is a capital, all others small.
ALL = _pairs({
    "f .,": -40, "p .,": -55, "t .,": -45, "u .,": -30, "vw .,": -55, "y .,": -45, "k -": -30, "a ’": -30,
    "V a": -90, "W a": -85, "Y a": -65, "F a": -60, "F cgoq": -25, "L vwy": -30,
})
LIGHT = _pairs({"T a": -55, "T cgoq": -35})
REGULAR = _pairs({"dopq -": 0})
ITALIC = _pairs({"P a": -75})
SEMIBOLD = _pairs({
    "l tvwy": -35, "t a": -30, "tvwy -": -20, "a cgoq": -15, "vwy cgoq": -20, "kx cgoq": -25,
    "T tvwxy": 0, "VW tvwxy": 0, "Y tvwy": -10, "Y x": 0, "KX tvwy": -20, "TVWY cgoq": -40, "P a": -75,
})
TOUCHING = ("qj", "Qj", "q]")


def values(style):
    semibold = style.startswith("semibold")
    return {**ALL, **(SEMIBOLD if semibold else LIGHT), **({"regular": REGULAR, "italic": ITALIC}.get(style, {}))}


class SmallGaps(Gaps):
    """Gaps with smcp on: lower-case characters are small capitals."""

    def shape(self, text, kern=True):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(self.hb, b, {"kern": kern, "smcp": True, "liga": False, "calt": False, "clig": False, "dlig": False})
        return b

    def name(self, char):
        names = [self.hb.glyph_to_string(i.codepoint) for i in self.shape(char).glyph_infos]
        return names[0] if len(names) == 1 else None

    def gap(self, pair, kern=None):
        a, b = map(self.name, pair)
        return round(self.distance(a, b, self.profile(a)[2] + (self.kern(pair) if kern is None else kern)))


def _lookup(gpos, cmap):
    """The kern lookup that has the small capitals: in regular and italic a lookup of its own."""
    latn = next(r.Script for r in gpos.ScriptList.ScriptRecord if r.ScriptTag == "latn")
    features = [gpos.FeatureList.FeatureRecord[i] for i in latn.DefaultLangSys.FeatureIndex]
    kern = sorted({i for f in features if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex})
    found = [i for i in kern if gpos.LookupList.Lookup[i].LookupType == 2 and any(st.Format == 2 and "a.sc" in st.Coverage.glyphs for st in gpos.LookupList.Lookup[i].SubTable)]
    if len(found) != 1:
        raise ValueError(f"small-cap kern lookup: {found}")
    return found[0]


def patch_small_caps(ttfont, style):
    lines = []
    gpos = ttfont["GPOS"].table
    index, latin = _lookup(gpos, ttfont.getBestCmap()), latin_lookup(gpos)
    lookup = gpos.LookupList.Lookup[index]
    if index != latin:  # ignore marks, but the wide ones, as in the Latin lookup
        lookup.LookupFlag = 0x10
        lookup.MarkFilteringSet = gpos.LookupList.Lookup[latin].MarkFilteringSet
    g = SmallGaps(ttfont)
    table = values(style)
    want = lambda p: table.get(p, g.kern(p))
    models = {c: c for c in UPPER + LOWER}
    for code in g.cmap:
        d = ud.normalize("NFD", chr(code))
        if (0xC0 <= code < 0x250 or 0x1E00 <= code < 0x1F00) and len(d) > 1 and d[0] in UPPER + LOWER:
            name = g.name(chr(code))
            if name and (d[0] in UPPER or name.endswith(".sc")):
                models[chr(code)] = d[0]
    small = {c: m for c, m in models.items() if m in LOWER}
    out = {}
    for a, m in models.items():
        seconds = {**small, **({p: p for p in SMALL_PUNCT} if m in LOWER else {})}
        for b, n in seconds.items():
            value = want(m + n)
            if a + b != m + n and value < 0:
                room = min(MIN_GAP, g.gap(m + n, value))
                value = max(value, min(0, value + room - g.gap(a + b, value)))
            if value != g.kern(a + b):
                out[a + b] = value
    for a in LEFT_PUNCT:
        for b, n in small.items():
            if g.kern(a + b) != g.kern(a + n):
                out[a + b] = g.kern(a + n)
    for p in TOUCHING:
        if g.gap(p) < MIN_GAP:
            out[p] = g.kern(p) + MIN_GAP - g.gap(p)
    pairs = {tuple(map(g.name, p)): (buildValue({"XAdvance": v}), None) for p, v in out.items()}
    lookup.SubTable[:0] = buildPairPosGlyphs(pairs, ttfont.getReverseGlyphMap())
    lookup.SubTableCount = len(lookup.SubTable)
    plain = [p for p in out if p[0] in UPPER + LOWER and (p[1] in LOWER or p[1] in SMALL_PUNCT)]
    lines.append(f"small capitals: {len(out)} pairs, {len(plain)} of them of plain letters")
    return lines
