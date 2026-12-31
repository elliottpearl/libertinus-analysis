"""
Stage 9g (2026-12-24): accented small capitals (tex/small_cap_accents_test_sheet.pdf).

Libertinus draws 56 accented small capitals and sets ā ē ī ō ū ḫ as a small capital with a
combining mark. The other 189 accented letters stayed lowercase in small-cap text. They are now
set in the same two ways; the substitutions are in libertinus_features.py, `small_cap_accents`,
which uses `decomposition` below.

1. Anchors, the model of the small capitals:
   Y above  645, the reference of the x-height, not a scaled capital reference: the designer's
            56 have the ordinary (lowercase) accents at the lowercase height (the median of the
            anchors they imply is 648-654), 47 above the letter where an x-height letter has
            about 80. Regular's own anchors were at 685, the semibold styles' at 645.
   Y below  the capital's distance under the letter: -110, lower under J and Q.
   X        the capital's own anchor, at the same place in the shape: the fraction of the
            de-slanted width, K left out and put back. Against the designer's 56: median
            difference 3 / -10 / -2 / -14 per style.
   They replace the designer's (scattered, and missing in italic).
   FOOT     no accent's foot stands lower than 509, the designer's height for most accents. The
            double acute, double grave and hook hang lower from their anchors, in the semibold styles
            also the circumflex and caron; a contextual lookup raises them after a small capital
            (the breve to the designer's own height on ğ ă).
2. Glyphs for the 13 letters whose mark touches the letter or is a comma below (ATTACHED):
   small capital + the style's own combining mark, placed as in the capital, overlaps merged; Ơ Ư take
   the horn of the designer's capital, grown out of the bowl and the serif. Kerned as the plain small capital.
3. The comma of the eight small capitals with one, the designer's ș ț included, at COMMA_TOP, as on the full-size letters
   (2026-12-30).
"""

import unicodedata as ud

import pathops

from data.precomposed_redraw import COMMA_TOP

from fontTools.misc.bezierTools import splitCubicAtT
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.otlLib.builder import buildCoverage, buildSinglePosSubtable, buildValue
from fontTools.ttLib.tables import otTables

from .font_patching_accents import top_accent
from .font_patching_addmarks import _set_outline
from .font_patching_inherit import (
    ensure_base_record_for_glyph, find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph,
    set_anchor_in_baserec,
)
from .font_patching_kerning import Gaps
from .font_patching_markaxis import SHIFT_K, SHIFT_K_BELOW, SLOPE
from .font_patching_redraw import _replace_outline

ABOVE, BELOW = 0, 2
Y_ABOVE = 645
LETTERS = "abcdefghijklmnopqrstuvwxyz"
# Other small capitals that take their capital's anchors: glyph name of the small capital: capital
OTHER = {"ae.sc": "Æ", "oe.sc": "Œ", "oslash.sc": "Ø", "eng.sc": "Ŋ", "thorn.sc": "Þ", "eth.sc": "Ð", "dcroat.sc": "Đ",
         "lslash.sc": "Ł", "tbar.sc": "Ŧ"}
COMMA, CEDILLA, OGONEK, HORN = 0x326, 0x327, 0x328, 0x31B
ATTACHED = {"ķ": COMMA, "ļ": COMMA, "ņ": COMMA, "ŗ": COMMA, "ģ": COMMA, "ḑ": COMMA, "ȩ": CEDILLA, "ḩ": CEDILLA,
            "į": OGONEK, "ų": OGONEK, "ǫ": OGONEK, "ơ": HORN, "ư": HORN}
# Above marks on ơ ư, away from the horn: the tilde of ỡ then keeps the designer's least distance (19) from it
HORN_LEFT = {"o": {"regular": -35, "italic": -35, "semibold": -40, "semibold_italic": -40}, "u": dict.fromkeys(SLOPE, -20)}
HORN_WIDTH = {"o": (0, 30), "u": (29, 35)}  # added width, roman and italic: what regular and italic add in Ơ Ư, less 30 on italic ư
# Ohorn: the horn's foot on the outside of the bowl, and the end of its upper edge
O_HORN = {"regular": ((552, 589), (505, 620)), "italic": ((648, 588), (599, 624)), "semibold": ((568, 591), (529, 616)),
          "semibold_italic": ((695, 583), (672, 617))}
# The horn of small-cap Ư, in the coordinates of the designer's Uhorn, whose bulb it keeps: the lower edge runs
# from the stem into the horn in one softer line, and the neck has no spike (italic) and is no thinner than
# regular's (semibold); in the italics it stands 35 and 28 nearer the stem than on the capital. (move to the small capital, point of u.sc before the serif's bracket, middle of its
# serif's top, top of the stem's right edge, curves)
U_HORN = {
    "regular": ((-93, -185), (482, 338), (458, 460), (575, 530), [
        ((575, 583), (592, 604), (624, 612)), ((664, 622), (696, 648), (696, 688)), ((696, 733), (681, 770), (643, 770)),
        ((614, 770), (594, 755), (594, 731)), ((594, 711), (607, 695), (628, 690)), ((642, 687), (648, 680), (648, 671)),
        ((648, 650), (632, 645), (549, 645))]),
    "italic": ((-114, -185), (521, 207), (557, 460), (673, 574), [
        ((679, 604), (692, 612), (722, 619)), ((780, 632), (825, 664), (825, 729)), ((825, 763), (812, 789), (781, 789)),
        ((746, 789), (723, 768), (723, 738)), ((723, 696), (785, 714), (785, 682)), ((785, 657), (756, 645), (663, 645))]),
    "semibold": ((-118, -185), (496, 332), (477, 460), (614, 560), [
        ((614, 596), (632, 607), (660, 614)), ((705, 625), (732, 652), (732, 690)), ((732, 735), (702, 770), (664, 770)),
        ((632, 770), (612, 755), (612, 731)), ((612, 688), (680, 710), (680, 676)), ((680, 652), (650, 645), (580, 645))]),
    "semibold_italic": ((-140, -185), (551, 209), (559, 460), (732, 571), [
        ((737, 599), (748, 608), (772, 614)), ((840, 631), (889, 654), (889, 724)), ((889, 761), (867, 788), (825, 788)),
        ((785, 788), (760, 769), (760, 734)), ((760, 684), (817, 711), (817, 680)), ((817, 645), (788, 645), (701, 645))]),
}
# ǫ ų: how far right of the inner edge's leftmost point it meets the bowl; how far left the outer edge starts, so
# that the neck is not pinched where the bowl already rises
OGONEK_REACH = {"regular": (112, 112), "italic": (132, 132), "semibold": (118, 100), "semibold_italic": (140, 140)}
OGONEK_WIDEN = {"italic": (20, 10), "semibold_italic": (50, 15)}
# ḑ: the comma's place as a fraction of the letter's width. The designer's semibold capital Ḑ had a cedilla, further left;
# these are the places of the comma on regular's and italic's Ḑ.
COMMA_OF_D = {"semibold": 0.484, "semibold_italic": 0.523}
IOGONEK_LEFT = {"italic": 18}  # į: italic's hung over the right end of the serif
IOGONEK_TOP = 24  # į: the mark's upper end stays inside the serif
FOOT = 509  # the lowest a mark's foot may stand over a small capital: the designer's height for most accents
RAISE_FROM, RAISE_MOST = 505, 45  # marks whose foot is lower are raised, but not those made to hang much lower
BREVE = {"regular": 13, "italic": 13, "semibold": 29, "semibold_italic": 29}  # to the designer's ğ, ă; from U+0306's height since 2026-12-30
DRAWN_ATTACHED = "çşţșțąę"  # drawn by the designer: the plain letter's above anchor
TOUCHING_MARKS = {"\u0326", "\u0327", "\u0328", "\u031b"}


def _record(glyphs, name):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return pen.value


def _box(glyphs, name, slope=0.0):
    """Ink bounds, de-slanted."""
    pen = BoundsPen(None)
    _replay(_record(glyphs, name), TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
    return pen.bounds


def _replay(value, pen):
    for op, points in value:
        getattr(pen, op)(*points)


def _band(g, name, low, high, slope):
    """De-slanted (left, right) of the ink between two heights."""
    left, right, _ = g.profile(name)
    rows = [(i, g.LOW + (i + 0.5) * g.STEP) for i in range(g.BANDS)]
    rows = [(i, y) for i, y in rows if low <= y <= high and right[i] > left[i]]
    return min(left[i] - y * slope for i, y in rows), max(right[i] - y * slope for i, y in rows)


def sc_name(cmap, char):
    return {"ț": "uni021B.sc", "ţ": "uni0163.sc"}.get(char, cmap[ord(char)] + ".sc")


def scaled(x, y, new_y, source, target, slope, k):
    """An anchor at (x, y) on a letter with the de-slanted bounds `source`, carried to `target`."""
    part = (x + k - y * slope - source[0]) / (source[2] - source[0])
    return round(target[0] + part * (target[2] - target[0]) + new_y * slope - k)


def _moved(segments, dx, dy):
    return [(op, tuple((round(x + dx), round(y + dy)) for x, y in points)) for op, points in segments]


def _ends(value, *points):
    """Indices of the segments that end at each of the points, in order; the outline must have them."""
    out = []
    for point in points:
        found = [i for i, (op, pts) in enumerate(value) if pts and pts[-1] == point]
        if not found:
            raise ValueError(f"no point {point}: not the outline of the source")
        out.append(found[0])
    return out


def _horn_glyph(ttfont, letter, name, style):
    """Small-cap Ơ or Ư with the horn of the designer's capital, which grows out of the bowl or the
    serif. The capital's horn is as large as the lowercase letter's, so it is moved, not scaled."""
    glyphs, slope = ttfont.getGlyphSet(), SLOPE[style]
    small, horned = _record(glyphs, letter + ".sc"), _record(glyphs, letter.upper() + "horn")
    width = ttfont["hmtx"].metrics[letter + ".sc"][0] + HORN_WIDTH[letter]["italic" in style]
    if letter == "u":
        shift, start, end, foot, curves = U_HORN[style]
        c, d = _ends(small, start, end)
        if small[0][1][-1] == start:
            c = 0
        horn = _moved([("lineTo", (foot,)), *(("curveTo", points) for points in curves)], *shift)
        if d < c:  # the contour starts inside the part replaced
            outline = [("moveTo", (horn[-1][1][-1],)), *small[d + 1:c + 1], *horn, ("closePath", ())]
        else:
            outline = small[:c + 1] + horn + small[d + 1:]
    else:
        low, high = O_HORN[style]
        a, b = _ends(horned, low, high)
        # The foot of the horn on the small bowl, at the same place in the shape
        box, cap = _box(glyphs, "o.sc", slope), _box(glyphs, "O", slope)
        t = (low[1] - cap[1]) / (cap[3] - cap[1])
        y = box[1] + t * (box[3] - box[1])
        # The curve that ends at the bowl's top is cut at the foot; the horn's upper edge runs into the top in one
        # curve, as in the capital, leaving the horn in the capital's direction and level at the top
        k = max((i for i, (op, _) in enumerate(small) if op == "curveTo" and i < _close(small)), key=lambda i: small[i][1][-1][1])
        top = small[k][1][-1]
        side = splitCubicAtT(small[k - 1][1][-1], *small[k][1], _t_at(small[k - 1][1][-1], small[k][1], y))[0]
        horn = _moved(horned[a + 1:b + 1], side[3][0] - low[0], side[3][1] - low[1])
        hx, hy = horn[-1][1][-1]
        ux, uy = horned[b + 1][1][0][0] - high[0], horned[b + 1][1][0][1] - high[1]
        reach = 0.4 * (hx - top[0])
        run = min(reach / abs(ux), 0.85 * (top[1] - hy) / uy if uy > 0 else 9)
        join = ("curveTo", ((hx + ux * run, hy + uy * run), (top[0] + reach, top[1]), top))
        outline = _moved(small[:k] + [("curveTo", side[1:])] + horn + [join] + small[k + 1:], 0, 0)
    _set_outline(ttfont, name, outline)
    _replace_outline(ttfont, name, outline, width)
    ttfont["GDEF"].table.GlyphClassDef.classDefs[name] = 1
    return name


def _close(value):
    """Index of the end of the first (outer) contour."""
    return next(i for i, (op, _) in enumerate(value) if op == "closePath")


def _t_at(start, points, y):
    """Parameter at which a curve that rises throughout reaches height y."""
    low, high = 0.0, 1.0
    for _ in range(40):
        t = (low + high) / 2
        at = (1 - t) ** 3 * start[1] + 3 * (1 - t) ** 2 * t * points[0][1] + 3 * (1 - t) * t * t * points[1][1] + t**3 * points[2][1]
        low, high = (t, high) if at < y else (low, t)
    return low


def _point(a, points, t):
    return tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * points[0][k] + 3 * (1 - t) * t * t * points[1][k] + t**3 * points[2][k] for k in (0, 1))


def _ogonek_on_bowl(small, mark, reach, widen):
    """Small-cap Ǫ or Ų: the ogonek's inner edge runs into the bowl along the bowl's own direction, as in the
    designer's Ǫ. The plain mark ends in a stub that would stick out of the bowl's side."""
    end = _close(small)
    outer, rest = small[:end], small[end + 1:]
    segments = [(outer[i - 1][1][-1], op, points) for i, (op, points) in enumerate(outer) if i]
    if segments[-1][2][-1] != outer[0][1][0]:
        segments.append((segments[-1][2][-1], "lineTo", (outer[0][1][0],)))
    cut = max((i for i, (op, _) in enumerate(mark) if op == "lineTo"), key=lambda i: mark[i][1][-1][1])  # the stub
    inner_start, inner = mark[cut - 2][1][-1], mark[cut - 1][1]
    edge_start, edge = mark[cut][1][-1], mark[cut + 1][1]
    edge_start, edge = (edge_start[0] - widen, edge_start[1]), ((edge[0][0] - widen, edge[0][1]), *edge[1:])
    steps = [i / 400 for i in range(401)]
    samples = [(i, t, _point(a, points, t)) for i, (a, op, points) in enumerate(segments) if op == "curveTo"
               for t in steps if _point(a, points, t)[1] < 130]
    x = inner_start[0] + reach
    rising = [(i, t, q) for i, t, q in samples if segments[i][2][-1][0] > segments[i][0][0]]
    i, t, meet = min(rising, key=lambda v: abs(v[2][0] - x))
    _, k, u, v = min((((q[0] - w[0]) ** 2 + (q[1] - w[1]) ** 2), k, u, v) for k, u, q in samples
                     for v in steps[::8] for w in [_point(edge_start, edge, v)])
    a, _, points = segments[i]
    head, tail = splitCubicAtT(a, *points, t)
    length = ((head[3][0] - head[2][0]) ** 2 + (head[3][1] - head[2][1]) ** 2) ** 0.5
    run = 0.4 * ((meet[0] - inner_start[0]) ** 2 + (meet[1] - inner_start[1]) ** 2) ** 0.5 / length
    toward = (meet[0] - (head[3][0] - head[2][0]) * run, meet[1] - (head[3][1] - head[2][1]) * run)
    if k == i:
        middle = [splitCubicAtT(a, *points, u)[0]]
        between = segments[i + 1:] + segments[:i]
    else:
        middle = [splitCubicAtT(segments[k][0], *segments[k][2], u)[0]]
        between = (segments[i + 1:] + segments[:i]) if k > i else segments[i + 1:] + segments[:k]
        between = between[: between.index(segments[k])] if k > i else between
    out = [("moveTo", (meet,)), ("curveTo", tail[1:]), *((op, pts) for _, op, pts in between), ("curveTo", middle[0][1:]),
           ("curveTo", splitCubicAtT(edge_start, *edge, v)[1][1:])]
    out += [(op, pts) for op, pts in mark[cut + 2:-1]]
    if out[-1][1][-1] != mark[0][1][0]:
        out.append(("lineTo", mark[0][1]))
    out += mark[1:cut - 1] + [("curveTo", (inner[0], toward, meet)), ("closePath", ())]
    return _moved(out + rest, 0, 0)


def _new_glyph(ttfont, g, char, style):
    glyphs, cmap, slope = ttfont.getGlyphSet(), ttfont.getBestCmap(), SLOPE[style]
    mark = cmap[ATTACHED[char]]
    letter = ud.normalize("NFD", char)[0]
    small, capital, accented = letter + ".sc", letter.upper(), cmap[ord(char.upper())]
    box, cap = _box(glyphs, small, slope), _box(glyphs, capital, slope)
    outer = _box(glyphs, mark)
    if ATTACHED[char] == HORN:
        return _horn_glyph(ttfont, letter, cmap[ord(char)] + ".sc", style), small
    low, high = (-200, -60) if ATTACHED[char] == COMMA else (-170, -110)
    place, alone = _band(g, accented, low, high, slope), _band(g, mark, low, high, slope)
    middle = COMMA_OF_D[style] if char == "ḑ" and style in COMMA_OF_D else (sum(place) / 2 - cap[0]) / (cap[2] - cap[0])
    dx = box[0] + middle * (box[2] - box[0]) - sum(alone) / 2
    dy = _box(glyphs, "uni0219.sc")[1] - outer[1] if ATTACHED[char] == COMMA else 0
    dx += dy * slope
    dx -= IOGONEK_LEFT.get(style, 0) if char == "į" else 0
    moved = _moved(_record(glyphs, mark), round(dx), round(dy))
    if char == "į":
        moved = [(op, tuple((x, min(y, IOGONEK_TOP)) for x, y in points)) for op, points in moved]
    if char in "ǫų":
        rounded = _ogonek_on_bowl(_record(glyphs, small), moved, OGONEK_REACH[style][char == "ų"], OGONEK_WIDEN.get(style, (0, 0))[char == "ų"])
    else:
        path = pathops.Path()
        glyphs[small].draw(path.getPen(glyphSet=glyphs))
        _replay(moved, path.getPen(glyphSet=glyphs))
        path.simplify(fix_winding=True, keep_starting_points=True, clockwise=False)
        out = RecordingPen()
        path.draw(out)
        rounded = _moved(out.value, 0, 0)
    width = ttfont["hmtx"].metrics[small][0]
    name = cmap[ord(char)] + ".sc"
    _set_outline(ttfont, name, rounded)
    _replace_outline(ttfont, name, rounded, width)
    ttfont["GDEF"].table.GlyphClassDef.classDefs[name] = 1
    return name, small


def _kern_like(ttfont, pairs):
    """Give each new glyph the kerning of its plain small capital, on both sides."""
    order = ttfont.getReverseGlyphMap(rebuild=True)
    for lookup in ttfont["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        for st in lookup.SubTable:
            sets = dict(zip(st.Coverage.glyphs, st.PairSet)) if st.Format == 1 else None
            for new, old in pairs:
                if st.Format == 2:
                    if old in st.Coverage.glyphs:
                        st.Coverage.glyphs.append(new)
                        if old in st.ClassDef1.classDefs:
                            st.ClassDef1.classDefs[new] = st.ClassDef1.classDefs[old]
                    if old in st.ClassDef2.classDefs:
                        st.ClassDef2.classDefs[new] = st.ClassDef2.classDefs[old]
                    continue
                for pair_set in sets.values():
                    for record in list(pair_set.PairValueRecord):
                        if record.SecondGlyph == old:
                            copied = type(record)()
                            copied.SecondGlyph, copied.Value1 = new, record.Value1
                            copied.Value2 = getattr(record, "Value2", None)
                            pair_set.PairValueRecord.append(copied)
                if old in sets:
                    first = type(sets[old])()
                    first.PairValueRecord = list(sets[old].PairValueRecord)
                    sets[new] = first
            if sets is None:
                st.Coverage.glyphs.sort(key=order.get)
                continue
            for pair_set in sets.values():
                pair_set.PairValueRecord.sort(key=lambda r: order[r.SecondGlyph])
                pair_set.PairValueCount = len(pair_set.PairValueRecord)
            st.Coverage.glyphs = sorted(sets, key=order.get)
            st.PairSet = [sets[n] for n in st.Coverage.glyphs]
            st.PairSetCount = len(st.PairSet)


def _raise_marks(ttfont, style, lookup_index):
    """In `mark`, after the other lookups: the first above mark after a small capital, if its foot would
    stand below FOOT, is raised to it (the breve to the designer's own height)."""
    gpos, cmap, order = ttfont["GPOS"].table, ttfont.getBestCmap(), ttfont.getReverseGlyphMap(rebuild=True)
    glyphs, values, above = ttfont.getGlyphSet(), {}, []
    for st in find_mark_to_base_subtables(ttfont, lookup_index):
        for name, record in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
            if record.Class != ABOVE:
                continue
            above.append(name)
            box = _box(glyphs, name) if not name.endswith((".cap", ".sups")) else None
            foot = box[1] + Y_ABOVE - record.MarkAnchor.YCoordinate if box else FOOT
            if foot < RAISE_FROM and FOOT - foot <= RAISE_MOST:
                values[name] = round(FOOT - foot)
    values[cmap[0x306]] = BREVE[style]
    small = [n for n in ttfont.getGlyphOrder() if n.endswith(".sc")]
    lookups = gpos.LookupList.Lookup
    single = otTables.Lookup()
    single.LookupType, single.LookupFlag = 1, 0
    single.SubTable = [buildSinglePosSubtable({n: buildValue({"YPlacement": v}) for n, v in values.items()}, order)]
    single.SubTableCount = 1
    sets = ttfont["GDEF"].table.MarkGlyphSetsDef
    sets.Coverage.append(buildCoverage(above, order))
    sets.MarkSetCount = len(sets.Coverage)
    st = otTables.ChainContextPos()
    st.Format, st.LookupType = 3, 8
    st.BacktrackCoverage, st.BacktrackGlyphCount = [buildCoverage(small, order)], 1
    st.InputCoverage, st.InputGlyphCount = [buildCoverage(values, order)], 1
    st.LookAheadCoverage, st.LookAheadGlyphCount = [], 0
    action = otTables.PosLookupRecord()
    action.SequenceIndex, action.LookupListIndex = 0, len(lookups)
    st.PosLookupRecord, st.PosCount = [action], 1
    chain = otTables.Lookup()
    chain.LookupType, chain.LookupFlag, chain.MarkFilteringSet = 8, 0x10, len(sets.Coverage) - 1
    chain.SubTable, chain.SubTableCount = [st], 1
    lookups += [single, chain]
    gpos.LookupList.LookupCount = len(lookups)
    for record in gpos.FeatureList.FeatureRecord:
        if record.FeatureTag == "mark" and lookup_index in record.Feature.LookupListIndex:
            record.Feature.LookupListIndex.append(len(lookups) - 1)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    return f"small capitals: raised after them: {values}"


def patch_small_cap_accents(ttfont, style, lookup_index):
    cmap, g, lines = ttfont.getBestCmap(), Gaps(ttfont), []
    # The designer's ș ț first: the new glyphs take the comma's height from ș
    rise = [top_accent(ttfont, style, sc_name(cmap, char), COMMA_TOP, tall=True) for char in "șț"]
    lines.append(f"small capitals ș ț: top of the comma at {COMMA_TOP} ({rise[0]:+d}, {rise[1]:+d})")
    new = [_new_glyph(ttfont, g, char, style) for char in ATTACHED]
    lines.append(f"small capitals added: {', '.join(n for n, _ in new)}")
    _kern_like(ttfont, new)

    glyphs, slope = ttfont.getGlyphSet(), SLOPE[style]
    sub = find_mark_to_base_subtables(ttfont, lookup_index)[0]
    changed = []
    for small, capital in {**{c + ".sc": c.upper() for c in LETTERS}, **OTHER}.items():
        capital = cmap[ord(capital)]
        record = get_base_record_for_glyph(sub, capital)[0]
        box, cap = _box(glyphs, small, slope), _box(glyphs, capital, slope)
        for cls, k in ((ABOVE, SHIFT_K[style]), (BELOW, SHIFT_K_BELOW[style])):
            anchor = get_anchor_from_baserec(record, cls) if record else None
            if anchor is None:
                continue
            y = Y_ABOVE if cls == ABOVE else round(anchor[1] + (box[1] - cap[1] if anchor[1] < -110 else 0))
            x = scaled(*anchor, y, cap, box, slope, k)
            target = ensure_base_record_for_glyph(sub, small)[0]
            old = get_anchor_from_baserec(target, cls)
            set_anchor_in_baserec(target, cls, x, y)
            changed.append((small, cls, old, (x, y)))
    for name, plain in [*new, *((sc_name(cmap, c), ud.normalize("NFD", c)[0] + ".sc") for c in DRAWN_ATTACHED)]:
        source = get_base_record_for_glyph(sub, plain)[0]
        horn = name in [cmap[ord(c)] + ".sc" for c in "ơư"]
        for cls in (ABOVE, BELOW) if horn else (ABOVE,):
            x, y = get_anchor_from_baserec(source, cls)
            set_anchor_in_baserec(ensure_base_record_for_glyph(sub, name)[0], cls, x + (HORN_LEFT[plain[0]][style] if horn and cls == ABOVE else 0), y)
    had = sum(old is not None for _, _, old, _ in changed)
    lines.append(f"small capitals: {len(changed)} above and below anchors scaled from the capitals, {had} over the designer's")
    lines.append(_raise_marks(ttfont, style, lookup_index))
    return lines


# ------------------------------------------------------------
# Substitutions (used by libertinus_features.small_cap_accents)
# ------------------------------------------------------------

def decomposition(char, cmap, glyphs):
    """Small-cap glyph names for an accented lowercase letter: the small capital, with the mark that
    touches it if there is one, then the other marks. None if there is no small capital."""
    d = ud.normalize("NFD", char)
    letter, marks = d[0], list(d[1:])
    letter = {"ſ": "s", "ı": "i", "ȷ": "j"}.get(letter, letter)
    if ord(letter) not in cmap:
        return None
    first = letter + ".sc" if letter in LETTERS else cmap[ord(letter)] + ".sc"
    touching = [m for m in marks if m in TOUCHING_MARKS]
    if touching:
        whole = ud.normalize("NFC", letter + touching[0])
        if len(whole) != 1:
            return None
        first = sc_name(cmap, whole)
        marks.remove(touching[0])
    if first not in glyphs or any(ord(m) not in cmap for m in marks):
        return None
    return [first, *(cmap[ord(m)] for m in marks)]
