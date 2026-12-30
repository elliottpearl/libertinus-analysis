"""
Stage 9e (2026-12-24): corrections of the Latin kerning (tex/kerning_test_sheet.pdf).

The kern lookup of the source font, with:
1. semibold italic: semibold's lookup in place of its own 246 pairs (one of them, Q before
   a closing parenthesis, was -399), in every language system that has no kerning;
2. CHANGED: cells of the class table whose value disagrees with the comparison fonts
   (O D Q before V W were 37 apart in regular and italic), LIGHT_CHANGED and SEMIBOLD_CHANGED;
   letters without a class there get a new one (L and M in semibold, the straight capitals
   as second letter in regular and italic);
3. letters the designer did not class put in the class of the plain letter: the accented
   ones, and the IPA letters of LOOKALIKE;
4. marks ignored, so that a letter with a separate mark is kerned like the letter, but not
   the marks of STOPS, wide or beside the letter, which would run into the next glyph;
5. a pair subtable before the class table, for the pairs that need another value: an accent
   that would come nearer the other letter than MIN_GAP (the kern is reduced), and COLLIDE,
   brackets, f and tailed letters moved apart to MIN_GAP; G_J and APART, g before j and f,
   ogoneks and ¿ ¡ before j; MOVED_ACCENTS, the accents of i that the patch moved.

The designer's own spreading of H I N (and T U V W Y) before T U V W Y is kept, and made
symmetrical (T H like H T).
The lookup keeps its index, so stage 9d's stays the last. Greek, Cyrillic and small
capitals (their own lookups in regular and italic) are not touched.
"""

import copy
import io
import operator
import unicodedata as ud
from pathlib import Path

import uharfbuzz as hb
from fontTools.otlLib.builder import buildCoverage, buildPairPosGlyphs, buildValue
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables

from .font_source import open_original

MIN_GAP = 30
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = UPPER.lower()
RIGHT_PUNCT = ".,-)]’"
LEFT_PUNCT = "([‘"
# Medians of the comparison fonts, rounded; O before V W: semibold's own value.
CHANGED = {**{a + b: -24 for a in "DOQ" for b in "VW"}, "LT": -55, "LV": -65, "LW": -50, "LY": -60, **{a + b: -80 for a in "PF" for b in ".,"},
           **{"F" + b: -40 for b in "eocdqa"}, **{"P" + b: -25 for b in "eocdqa"}}
STRAIGHT = "BDEFHIKLNPR"
# The designer spread H T, H V in these styles but not the mirror images T H, V H.
LIGHT_CHANGED = {"AU": -45, **{"T" + b: 37 for b in STRAIGHT}, **{a + b: 24 for a in "UVWY" for b in STRAIGHT}}
# V W before e o a: semibold's own -49 and -44 left more space than regular's -80 and -60
# (the W of these styles was also 20 too wide, stage 2b). M was left out of the spreading.
# W_LOOSER: stage 2b took 20 from the right of W, which W's own kerns had allowed for. With 10
# back, W stands to e o a A . , as V does (as in regular). -65 and -50 are V's values plus 10.
W_LOOSER = 10
SEMIBOLD_CHANGED = {**{"V" + b: -75 for b in "eocdq"}, **{"V" + b: -60 for b in "ags"},
                    **{"W" + b: -75 + W_LOOSER for b in "eocdq"}, **{"W" + b: -60 + W_LOOSER for b in "ags"},
                    "Ay": -50, "Av": -55, "Aw": -55, "Au": -30, "Ky": -40,
                    "HM": 24, "IM": 24, "KM": 37, "XM": 37, **{"M" + b: 24 for b in STRAIGHT}}
# f before round letters: the released font had +36 before a and -36 before e, semibold's lookup has 0, and f stood
# farther from them than italic's does (tex/j_f_spacing_test_sheet.pdf, 2026-12-26).
SEMIBOLD_ITALIC_CHANGED = {"f" + b: -25 for b in "aeocdq"}
LOOKALIKE = {"ɔ": "o", "ə": "e", "ɛ": "e", "ʋ": "v", "ɣ": "y", "ɵ": "o", "ɸ": "o", "ɑ": "a", "ʌ": "v", "Ɔ": "O", "ỿ": "y"}
TAILED = "ʃʒɲʄʆɟʝjɳɖɭʂʐɽŋɠʠʈɻɱ"
COLLIDE = [a + b for a in "([" for b in TAILED + "f"] + [a + b for a in TAILED for b in ")]"] + ["f" + c for c in "BDEFHIKLMNPRUXZ"]
# g before j, whose tail runs into g's lower bowl (tex/gj_kerning_test_sheet.pdf, 2026-12-26): the nearest
# distance, not the horizontal one, becomes at least MIN_GAP. For the accented forms of both letters too.
G_J = {"regular": 10, "italic": 55, "semibold": 50, "semibold_italic": 75}
# Other pairs moved apart to MIN_GAP by the nearest distance (same sheet, approved 2026-12-26): the italic f descends
# into g; an ogonek, and the foot of ¿ and ¡, meet j's tail. The accented forms of g and j have the kern too.
_STYLES = ("regular", "italic", "semibold", "semibold_italic")
APART = {"gf": (0, 40, 0, 75), "ąj": (65, 95, 85, 105), "ęj": (0, 35, 25, 30), "įj": (50, 100, 60, 45), "ǫj": (0, 5, 0, 15),
         "ųj": (30, 90, 30, 100), "Įj": (35, 110, 60, 65), "¿j": (10, 50, 35, 50), "¡j": (0, 30, 30, 30)}
# Accents of i and l that font_patching_accents.py moved nearer the next letter (approved with the move, 2026-12-27):
# (first letters, second letters): kern, which makes the nearest distance at least MIN_GAP.
MOVED_ACCENTS = {
    "semibold": {("íĩĭǐ", "]"): 35, ("ïḯ", "]ʔʕ"): 25, ("ī", "ʔʕ"): 25, ("î", "ʔʕ"): 15, ("ȋ", "ʔʕ"): 10, ("ïḯī", "?"): 15,
                 ("íĩĭǐ", "b"): 20},
    "semibold_italic": {("f", "ïḯ"): 60, ("ʃʄ", "ïḯ"): 85, ("f", "ǐ"): 30, ("ʃʄ", "ǐ"): 60, ("ʃʄ", "ỉ"): 20, ("ʔ", "ïḯ"): 20},
    "italic": {("ịḷḹ", "j"): 15, ("ḭ", "g"): 20, ("ḭ", "f"): 55},
}
STOPS = "\u030B\u030F\u0315\u031A\u0358"


class Gaps:
    """Kerning (HarfBuzz) and the smallest horizontal ink distance between two characters."""

    BANDS, LOW, STEP = 140, -300, 10

    def __init__(self, font):
        """font: a TTFont (compiled in memory) or a path."""
        if isinstance(font, TTFont):
            stream = io.BytesIO()
            font.save(stream)
            data = stream.getvalue()
        else:
            data = Path(font).read_bytes()
        self.tt = TTFont(io.BytesIO(data))
        self.cmap = self.tt.getBestCmap()
        self.glyphs = self.tt.getGlyphSet()
        self.scale = 1000 / self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob(data)))
        self.profiles, self.kerns, self.nearest = {}, {}, {}

    def shape(self, text, kern=True):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(self.hb, b, {"kern": kern, "liga": False, "calt": False, "clig": False})
        return b

    def kern(self, text):
        if text not in self.kerns:
            buffer = self.shape(text)
            on = sum(p.x_advance for p in buffer.glyph_positions)
            if any(map(ud.combining, text)):  # other lookups move advances too (stage 9c): compare with kerning off
                off = sum(p.x_advance for p in self.shape(text, False).glyph_positions)
            else:
                off = sum(self.hb.get_glyph_h_advance(i.codepoint) for i in buffer.glyph_infos)
            self.kerns[text] = round((on - off) * self.scale)
        return self.kerns[text]

    def profile(self, name):
        if name not in self.profiles:
            left, right = [1e4] * self.BANDS, [-1e4] * self.BANDS
            outer = self

            class Pen(BasePen):
                def add(self, x, y):
                    i = min(outer.BANDS - 1, max(0, int((y * outer.scale - outer.LOW) // outer.STEP)))
                    left[i], right[i] = min(left[i], x * outer.scale), max(right[i], x * outer.scale)

                def _moveTo(self, p):
                    self.start = p

                def _lineTo(self, p):
                    a = self._getCurrentPoint()
                    for t in range(121):
                        self.add(a[0] + (p[0] - a[0]) * t / 120, a[1] + (p[1] - a[1]) * t / 120)

                def _curveToOne(self, b, c, d):
                    a = self._getCurrentPoint()
                    for j in range(61):
                        t = j / 60
                        self.add(*((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t**3 * d[i] for i in (0, 1)))

                def _closePath(self):
                    self._lineTo(self.start)

            rec = DecomposingRecordingPen(self.glyphs)
            self.glyphs[name].draw(rec)
            rec.replay(Pen(self.glyphs))
            self.profiles[name] = left, right, self.glyphs[name].width * self.scale
        return self.profiles[name]

    def distance(self, a, b, offset):
        """Ink distance of glyph b, its origin `offset` right of a's origin; heights within 20 count as the same."""
        if b not in self.nearest:
            left = self.profile(b)[0]
            self.nearest[b] = [min(left[max(0, i - 2) : i + 3]) for i in range(self.BANDS)]
        return min(map(operator.sub, self.nearest[b], self.profile(a)[1])) + offset

    def gap(self, pair, kern=None):
        a, b = (self.cmap[ord(c)] for c in pair)
        return round(self.distance(a, b, self.profile(a)[2] + (self.kern(pair) if kern is None else kern)))


def base(char):
    """The letter whose kerning `char` should have, or None."""
    if char in LOOKALIKE:
        return LOOKALIKE[char]
    d = ud.normalize("NFD", char)
    return d[0] if len(d) > 1 and d[0] in UPPER + LOWER else None


def _kerns_av(st):
    if "A" not in st.Coverage.glyphs:
        return False
    if st.Format == 1:
        return any(r.SecondGlyph == "V" for a, s in zip(st.Coverage.glyphs, st.PairSet) if a == "A" for r in s.PairValueRecord)
    return "V" in st.ClassDef2.classDefs


def latin_lookup(gpos):
    """Index of the kern lookup that kerns Latin A V."""
    script = next(r.Script for r in gpos.ScriptList.ScriptRecord if r.ScriptTag == "latn")
    features = [gpos.FeatureList.FeatureRecord[i] for i in script.DefaultLangSys.FeatureIndex]
    lookups = {i for f in features if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex}
    found = [i for i in lookups if gpos.LookupList.Lookup[i].LookupType == 2 and any(_kerns_av(st) for st in gpos.LookupList.Lookup[i].SubTable)]
    if len(found) != 1:
        raise ValueError(f"Latin kern lookup: {found}")
    return found[0]


def _source_lookup(ttfont, style):
    """The style's class-based kern lookup from the source fonts; semibold italic takes semibold's."""
    donor = open_original("semibold" if style == "semibold_italic" else style)["GPOS"].table
    lookup = copy.deepcopy(donor.LookupList.Lookup[latin_lookup(donor)])
    if [st.Format for st in lookup.SubTable] != [2]:
        raise ValueError("expected one class subtable in the Latin kern lookup")
    st, order = lookup.SubTable[0], set(ttfont.getGlyphOrder())
    left = {n: st.ClassDef1.classDefs.get(n, 0) for n in st.Coverage.glyphs if n in order}
    right = {n: c for n, c in st.ClassDef2.classDefs.items() if n in order}
    return lookup, st, left, right


def _kern_everywhere(gpos):
    """Give latn's kern feature to the Latin, Greek and default language systems without one."""
    records = gpos.FeatureList.FeatureRecord
    scripts = {r.ScriptTag: r.Script for r in gpos.ScriptList.ScriptRecord}
    is_kern = lambda i: records[i].FeatureTag == "kern"
    kern = next(i for i in scripts["latn"].DefaultLangSys.FeatureIndex if is_kern(i))
    added = []
    for tag in ("DFLT", "grek", "latn"):
        if tag not in scripts:
            continue
        systems = [("dflt", scripts[tag].DefaultLangSys), *((r.LangSysTag.strip(), r.LangSys) for r in scripts[tag].LangSysRecord)]
        for name, system in systems:
            if system is not None and not any(map(is_kern, system.FeatureIndex)):
                system.FeatureIndex.append(kern)
                system.FeatureCount = len(system.FeatureIndex)
                added.append(f"{tag}/{name}")
    return added


def _filter_marks(ttfont, lookup, cmap):
    """Ignore every mark but STOPS."""
    gdef = ttfont["GDEF"].table
    if getattr(gdef, "MarkGlyphSetsDef", None) is None:
        gdef.MarkGlyphSetsDef = otTables.MarkGlyphSetsDef()
        gdef.MarkGlyphSetsDef.MarkSetTableFormat = 1
        gdef.MarkGlyphSetsDef.Coverage = []
        gdef.Version = max(gdef.Version, 0x00010002)
    sets = gdef.MarkGlyphSetsDef.Coverage
    sets.append(buildCoverage([cmap[ord(c)] for c in STOPS if ord(c) in cmap], ttfont.getReverseGlyphMap()))
    gdef.MarkGlyphSetsDef.MarkSetCount = len(sets)
    lookup.LookupFlag = 0x10  # UseMarkFilteringSet
    lookup.MarkFilteringSet = len(sets) - 1


def _pair_values(before, now, changed):
    """{pair: value} where the class table does not give the value wanted. before: the font
    with the source's classes; now: with the letters added to them."""
    accented = [chr(c) for c in now.cmap if 0xC0 <= c < 0x250 or 0x1E00 <= c < 0x1F00 or chr(c) in LOOKALIKE]
    accented = {c: base(c) for c in accented if base(c)}
    plain = {c: c for c in UPPER + LOWER}
    # Æ Ø Ŧ and others in the designer's classes: their own model
    st = [s for s in now.tt["GPOS"].table.LookupList.Lookup[latin_lookup(now.tt["GPOS"].table)].SubTable if s.Format == 2][-1]
    classed = {*st.Coverage.glyphs, *st.ClassDef2.classDefs}
    plain.update({chr(c): chr(c) for c, n in now.cmap.items() if 0xC0 <= c < 0x250 and n in classed and chr(c) not in accented})
    want = lambda p: changed.get(p, now.kern(p))
    out = {}

    def check(a, b, model):
        value = want(model)
        if before.kern(a + b) and model not in changed:
            value = before.kern(a + b)  # the designer's own
        elif a + b != model and value < 0:
            room = min(MIN_GAP, now.gap(model, value))
            value = max(value, min(0, value + room - now.gap(a + b, value)))
        if value != now.kern(a + b):
            out[a + b] = value

    for p in changed:
        check(*p, p)
    for c, m in accented.items():
        for o, n in [*plain.items(), *((p, p) for p in RIGHT_PUNCT), *accented.items()]:
            check(c, o, m + n)
        for o in [*plain, *LEFT_PUNCT]:
            check(o, c, o + m)
    for p in COLLIDE:
        if all(ord(c) in now.cmap for c in p) and now.gap(p) < MIN_GAP:
            out[p] = now.kern(p) + MIN_GAP - now.gap(p)
    return out


def _add_classes(st, left, right, cmap, changed):
    """Class the letters of `changed` that have none, one class for those with the same values."""
    rows, columns = {}, {}
    for (a, b), value in changed.items():
        a, b = cmap[ord(a)], cmap[ord(b)]
        if a not in left:
            rows.setdefault(a, []).append((b, value))
        if b not in right:
            columns.setdefault(b, []).append((a, value))
    for side, new in ((left, rows), (right, columns)):
        groups = {}
        for name, values in new.items():
            groups.setdefault(tuple(sorted(values)), []).append(name)
        for names in groups.values():
            if side is left:
                record = copy.deepcopy(st.Class1Record[0])
                for cell in record.Class2Record:
                    cell.Value1 = buildValue({"XAdvance": 0})
                st.Class1Record.append(record)
                number = len(st.Class1Record) - 1
            else:
                for record in st.Class1Record:
                    cell = copy.deepcopy(record.Class2Record[0])
                    cell.Value1 = buildValue({"XAdvance": 0})
                    record.Class2Record.append(cell)
                number = len(st.Class1Record[0].Class2Record) - 1
            side.update(dict.fromkeys(names, number))
    st.Class1Count, st.Class2Count = len(st.Class1Record), len(st.Class1Record[0].Class2Record)


def _split_w(st, left, cmap):
    """Give W and its accented forms a class of their own, V's kerns loosened by W_LOOSER
    where they tighten by more than 40 (r and u, at -39, already match V's)."""
    old = left["W"]
    names = [n for n in left if left[n] == old and (n in ("W", "W.alt") or n in {cmap[c] for c in cmap if ud.normalize("NFD", chr(c))[0] == "W"})]
    record = copy.deepcopy(st.Class1Record[old])
    for cell in record.Class2Record:
        value = getattr(cell.Value1, "XAdvance", 0) if cell.Value1 else 0
        if value < -40:
            cell.Value1 = buildValue({"XAdvance": value + W_LOOSER})
    st.Class1Record.append(record)
    st.Class1Count = len(st.Class1Record)
    left.update(dict.fromkeys(names, st.Class1Count - 1))


def _whole_cell(pair, left, right, cmap, changed):
    """Whether every pair of plain letters in the pair's cell is to get the same value.
    If not, the pair subtable takes the pair, and the others keep theirs."""
    a, b = (cmap[ord(c)] for c in pair)
    letters = UPPER + LOWER
    firsts = [c for c in letters if left.get(cmap[ord(c)], -1) == left[a]] or [pair[0]]
    seconds = [c for c in letters if right.get(cmap[ord(c)], -1) == right[b]] or [pair[1]]
    return all(changed.get(x + y) == changed[pair] for x in firsts for y in seconds)


def patch_kerning(ttfont, style, extra=None):
    """extra: {pair: value} over CHANGED, for a test sheet. Starts from the source font's
    lookup, so it can also be run on a font that is already patched."""
    changed = {**CHANGED, **(SEMIBOLD_CHANGED if style.startswith("semibold") else LIGHT_CHANGED),
               **(SEMIBOLD_ITALIC_CHANGED if style == "semibold_italic" else {}), **(extra or {})}
    lines = []
    gpos, cmap = ttfont["GPOS"].table, ttfont.getBestCmap()
    index = latin_lookup(gpos)
    lookup, st, left, right = _source_lookup(ttfont, style)

    def install():
        st.Coverage.glyphs = sorted(left, key=ttfont.getGlyphID)
        st.ClassDef1.classDefs = {n: c for n, c in left.items() if c}
        st.ClassDef2.classDefs = dict(right)
        gpos.LookupList.Lookup[index] = lookup

    if style.startswith("semibold"):
        _split_w(st, left, cmap)
    install()
    before = Gaps(ttfont)

    _add_classes(st, left, right, cmap, changed)
    for (a, b), value in changed.items():
        if not _whole_cell(a + b, left, right, cmap, changed):
            continue
        record = st.Class1Record[left[cmap[ord(a)]]].Class2Record[right[cmap[ord(b)]]]
        record.Value1 = buildValue({"XAdvance": value})
    if any(r.Value2 for c in st.Class1Record for r in c.Class2Record if getattr(r, "Value2", None)):
        raise ValueError("the class table has second values")

    added = [0, 0]
    for code, name in cmap.items():
        model = base(chr(code)) if 0xC0 <= code < 0x250 or 0x1E00 <= code < 0x1F00 or chr(code) in LOOKALIKE else None
        if model:
            for k, side in enumerate((left, right)):
                if name not in side and cmap[ord(model)] in side:
                    side[name] = side[cmap[ord(model)]]
                    added[k] += 1
    install()
    values = _pair_values(before, Gaps(ttfont), changed)
    gs, js = ([chr(c) for c in cmap if chr(c) == x or base(chr(c)) == x] for x in "gj")
    js += [c for c in "ȷ" if ord(c) in cmap]
    values.update({a + b: G_J[style] for a in gs for b in js})
    for (a, b), kerns in APART.items():
        if kern := kerns[_STYLES.index(style)]:
            values.update({x + y: kern for x in (gs if a == "g" else [a]) for y in (js if b == "j" else [b])})
    values.update({a + b: kern for (firsts, seconds), kern in MOVED_ACCENTS.get(style, {}).items() for a in firsts for b in seconds})
    pairs = {(cmap[ord(a)], cmap[ord(b)]): (buildValue({"XAdvance": v}), None) for (a, b), v in values.items()}
    lookup.SubTable[:0] = buildPairPosGlyphs(pairs, ttfont.getReverseGlyphMap())
    lookup.SubTableCount = len(lookup.SubTable)
    if not getattr(lookup, "MarkFilteringSet", None):
        _filter_marks(ttfont, lookup, cmap)
    lines.append(f"kerning: {added[0]} letters added to the first classes, {added[1]} to the second; {len(values)} pairs of their own")
    systems = _kern_everywhere(gpos)
    if systems:
        lines.append(f"kerning: added to {', '.join(systems)}")
    return lines
