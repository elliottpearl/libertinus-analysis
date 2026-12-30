# font_patching_attached.py
"""
Attached marks, cedilla and overlays, stage 9a2 of the patching pipeline (after every
other anchor stage of the main lookup, before the dotless forms copy their
letters' anchors). 2026-12-29.

    attached   ogonek U+0328, palatalized hook U+0321, retroflex hook U+0322
    cedilla    cedilla U+0327
    overlay    tilde U+0334, bars U+0335 U+0336, solidus U+0337 U+0338

Each group is one anchor class, so a letter has one anchor for all its marks.
The designer's base anchors of these classes are deleted (most were one anchor
copied to letters of every width) and set anew on the letters listed here;
only the small capitals keep theirs. Italic had one overlay base (J.alt),
semibold no overlay class: this stage adds it, as the last class.

Which letters get an anchor, and which rule each follows, was chosen by hand
from the letterforms; the position is then measured on the outline.

Attached. The model is the style's own precomposed letters: the drawn ogonek
of į ǫ Ą Ę gives its place on every letter of the same shape.

    STEM, RIGHT_STEM   as į: the ogonek stands as far from the stem's axis
    ROUND              as ǫ: ... from the middle of the bowl's foot
    FOOT               as Ą, Ę: at the same fraction of the (right) foot
    SPUR               ʉ ɯ ɑ, whose stem ends in a roman spur in every style: the
                       ogonek's upper end on the stem's axis, about as in the
                       roman ų. The spur slopes up, so a tip under it would show
    APEX               V: the ogonek's upper tip wholly inside the point, raised
                       as little as that takes

The hooks get mark anchors that put their stroke on the axis of the stem
where the ogonek stands as in į, so that they continue the stem as in ɖ ɳ ɭ.

Cedilla. Its upper end is on the middle of the letter's foot, as in the
designer's ȩ Ȩ Ţ: the only foot, the first one (the bowl of a and u), or the
middle one (m M). It is raised where it would not overlap the foot by
CEDILLA_OVERLAP: a little on flat feet, most on the arched foot of italic z.

Overlay. X is the axis of the stem on a letter that is little more than one
(OVERLAY_STEM), else the middle of the letter's body, across the slant. Y is
half the x-height or half the capital height, except on the letters in BAR_Y,
where the mark goes at the height of the bar or tilde of the letter that has
one (i as ɨ, u as ʉ, t as ŧ, l as ɫ). On COUNTER letters (a ɐ g) half the x-height is where a stroke closes the bowl
and hides the mark: there it goes to the middle of the bowl's counter. The
mark's anchor is the middle of its ink.

A lowercase letter with accents above only (á ž ĩ) has the anchors of its
plain letter, measured on its own outline; V too (Ṽ). A letter of neither list
has no anchor, and the mark stands where it is drawn.
"""

import unicodedata

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib.tables import otTables

from .fontmetrics_helpers import SLOPE
from .font_patching_inherit import (
    ensure_base_record_for_glyph,
    PointPen,
    find_mark_to_base_subtables,
    glyph_points,
    glyph_segments,
    intervals,
    set_anchor_in_baserec,
)

OGONEK, PALATAL, RETROFLEX, CEDILLA = 0x0328, 0x0321, 0x0322, 0x0327
OVERLAYS = (0x0334, 0x0335, 0x0336, 0x0337, 0x0338)

# class numbers per style; semibold's overlay class is added by this stage
ATTACHED_CLASS = {"regular": 4, "italic": 4, "semibold": 3, "semibold_italic": 4}
CEDILLA_CLASS = {"regular": 5, "italic": 5, "semibold": 4, "semibold_italic": 5}
OVERLAY_CLASS = {"regular": 6, "italic": 6, "semibold": 6, "semibold_italic": 6}
NEW_CLASS = {"semibold"}

# Attached: the vowels that nasal vowels are written with, the consonants n s z of the books,
# and the consonants with an IPA retroflex or palatalized form (t d n l r s z ɺ). V: LangSci, 4 books.
STEM = "iıɨɪltr"
RIGHT_STEM = "adunɺ"
SPUR = "ʉɯɑ"
ROUND = "eoøœæɔəɛɐʊs"
FOOT = {"ʌ": "Ą", "z": "Ę"}
APEX = "V"
SAME_AS = {"ø": "o", "ǿ": "o", "Ø": "O", "Ǿ": "O"}      # measured on the other letter: the stroke crosses the foot

# Cedilla: the letters of the books (i a u o ɛ v z O), the other vowels, and m M (Marshallese). Not c e s t d h k l n r g,
# which shapers compose.
CEDILLA_FOOT = "iıɨɪIaouøɔəɛʉʊvzAOUØVZƆƐ"
CEDILLA_WHOLE = "z"       # all of the foot; in the italics its ink is in two parts at FOOT_Y
CEDILLA_MIDDLE = "mM"
CEDILLA_OVERLAP = 8       # least overlap of the cedilla with the foot; the light styles' mark ends on the baseline

# Overlay: the alphabet, and the other letters of the books and of the IPA's middle tilde.
OVERLAY_STEM = "iıjlrtfɾI"
OVERLAY_BODY = "abcdeghkmnopqsuvwxyz" + "ɐɡλ" + "ABCDEFGHJKLMNOPQRSTUVWXYZ"
# Middle of the bar of ɨ ʉ (247-257 in the four styles) and ŧ (262-264), and of the tilde of ɫ (320-330).
COUNTER = "aɐg"
BAR_Y = {"i": 252, "ı": 252, "u": 252, "t": 262, "l": 325}

FOOT_Y = 5                # the height at which a foot is measured
STEM_BAND = range(120, 301, 10)
OGONEK_BAND = range(-100, -10, 10)      # the ogonek below the letter, near where it joins


class _Font:
    """Measures of one font, all across the slant (x' = x - y tan)."""

    def __init__(self, ttfont, font_key):
        self.glyphs, self.cmap, self.slope = ttfont.getGlyphSet(), ttfont.getBestCmap(), SLOPE[font_key]
        self.xheight = max(y for _, y in self.points("x"))
        self.capheight = max(y for _, y in self.points("H"))

    def points(self, ch):
        return [(x - y * self.slope, y) for x, y in glyph_points(self.glyphs, self.cmap[ord(ch)])]

    def ink(self, ch, y):
        return intervals(glyph_segments(self.glyphs, self.cmap[ord(ch)]), self.slope, y + 0.5)

    def stem(self, ch, right=False):
        """Axis of the first or last stem: the median middle of its ink where that is narrowest."""
        found = [rows[-1 if right else 0] for y in STEM_BAND if (rows := self.ink(ch, y))]
        narrow = min(b - a for a, b in found)
        middles = sorted((a + b) / 2 for a, b in found if b - a <= 1.1 * narrow)
        return middles[len(middles) // 2]

    def foot(self, ch):
        """(left, right) of the last ink at the foot."""
        return self.ink(ch, FOOT_Y)[-1]

    def base_line(self, ch):
        """(left, right) of all the ink at the foot."""
        rows = self.ink(ch, FOOT_Y)
        return rows[0][0], rows[-1][1]

    def body(self, ch):
        """Middle of the letter's box between the baseline and the x-height or capital height."""
        top = self.capheight if ch.isupper() else self.xheight
        xs = [x for x, y in self.points(ch) if 0 <= y <= top]
        return (min(xs) + max(xs)) / 2

    def middle_foot(self, ch):
        """The middle of the ink at the foot that is nearest the middle of the letter."""
        middle = self.body(ch)
        return min(((a + b) / 2 for a, b in self.ink(ch, FOOT_Y)), key=lambda x: abs(x - middle))

    def counter(self, ch):
        """Middle (x', y) of the bowl's counter: the highest contour within the box of the letter's body."""
        contours = []
        rec = DecomposingRecordingPen(self.glyphs)
        self.glyphs[self.cmap[ord(ch)]].draw(rec)
        cur = []
        for op, args in rec.value:
            cur.append((op, args))
            if op == "closePath":
                part = PointPen(self.glyphs)
                for o, a in cur:
                    getattr(part, o)(*a)
                contours.append([(x - y * self.slope, y) for x, y in part.pts])
                cur = []
        box = lambda pts: (min(x for x, _ in pts), min(y for _, y in pts), max(x for x, _ in pts), max(y for _, y in pts))
        boxes = [b for b in map(box, contours) if 0 <= b[1] and b[3] < self.xheight]
        outer = max(map(box, contours), key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
        boxes = [b for b in boxes if outer[0] < b[0] and b[2] < outer[2]]
        x0, y0, x1, y1 = max(boxes, key=lambda b: b[3])
        return (x0 + x1) / 2, (y0 + y1) / 2

    def tip_in_apex(self, ch):
        """(x', rise): the least rise of the ogonek, and its shift, with all its ink above FOOT_Y inside the point of ch."""
        tip = [(y, *self.ink(chr(OGONEK), y)[0]) for y in range(FOOT_Y, 60) if self.ink(chr(OGONEK), y)]
        for rise in range(0, 60):
            rows = [(self.ink(ch, y + rise), a, b) for y, a, b in tip]
            low = max(ink[0][0] - a for ink, a, _ in rows)
            high = min(ink[-1][1] - b for ink, _, b in rows)
            if high - low >= 2:
                return (low + high) / 2, rise
        raise ValueError(f"{ch}: the ogonek's tip does not fit into the point")

    def drawn_ogonek(self, ch):
        """How far right of the mark's own outline the ogonek of a precomposed letter is drawn."""
        shifts = []
        for y in OGONEK_BAND:
            mark, letter = self.ink(chr(OGONEK), y), self.ink(ch, y)
            if len(mark) == len(letter) == 1:
                shifts.append((sum(letter[0]) - sum(mark[0])) / 2)
        shifts.sort()
        return shifts[len(shifts) // 2]


def accented(plain, cmap):
    """The precomposed letters in the font that are plain with accents above only."""
    found = []
    for cp in sorted(cmap):
        nfd = unicodedata.normalize("NFD", chr(cp))
        if len(nfd) > 1 and nfd[0] == plain and all(unicodedata.combining(c) == 230 for c in nfd[1:]):
            found.append(chr(cp))
    return found


def attached_places(font, ogonek_x):
    """
    ({letter: (x', rise) of its anchor}, x' offset from a stem's axis to the anchor).
    ogonek_x: x' of the ogonek's mark anchor.
    """
    end = sum(font.ink(chr(OGONEK), FOOT_Y)[0]) / 2          # the ogonek's upper end

    def anchor_of(ch):
        return font.drawn_ogonek(ch) + ogonek_x

    stem = anchor_of("į") - font.stem("i")
    bowl = anchor_of("ǫ") - sum(font.foot("o")) / 2
    left, right = font.foot("A")
    legs = {"Ą": (font.foot, (font.drawn_ogonek("Ą") + end - left) / (right - left))}
    left, right = font.base_line("E")
    legs["Ę"] = (font.base_line, (font.drawn_ogonek("Ę") + end - left) / (right - left))

    def place(plain, ch):
        if plain in STEM or plain in RIGHT_STEM:
            return font.stem(ch, right=plain in RIGHT_STEM) + stem
        if plain in ROUND:
            return sum(font.foot(ch)) / 2 + bowl
        if plain in FOOT:
            measure, part = legs[FOOT[plain]]
            left, right = measure(ch)
            return left + part * (right - left) - end + ogonek_x
        return font.stem(ch, right=True) - end + ogonek_x    # SPUR

    places = {}
    for plain in STEM + RIGHT_STEM + SPUR + ROUND + "".join(FOOT) + APEX:
        if ord(plain) not in font.cmap:
            continue
        for ch in [plain, *accented(plain, font.cmap)]:
            if plain == APEX:
                x, rise = font.tip_in_apex(ch)
                places[ch] = (x + ogonek_x, rise)
            else:
                places[ch] = (place(plain, SAME_AS.get(ch, ch)), 0)
    return places, stem


def cedilla_places(font, cedilla_x):
    """{letter: (x', rise)} of the cedilla anchors. cedilla_x: x' of the mark's anchor."""
    left, right = font.ink(chr(CEDILLA), -3)[0]                       # the cedilla's upper end
    end, half, places = (left + right) / 2, (right - left) / 2, {}
    top = max(y for _, y in font.points(chr(CEDILLA)))
    for plain in CEDILLA_FOOT + CEDILLA_MIDDLE:
        if ord(plain) not in font.cmap:
            continue
        for ch in [plain, *accented(plain, font.cmap)]:
            own = SAME_AS.get(ch, ch)
            if plain in CEDILLA_MIDDLE:
                x = font.middle_foot(own)
            elif plain in CEDILLA_WHOLE:
                x = sum(font.base_line(own)) / 2
            else:
                x = sum(font.ink(own, FOOT_Y)[0]) / 2
            bottom = next(y for y in range(-20, 60) if any(a < x + half and b > x - half for a, b in font.ink(own, y)))
            places[ch] = (x - end + cedilla_x, max(0, bottom + CEDILLA_OVERLAP - top))
    return places


def overlay_places(font):
    """{letter: (x', y)} of the overlay anchors."""
    places = {}
    for plain in OVERLAY_STEM + OVERLAY_BODY:
        if ord(plain) not in font.cmap:
            continue
        y = BAR_Y.get(plain, (font.capheight if plain.isupper() else font.xheight) / 2)
        for ch in [plain, *(accented(plain, font.cmap) if plain.islower() else [])]:
            if plain in COUNTER:
                places[ch] = font.counter(ch)
                continue
            places[ch] = (font.stem(ch) if plain in OVERLAY_STEM else font.body(ch), y)
    return places


def _set_mark(sub, glyph, cls, x, y):
    if glyph in sub.MarkCoverage.glyphs:
        rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(glyph)]
    else:
        rec = otTables.MarkRecord()
        sub.MarkCoverage.glyphs.append(glyph)
        sub.MarkArray.MarkRecord.append(rec)
        sub.MarkArray.MarkCount = len(sub.MarkArray.MarkRecord)
    rec.Class, rec.MarkAnchor = cls, otTables.Anchor()
    rec.MarkAnchor.Format, rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate = 1, round(x), round(y)
    return f"attached: mark {glyph} class {cls} ({round(x)}, {round(y)})"


def patch_attached(ttfont, font_key, lookup_index, touched=None):
    """Set the anchors of both classes, marks and bases. Returns a report."""
    font, lines = _Font(ttfont, font_key), []
    cmap, slope = font.cmap, font.slope
    subs = [s for s in find_mark_to_base_subtables(ttfont, lookup_index) if cmap[OGONEK] in s.MarkCoverage.glyphs]
    if len(subs) != 1:
        raise ValueError(f"{font_key}: U+0328 in {len(subs)} subtables")
    sub, attached, overlay = subs[0], ATTACHED_CLASS[font_key], OVERLAY_CLASS[font_key]
    cedilla = CEDILLA_CLASS[font_key]
    if font_key in NEW_CLASS:
        if sub.ClassCount != overlay:
            raise ValueError(f"{font_key}: the new class would be {sub.ClassCount}, OVERLAY_CLASS says {overlay}")
        sub.ClassCount += 1
        for rec in sub.BaseArray.BaseRecord:
            rec.BaseAnchor.append(None)

    classes = {g: r.Class for g, r in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord)}
    expected = {cmap[cp]: attached for cp in (OGONEK, PALATAL, RETROFLEX)}
    expected[cmap[CEDILLA]] = cedilla
    if font_key not in NEW_CLASS:
        expected.update({cmap[cp]: overlay for cp in OVERLAYS})
    for cls in (attached, cedilla, overlay):
        members = {g for g, c in classes.items() if c == cls}
        if members != {g for g, c in expected.items() if c == cls}:
            raise ValueError(f"{font_key}: class {cls} holds {sorted(members)}")

    # Marks. The ogonek and the cedilla keep the designer's anchor, on which the small capitals depend.
    ogonek = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(cmap[OGONEK])].MarkAnchor
    y = ogonek.YCoordinate
    places, stem = attached_places(font, ogonek.XCoordinate - y * slope)
    for cp in (PALATAL, RETROFLEX):
        axis = sum(font.ink(chr(cp), -FOOT_Y)[-1 if cp == PALATAL else 0]) / 2
        lines.append(_set_mark(sub, cmap[cp], attached, axis + stem + y * slope, y))
    for cp in OVERLAYS:
        points = glyph_points(font.glyphs, cmap[cp])
        xs, ys = [x for x, _ in points], [v for _, v in points]
        lines.append(_set_mark(sub, cmap[cp], overlay, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))

    # Bases: the designer's anchors go, except the ogonek and cedilla anchors of the small capitals.
    deleted = {attached: 0, cedilla: 0, overlay: 0}
    for glyph, rec in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
        for cls in deleted:
            if rec.BaseAnchor[cls] is not None and not (cls != overlay and glyph.endswith(".sc")):
                rec.BaseAnchor[cls] = None
                deleted[cls] += 1
    lines.append(f"attached: designer anchors deleted: ogonek and hooks {deleted[attached]}, cedilla {deleted[cedilla]}, overlays {deleted[overlay]}")

    def put(ch, cls, x, y):
        glyph = cmap[ord(ch)]
        rec, _ = ensure_base_record_for_glyph(sub, glyph)
        set_anchor_in_baserec(rec, cls, round(x + y * slope), round(y))
        if touched is not None:
            touched.add((glyph, cls))
        return f"{ch} ({round(x + y * slope)}, {round(y)})"

    lines.append("attached: ogonek and hooks: " + ", ".join(put(ch, attached, x, y + rise) for ch, (x, rise) in places.items()))
    mark = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(cmap[CEDILLA])].MarkAnchor
    places = cedilla_places(font, mark.XCoordinate - mark.YCoordinate * slope)
    lines.append("attached: cedilla: " + ", ".join(put(ch, cedilla, x, mark.YCoordinate + rise) for ch, (x, rise) in places.items()))
    lines.append("attached: overlays: " + ", ".join(put(ch, overlay, *xy) for ch, xy in overlay_places(font).items()))
    return lines
