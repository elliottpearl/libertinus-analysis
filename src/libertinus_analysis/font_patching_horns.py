"""
The apostrophe carons ď ľ ť and the accents of the horned letters (2026-12-30, tex/horn_caron_test_sheet.pdf).

Stage 9-, after FOOT: horned_accents. The accent of a horned letter goes where the plain letter has it (ớ as ó), as in
    the comparison fonts, plus what the letter's own drawing is shifted by (the italic horned letters are wider than the
    plain ones). It stops at MIN_GAP from the horn and the letter; one that is already nearer is not moved towards the
    horn, and moves under MIN_MOVE are left out. Before that, the letters of HORNED_DRAWING (data/precomposed_redraw.py) get
    the plain letter's drawing of the accent, at its height.
Stage 9e, after the kerning: caron_kerning. Kerns of ď ľ ť before b h k l and closing punctuation, to MIN_GAP.

Their widths are in stage 2b (font_patching_widths.py, CARONS_AND_HORNS).
"""

import io
import math
import unicodedata
from bisect import bisect_left

import uharfbuzz as hb
from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

from .font_patching_kerning import MIN_GAP, latin_lookup
from .font_patching_redraw import _recording, _replace_outline, _split_contours

ACCENTED = "ỚỜỞỠỨỪỬỮớờởỡứừửữ"
CARONS = "ďľť"
SECONDS = "abcdefghijklmnopqrstuvwxyzáäčéíĺľňóôŕšťúýž?!)]}”“’»"
MIN_MOVE = 4


# ------------------------------------------------------------
# Measuring
# ------------------------------------------------------------
class _Points(BasePen):
    """Points on the outline, at most about 6 units apart, a list per contour."""

    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.contours = []

    def _moveTo(self, p):
        self.contours.append([p])

    def _lineTo(self, p):
        a = self.contours[-1][-1]
        n = max(1, int(math.dist(a, p) / 6))
        self.contours[-1] += [(a[0] + (p[0] - a[0]) * i / n, a[1] + (p[1] - a[1]) * i / n) for i in range(1, n + 1)]

    def _curveToOne(self, b, c, d):
        a = self.contours[-1][-1]
        for i in range(1, 17):
            t = i / 16
            u = 1 - t
            self.contours[-1].append(tuple(u**3 * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t**3 * d[k] for k in (0, 1)))

    def _closePath(self):
        if self.contours[-1][-1] != self.contours[-1][0]:
            self._lineTo(self.contours[-1][0])


def _distance(a, b, dx=0, limit=300):
    """Nearest distance of two point sets, b moved dx; at most limit."""
    b = sorted((y, x + dx) for x, y in b)
    ys = [y for y, _ in b]
    for x, y in a:
        for by, bx in b[bisect_left(ys, y - limit):]:
            if by > y + limit:
                break
            if abs(bx - x) < limit:
                limit = min(limit, math.hypot(bx - x, by - y))
    return limit


def _middle(points):
    return (min(x for x, _ in points) + max(x for x, _ in points)) / 2


def _foot(points):
    return min(y for _, y in points)


def _top(points):
    return max(y for _, y in points)


def _plain(char):
    """ớ -> (ó, o, ơ)"""
    letter, horn, accent = unicodedata.normalize("NFD", char)
    return unicodedata.normalize("NFC", letter + accent), letter, unicodedata.normalize("NFC", letter + horn)


class Shapes:
    def __init__(self, font):
        if isinstance(font, TTFont):
            stream = io.BytesIO()
            font.save(stream)
            data = stream.getvalue()
        else:
            with open(font, "rb") as file:
                data = file.read()
        self.tt = TTFont(io.BytesIO(data))
        self.cmap, self.glyphs = self.tt.getBestCmap(), self.tt.getGlyphSet()
        self.scale = 1000 / self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob(data)))
        self.cache = {}

    def contours(self, char):
        if char not in self.cache:
            pen = _Points(self.glyphs)
            self.glyphs[self.cmap[ord(char)]].draw(pen)
            self.cache[char] = [[(x * self.scale, y * self.scale) for x, y in c] for c in pen.contours]
        return self.cache[char]

    def points(self, char):
        return [p for c in self.contours(char) for p in c]

    def width(self, char):
        return self.tt["hmtx"][self.cmap[ord(char)]][0] * self.scale

    def advance(self, text):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(self.hb, b, {"liga": False})
        return b.glyph_positions[0].x_advance * self.scale

    def gap(self, pair, limit=300):
        return _distance(self.points(pair[0]), self.points(pair[1]), self.advance(pair), limit)

    def accent(self, char):
        """(points of the accent, points of the rest): the accent is the contour with the highest top that does not reach into
        the letter. An accent of several contours is not needed here."""
        letter = _top(self.points(unicodedata.normalize("NFD", char)[0]))
        found = max((c for c in self.contours(char) if _foot(c) > .8 * letter), key=_top, default=None)
        if found is None:
            raise ValueError(f"{char}: the accent is joined to the letter")
        return found, [p for c in self.contours(char) if c is not found for p in c]

    def body_shift(self, char, slope):
        """How far the letter of ớ is drawn from o: the middle of its ink, at three heights below the horn."""
        _, letter, horned = _plain(char)
        moves = []
        for y in (290.5, 310.5, 330.5):
            ends = []
            for c in (letter, horned):
                xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for k in self.contours(c) for a, b in zip(k, k[1:]) if (a[1] - y) * (b[1] - y) < 0]
                ends.append((min(xs) + max(xs)) / 2)
            moves.append(ends[1] - ends[0])
        return sorted(moves)[1]

    def lean(self, char, slope):
        """How far the accent is right of its place on the plain letter, across the slant, the letter's own shift taken off."""
        ours, plain = self.accent(char)[0], self.accent(_plain(char)[0])[0]
        return _middle(ours) - _middle(plain) - (_foot(ours) - _foot(plain)) * slope - self.body_shift(char, slope)

    def clearance(self, char):
        return _distance(*self.accent(char))


# ------------------------------------------------------------
# Accents
# ------------------------------------------------------------
def _move_accent(font, char, dx, dy=0):
    """Move the highest contour."""
    name = font.getBestCmap()[ord(char)]
    contours = _split_contours(_recording(font.getGlyphSet(), name))
    ys = [[y for _, points in c for _, y in points] for c in contours]
    k = max(range(len(contours)), key=lambda i: max(ys[i]))
    contours[k] = [(op, tuple((x + dx, y + dy) for x, y in points)) for op, points in contours[k]]
    _replace_outline(font, name, [s for c in contours for s in c], font["hmtx"][name][0])


def _step(m, char, slope):
    """The move that brings the accent to its place on the plain letter, no nearer than MIN_GAP to the horn."""
    accent, rest = m.accent(char)
    move = -round(m.lean(char, slope))
    if move > 0 and _distance(accent, rest) < MIN_GAP:
        return 0   # already nearer; do not add to it
    while move and _distance([(x + move, y) for x, y in accent], rest) < min(MIN_GAP, _distance(accent, rest)):
        move -= 1 if move > 0 else -1
    return move if abs(move) >= MIN_MOVE else 0


def _draw_as_plain(font, m, char, plain, slope):
    """The accent of the plain letter, where it stands there, shifted as the letter's own drawing is."""
    cmap = font.getBestCmap()

    def split(c):
        contours = _split_contours(_recording(font.getGlyphSet(), cmap[ord(c)]))
        k = max(range(len(contours)), key=lambda i: max(y for _, points in contours[i] for _, y in points))
        return contours[:k] + contours[k + 1:], contours[k]
    letter, shift, name = split(char)[0], round(m.body_shift(char, slope)), cmap[ord(char)]
    accent = [(op, tuple((x + shift, y) for x, y in points)) for op, points in split(plain)[1]]
    _replace_outline(font, name, [s for c in [*letter, accent] for s in c], font["hmtx"][name][0])
    return f"accent of a horned letter: {char} {name}, the drawing of {plain}'s"


def horned_accents(ttfont, slope, drawings):
    """drawings: the style's part of HORNED_DRAWING. Returns report lines."""
    lines = [_draw_as_plain(ttfont, Shapes(ttfont), char, plain, slope) for char, plain in drawings.items()]
    m = Shapes(ttfont)
    for char in ACCENTED:
        if dx := _step(m, char, slope):
            _move_accent(ttfont, char, dx)
            lines.append(f"accent of a horned letter: {char} {m.cmap[ord(char)]} {dx:+d}, as on {_plain(char)[0]}")
    for char in drawings:     # the plain letter's place can be nearer to the horn than MIN_GAP: then left until it is not
        accent, rest = Shapes(ttfont).accent(char)
        left = next((dx for dx in range(0, 21) if _distance([(x - dx, y) for x, y in accent], rest) >= MIN_GAP - 0.5), None)
        if left is None:
            raise ValueError(f"{char}: the accent is {_distance(accent, rest):.0f} from the horn or the letter")
        if left:
            _move_accent(ttfont, char, -left)
            lines.append(f"accent of a horned letter: {char} {-left:+d}, {MIN_GAP} from the horn")
    return lines


# ------------------------------------------------------------
# Kerning
# ------------------------------------------------------------
def caron_kerning(font):
    """Kern ď ľ ť from what follows, to MIN_GAP; {pair: kern}."""
    m = Shapes(font)
    kerns = {}
    for a in CARONS:
        for b in SECONDS:
            if m.gap(a + b, 40) < MIN_GAP:
                old, kern = m.advance(a + b) - m.width(a), 0
                while _distance(m.points(a), m.points(b), m.width(a) + old + kern, 40) < MIN_GAP:
                    kern += 5
                kerns[a + b] = round(old + kern)
    gpos, cmap = font["GPOS"].table, font.getBestCmap()
    lookup = gpos.LookupList.Lookup[latin_lookup(gpos)]
    pairs = {(cmap[ord(a)], cmap[ord(b)]): (buildValue({"XAdvance": v}), None) for (a, b), v in kerns.items()}
    lookup.SubTable[:0] = buildPairPosGlyphs(pairs, font.getReverseGlyphMap())
    lookup.SubTableCount = len(lookup.SubTable)
    return kerns
