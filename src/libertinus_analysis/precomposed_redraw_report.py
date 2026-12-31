# precomposed_redraw_report.py
"""
Precomposed letters whose accents sit away from where the patched anchors put
the same accent on the same letter: candidates for redrawing the precomposed
glyph to the patch's anchors. Letters with such an open difference are shown beside
the composed form; the others, designer -> patch, with how far each accent moved
(precomposed_before_after.py).

Each precomposed Latin letter is decomposed canonically, one level at a time,
but an attached accent (horn, cedilla, ogonek) is never split off: Ữ is Ư +
tilde, Ḉ is Ç + acute, as HarfBuzz composes them. Letters whose only accents
are attached (Ç ş ơ) are not compared. The cedilla of Ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ is
drawn as a separate comma and is read as U+0326 (COMMA_BELOW). The decomposition is shaped with
HarfBuzz, a CGJ after the letter so that it is not recomposed: ccmp still gives
the dotless i/j and the .cap accents, and both mark lookups (the main one and
the dot lookup) apply. Each shaped glyph's outline is then found inside the
precomposed glyph (contours matched by translation, as stage 4 does; the other
form of an accent, .cap or not, where the precomposed glyph uses it). Where the
letter is not an exact copy it is located by stage 9's ink fit (fit_base), and
where the accent is not, it is taken as the contours wholly beyond the letter
on its side (both flagged as approximate).

The accent's offset from its letter, in the precomposed glyph and in the shaped
string, is compared by its outline box: X at the box's middle (across the slant
in italic), Y at its inner edge (bottom for an accent above, top for one
below), so dy is the change in the gap. delta = composed - precomposed: how far
the precomposed accent would move to match the patch.

Only the first accent above and the first below are compared. A letter with a second accent
above (a stack) is listed apart from the ranking: the second accent
is placed on the first by stage 9d's mark-to-mark. For each
stack the precomposed glyph's gap between the two accents and the second
accent's horizontal offset are given. Letters with the second accent beside the
first on purpose (data/precomposed_beside.py) are a group of their own, with the nearest
distance between the two accents, and whether that was checked by eye
(beside_checks.py).

Letters that are fine as drawn (data/precomposed_fine.py: the apostrophe carons, the
ring of Å, the Vietnamese horn letters) are neither compared nor ranked, only shown. The sheet ends
with the redrawing strategies that the other sections do not explain, in brief (the accents above h and k,
then STRATEGIES), released against patched. The letters whose accent the patch moves
in another way (SHIFT, LEVEL, FOOT, TOP, NESTED_DOT, or split by ccmp) are marked in the tables.

Written to tex/precomposed_redraw_sheet.tex, with the method and every list. Read
from the patched fonts: run run_patch_font.py first.
"""

import math
import unicodedata
from io import BytesIO

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from data.precomposed_fine import CARON, FINE, HORN, RING
from data.precomposed_redraw import ALL, COMMA_BELOW, FOOT, ITALICS, LEFT, LEVEL, NESTED_ACUTE, NESTED_DOT, PLACE, ROMANS, SHIFT, SHIFT_AS, TOP
from data.precomposed_beside import BESIDE, NESTED, UNSTACKED
from . import beside_checks
from .beside_checks import CHANGED, CHECKED, LETTERS as BESIDE_LETTERS, SET, TO_CHECK
from .config import ROOT, TEX_DIR
from .font_context import FONTS, extract_mark_attachment_data
from .font_patching_capmarks import _contours
from .font_patching_inherit import fit_base

STYLES = ("regular", "italic", "semibold", "semibold_italic")
STYLE_LABEL = {"regular": "Regular", "italic": "Italic",
               "semibold": "Semibold", "semibold_italic": "Semibold italic"}
STYLE_TEX = {"regular": "", "italic": r"\itshape", "semibold": r"\bfseries",
             "semibold_italic": r"\bfseries\itshape"}
SLOPE = {"regular": 0.0, "italic": math.tan(math.radians(12)),
         "semibold": 0.0, "semibold_italic": math.tan(math.radians(11.5))}

# Latin blocks with precomposed letters.
RANGES = ((0x00C0, 0x024F), (0x1E00, 0x1EFF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF))

CGJ = 0x034F

# Canonical combining classes of attached accents (horn 216, cedilla and ogonek
# 202), which are drawn as part of the letter.
ATTACHED = (202, 216)
CEDILLA, COMMA = "\u0327", "\u0326"
BELOW = 220

# A letter is a redraw candidate from this delta (units, the larger of |dx|, |dy|).
THRESHOLD = 20
OPEN_REACH = 10   # an undecided difference this large is listed first, in red
SNAP_RESIDUE = 3   # where the place sideways is decided, a height this near the anchor's is settled
ORDER = ("Every letter with at most one accent above and one below, ordered by its largest \\textbf{open} difference: one that the patch has not set and that is not left on purpose. "
         f"Where the place sideways is decided, as on a snapped accent, a height within {SNAP_RESIDUE} of the anchor's is settled too. "
         f"A number in \\textcolor{{big}}{{red}} is open and {OPEN_REACH} or more; in black, open and smaller; in \\textcolor{{dim}}{{gray}}, decided: set by the patch or left as it is on purpose (\\texttt{{LEFT}} in \\texttt{{data/precomposed\\_redraw.py}}).\n")


TEX_PATH = TEX_DIR / "precomposed_redraw_sheet.tex"


# ------------------------------------------------------------
# Decomposition
# ------------------------------------------------------------

def _canonical(char):
    """(base, [marks]) of the character's one-level canonical decomposition, or None."""
    d = unicodedata.decomposition(char)
    if not d or d.startswith("<"):
        return None
    parts = [chr(int(h, 16)) for h in d.split()]
    if char in COMMA_BELOW:   # Unicode's cedilla, drawn as a separate comma
        parts = [COMMA if c == CEDILLA else c for c in parts]
    return parts[0], parts[1:]


def decompose(cp):
    """
    The letter and its accents, as a string: the canonical decomposition, the
    base expanded again while that splits off no attached accent. None if the
    character has no canonical decomposition.
    """
    top = _canonical(chr(cp))
    if top is None:
        return None
    base, marks = top
    while True:
        inner = _canonical(base)
        if inner is None or any(unicodedata.combining(m) in ATTACHED for m in inner[1]):
            break
        base, marks = inner[0], inner[1] + marks
    return base + "".join(marks)


def _side(char):
    return "below" if unicodedata.combining(char) == BELOW else "above"


def _letters():
    """{codepoint: decomposition} for precomposed Latin letters: a letter plus combining marks."""
    letters = {}
    for low, high in RANGES:
        for cp in range(low, high + 1):
            text = decompose(cp)
            if text is None or not all(unicodedata.combining(c) for c in text[1:]):
                continue
            if any(unicodedata.combining(c) in ATTACHED for c in text[1:]):
                continue   # an attached accent split off: the letter itself (Ç ş ą)
            letters[cp] = text
    return letters


# ------------------------------------------------------------
# Outlines
# ------------------------------------------------------------

def _ink_bounds(glyphset, name):
    pen = BoundsPen(glyphset)
    glyphset[name].draw(pen)
    return pen.bounds


def _find_all(mark, whole):
    """Every translation (tx, ty) that puts each contour of `mark` on one of `whole`."""
    found = []
    if not mark:
        return found
    first = mark[0]
    for candidate in whole:
        if len(candidate) != len(first):
            continue
        tx, ty = candidate[0][0] - first[0][0], candidate[0][1] - first[0][1]
        used = set()
        for points in mark:
            for index, other in enumerate(whole):
                if index in used or len(other) != len(points):
                    continue
                if all(abs(b[0] - a[0] - tx) <= 1.01 and abs(b[1] - a[1] - ty) <= 1.01
                       for a, b in zip(points, other)):
                    used.add(index)
                    break
            else:
                break
        else:
            if (tx, ty) not in found:
                found.append((tx, ty))
    return found


# Ordinary accent -> capital form, where the names differ by more than ".cap"
# (lookup ccmp_cap_accents in data/fea/{style}/ccmp.fea).
CAP_FORM = {"acutecomb": "acute.cap", "gravecomb": "grave.cap", "uni0302": "circumflex.cap",
            "uni0306": "breve.cap", "uni0307": "dotaccent.cap", "uni0308": "dieresis.cap",
            "uni030B": "hungarumlaut.cap", "uni030C": "caron.cap"}
ORDINARY_FORM = {cap: name for name, cap in CAP_FORM.items()}


def _other_form(name):
    if name.endswith(".cap"):
        return ORDINARY_FORM.get(name, name[:-4])
    return CAP_FORM.get(name, name + ".cap")


# ------------------------------------------------------------
# Comparison
# ------------------------------------------------------------

class Result:
    """One letter in one style."""

    def __init__(self):
        self.rows = []        # (mark codepoint, side, dx, dy, approx): first accent per side
        self.stacks = []      # (side, gap, sdx): second accent in the precomposed glyph
        self.beside = None    # (clearance, offset, overlap) of a second accent beside the first
        self.problem = None   # what could not be matched
        self.attached = False
        self.split = False    # ccmp splits the precomposed letter, so that the font stacks its accents
        self.no_anchor = []   # (side, letter glyph) where the letter has no anchor

    @property
    def stacked(self):
        return bool(self.stacks)


class Style:
    def __init__(self, style_key, ttfont=None, released=False):
        """The style's patched font, `ttfont` (a patched font in memory), or the released OTF."""
        self.key = style_key
        entry = FONTS[style_key if released else f"{style_key}_patch"]
        path = entry["path"]
        if ttfont is None:
            self.ttfont, blob = TTFont(path), hb.Blob.from_file_path(str(path))
        else:
            data = BytesIO()
            ttfont.save(data)   # in memory, for HarfBuzz only
            self.ttfont, blob = ttfont, hb.Blob(data.getvalue())
        self.glyphset = self.ttfont.getGlyphSet()
        self.cmap = self.ttfont.getBestCmap()
        self.order = self.ttfont.getGlyphOrder()
        self.font = hb.Font(hb.Face(blob))
        self.slope = SLOPE[style_key]
        self.anchors, _ = extract_mark_attachment_data(
            self.ttfont, entry["lookup_index"])

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {})
        out, pen_x = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((self.order[info.codepoint], pen_x + pos.x_offset, pos.y_offset))
            pen_x += pos.x_advance
        return out

    def _box(self, points, dx, dy):
        """Middle X across the slant, bottom, top, and left and right across the slant, of points moved by (dx, dy)."""
        xs = [p[0] + dx - self.slope * (p[1] + dy) for c in points for p in c]
        ys = [p[1] + dy for c in points for p in c]
        return (min(xs) + max(xs)) / 2, min(ys), max(ys), min(xs), max(xs)

    def _inside(self, contour, box, tbx, tby):
        """Whether the contour lies within the accent's box (x across the slant), with 2 units to spare."""
        xs = [p[0] - tbx - self.slope * (p[1] - tby) for p in contour]
        ys = [p[1] - tby for p in contour]
        return box[1] - 2 <= min(ys) and max(ys) <= box[2] + 2 and box[3] - 2 <= min(xs) and max(xs) <= box[4] + 2

    def _occurrences(self, mark_name, whole):
        """(glyph name, translation) of every exact copy of the accent, either form."""
        out = []
        for name in (mark_name, _other_form(mark_name)):
            if name in self.glyphset:
                out += [(name, t) for t in _find_all(_contours(self.glyphset, name), whole)]
        return out

    def _locate_letter(self, name, base_name, text, whole):
        """The letter's translation in the precomposed glyph, and whether it is approximate."""
        base = _contours(self.glyphset, base_name)
        exact = _find_all(base, whole)
        if exact:
            return exact[0], False
        # Not an exact copy: stage 9's ink fit, on the side of the first accent,
        # at that anchor's axis.
        cls = 2 if _side(text[1]) == "below" else 0
        anchor = self.anchors.get(base_name, {}).get(cls)
        if anchor is None:
            return None, True
        dx, match, _ = fit_base(self.ttfont, self.key, name, base_name, cls,
                                (anchor.XCoordinate, anchor.YCoordinate))
        if match < 0.8:
            return None, True
        return (dx, 0), True

    def compare(self, cp, text):
        """A Result, or None if the font lacks the letter or one of its parts."""
        name = self.cmap.get(cp)
        if name is None or any(ord(c) not in self.cmap for c in text):
            return None
        result = Result()
        result.split = len(self.shape(chr(cp))) > 1
        whole = _contours(self.glyphset, name)
        shaped = [g for g in self.shape(text[0] + chr(CGJ) + text[1:])
                  if g[0] in self.glyphset and _contours(self.glyphset, g[0])]
        if len(shaped) != len(text):
            result.problem = f"shaped into {len(shaped)} glyphs"
            return result
        base_name, bx, by = shaped[0]
        found, letter_approx = self._locate_letter(name, base_name, text, whole)
        if found is None:
            result.problem = f"letter {base_name} not found"
            return result
        tbx, tby = found
        _, lb0, _, lb1 = _ink_bounds(self.glyphset, base_name)
        per_side = {}
        for char in text[1:]:
            per_side.setdefault(_side(char), []).append(char)

        first_box = {}   # side -> (centre x, bottom, top) of the first accent, precomposed
        for char, (mark_name, mx, my) in zip(text[1:], shaped[1:]):
            side = _side(char)
            pts_comp = _contours(self.glyphset, mark_name)
            if side in first_box:
                # A second accent on the same side: its place in the precomposed stack.
                if first_box[side] is None:
                    result.stacks.append((side, None, None))
                else:
                    self._stack(result, side, mark_name, whole, tbx, tby, first_box[side],
                                (lb0, lb1))
                continue
            if (0 if side == "above" else 2) not in self.anchors.get(base_name, {}):
                # The letter has no anchor for this side: the composed accent is
                # not placed at all. Not a redraw question.
                result.no_anchor.append((side, base_name))
                first_box[side] = None
                continue
            # Where the shaped accent would be, in the precomposed glyph's coordinates.
            want = (mx - bx + tbx, my - by + tby)
            best = None
            for match_name, t in self._occurrences(mark_name, whole):
                pts = _contours(self.glyphset, match_name)
                _, b0, b1, *_ = self._box(pts, t[0] - tbx, t[1] - tby)
                # The occurrence on the accent's side of the letter, nearest the composed one.
                if (side == "above") != (b0 + b1 > lb0 + lb1):
                    continue
                d = math.hypot(t[0] - want[0], t[1] - want[1]) + (match_name != mark_name) * 0.5
                if best is None or d < best[0]:
                    best = (d, match_name, t)
            if best is not None:
                _, match_name, t = best
                pre = self._box(_contours(self.glyphset, match_name), t[0] - tbx, t[1] - tby)
                approx = letter_approx
            elif len(per_side[side]) == 1:
                # Not an exact copy (redrawn or merged): the contours wholly
                # beyond the letter on the accent's side.
                beyond = [c for c in whole
                          if (side == "above" and min(p[1] for p in c) - tby >= lb1 - 5)
                          or (side == "below" and max(p[1] for p in c) - tby <= lb0 + 5)]
                if not beyond:
                    result.problem = f"accent {mark_name} not found"
                    first_box[side] = None
                    continue
                pre = self._box(beyond, -tbx, -tby)
                approx = True
            else:
                result.problem = f"accent {mark_name} not found"
                first_box[side] = None
                continue
            first_box[side] = pre
            cx, cy0, cy1, *_ = self._box(pts_comp, mx - bx, my - by)
            px, py0, py1, *_ = pre
            dy = (cy0 - py0) if side == "above" else (cy1 - py1)
            result.rows.append((ord(char), side, round(cx - px), round(dy), approx))
        for side, gap, offset in result.stacks:
            if gap is not None and gap < 0 and not result.split:
                clearance = self._clearance(name, first_box[side], tbx, tby, side, (lb0, lb1))
                result.beside = None if clearance is None else (clearance, offset, -gap)
        return result

    def _clearance(self, name, first, tbx, tby, side, letter_y):
        """The nearest distance between the outlines of the first accent (its box: first) and the second, or None."""
        from .font_patching_accents import _outline_points   # it imports this module
        from .font_patching_dotoutlines import _contours as recorded
        one, two = [], []
        for contour in recorded(self.glyphset, name):
            points = _outline_points(contour)
            _, c0, c1, *_ = self._box([points], -tbx, -tby)
            if (side == "above" and c0 < letter_y[1] - 12) or (side == "below" and c1 > letter_y[0] + 12):
                continue
            (one if self._inside(points, first, tbx, tby) else two).extend(points)
        return round(min(math.dist(a, b) for a in one for b in two)) if one and two else None

    def _stack(self, result, side, mark_name, whole, tbx, tby, first, letter_y):
        """The second accent's gap to the first and its horizontal offset, in the precomposed glyph."""
        fx, f0, f1, *_ = first
        options = []
        for match_name, t in self._occurrences(mark_name, whole):
            box = self._box(_contours(self.glyphset, match_name), t[0] - tbx, t[1] - tby)
            x, b0, b1, *_ = box
            if box == first:
                continue
            # The occurrence beyond the first accent's middle, outward.
            outward = (b0 + b1) / 2 - (f0 + f1) / 2
            if side == "below":
                outward = -outward
            if outward > 0:
                options.append((outward, x, b0, b1))
        if options:
            _, x, b0, b1 = min(options)
        else:
            # Not an exact copy: the contours wholly beyond the letter on this
            # side that are not inside the first accent's box.
            lb0, lb1 = letter_y
            rest = []
            for c in whole:
                cx, c0, c1, *_ = self._box([c], -tbx, -tby)
                if (side == "above" and c0 < lb1 - 5) or (side == "below" and c1 > lb0 + 5):
                    continue
                if self._inside(c, first, tbx, tby):
                    continue
                rest.append(c)
            if not rest:
                result.stacks.append((side, None, None))
                return
            x, b0, b1, *_ = self._box(rest, -tbx, -tby)
        gap = (b0 - f1) if side == "above" else (f0 - b1)
        result.stacks.append((side, round(gap), round(x - fx)))


def collect():
    """{codepoint: {style: Result}} for every precomposed Latin letter, and the attached-only ones."""
    letters = _letters()
    attached = []
    for low, high in RANGES:
        for cp in range(low, high + 1):
            text = decompose(cp)
            if text is not None and cp not in letters and any(
                    unicodedata.combining(c) in ATTACHED for c in text[1:]):
                attached.append(cp)
    styles = [Style(k) for k in STYLES]
    results = {}
    for cp, text in letters.items():
        per_style = {s.key: r for s in styles if (r := s.compare(cp, text)) is not None}
        if per_style:
            results[cp] = per_style
    return results, attached


# ------------------------------------------------------------
# Output
# ------------------------------------------------------------

def _size(per_style):
    return max((max(abs(dx), abs(dy)) for r in per_style.values()
                for *_, dx, dy, _ in r.rows), default=0)


def _is_stacked(per_style):
    return any(r.stacked for r in per_style.values())


def _beside(per_style):
    """Whether the precomposed glyph puts a second accent beside the first in some style."""
    return any(gap is not None and gap < 0 for r in per_style.values() for _, gap, _ in r.stacks)


def _ranked(results):
    flat = sorted(((cp, r) for cp, r in results.items() if cp not in FINE and not _is_stacked(r)),
                  key=lambda i: (-_size(i[1]), i[0]))
    stacked = sorted(((cp, r) for cp, r in results.items() if _is_stacked(r)),
                     key=lambda i: (chr(i[0]) not in BESIDE_LETTERS, -_size(i[1]), i[0]))
    return flat, stacked


def _decided(cp, side, style, dy):
    """(x, y): whether the place of the accent on that side is decided, sideways and in height: set by the patch
    (data/precomposed_redraw.py), or left on purpose (LEFT; the height of an accent with another beside it, BESIDE), or, in height, within SNAP_RESIDUE where the place sideways is decided."""
    char = chr(cp)
    placed = (cp in PLACE and style in PLACE[cp][0]) or (side == "above" and char in NESTED_ACUTE)
    x = placed or any(char in chars and style in where and which == side for chars, where, which, _ in SHIFT)
    y = placed or any(char in chars and style in where for chars, where, *_ in (FOOT if side == "above" else TOP))
    y = y or (side == "above" and char in LEVEL)
    y = y or (side == "above" and char in BESIDE_LETTERS)
    left = {axis for chars, which, axis, _ in LEFT if char in chars and which == side}
    x = x or "x" in left
    return x, y or "y" in left or (x and abs(dy) <= SNAP_RESIDUE)


def _is_split(per_style):
    return all(r.split for r in per_style.values())


def _open(cp, per_style):
    """The largest difference from the anchors, sideways or in height, that is not decided."""
    return max((abs(value) for style, r in per_style.items() for _, side, dx, dy, _ in r.rows
                for value, decided in zip((dx, dy), _decided(cp, side, style, dy)) if not decided), default=0)


DONE = "Nothing open"   # the group that is shown designer -> patch


def _groups(entries):
    """[(title, text, entries)]: by the largest open difference."""
    ranked = sorted(((_open(cp, r), cp, r) for cp, r in entries), key=lambda e: (-e[0], -_size(e[2]), e[1]))
    return [
        (f"Open: {OPEN_REACH} or more", "Neither set by the patch nor left on purpose, in the direction in red.",
         [(cp, r) for n, cp, r in ranked if n >= OPEN_REACH]),
        (f"Open, but under {OPEN_REACH}", "", [(cp, r) for n, cp, r in ranked if 0 < n < OPEN_REACH]),
        (DONE, "Each accent is at the anchor, or its place is decided. The designer's glyph, then the patch, with how far the accent moved (dx, dy).", [(cp, r) for n, cp, r in ranked if n == 0]),
    ]


def _short_mark(char):
    name = unicodedata.name(char).lower().replace("combining ", "").replace(" accent", "")
    return name


def _letter_label(cp, text):
    """U+XXXX and, small below it, the letter and its accents."""
    parts = [text[0]] + [_short_mark(c) for c in text[1:]]
    return (f"U+{cp:04X}" + r"\\[-1pt]{\scriptsize\color{dim}" + _tex_escape(" + ".join(parts)) + "}")


def _in_styles(styles):
    """" in italic", " in the italics", " except in regular", or "" for all four."""
    styles = [s for s in STYLES if s in styles]
    if len(styles) == len(STYLES):
        return ""
    if styles == list(ROMANS):
        return " in the romans"
    if styles == list(ITALICS):
        return " in the italics"
    if len(styles) == 3:
        return " except in " + next(STYLE_LABEL[s].lower() for s in STYLES if s not in styles)
    return " in " + ", ".join(STYLE_LABEL[s].lower() for s in styles)


def _moves(char, side):
    """(snapped, sideways, height): the styles in which the accent on that side is snapped to the anchors (SHIFT, with
    FOOT or TOP where its height was off), only moved sideways or by another letter (SHIFT_AS, LEVEL, LEFT), only set in height."""
    shifted = {s for chars, where, which, _ in SHIFT if char in chars and which == side for s in where}
    height = {s for chars, where, *_ in (FOOT if side == "above" else TOP) if char in chars for s in where}
    if (side == "above" and char in LEVEL) or any(char in chars and which == side for chars, which, *_ in LEFT):
        snapped = set()
    elif side == "above" and char in SHIFT_AS:
        snapped = shifted - set(ROMANS)
    else:
        snapped = shifted
    return snapped, shifted - snapped, height - snapped


MEASURED = 1   # an accent this near the anchor in every style is snapped, whichever list put it there
NARROW = "ĩīĭȋ"   # the designer's accents on i, in every style about 10% narrower than the combining ones


def _at_anchor(per_style, side):
    """Whether the letter's one accent on that side is measured at the anchor in every style."""
    if not per_style or any(r.split or any(s == side for s, *_ in r.stacks) for r in per_style.values()):
        return False
    rows = [[row for row in r.rows if row[1] == side] for r in per_style.values()]
    return all(rows) and all(max(abs(dx), abs(dy)) <= MEASURED for found in rows for _, _, dx, dy, _ in found)


def _changes(cp, per_style=None):
    """What the patch does to the letter's accents, as [(rule, text)], from the lists in data/precomposed_redraw.py."""
    char, out = chr(cp), []
    if cp in PLACE:
        out.append(("PLACE", "redrawn" + _in_styles(PLACE[cp][0])))
    for side in ("above", "below"):
        snapped, sideways, height = _moves(char, side)
        if (sideways or height or (side == "above" and char in LEVEL)) and _at_anchor(per_style, side):
            snapped, sideways, height = set(STYLES), set(), set()   # ḃ ḋ ḣ ỵ Ÿ Ẅ
        if snapped:
            out.append(("SNAP", f"snapped {side}" + _in_styles(snapped)))
        if sideways:
            how = f"moved sideways as {SHIFT_AS[char]}" if side == "above" and char in SHIFT_AS else f"moved sideways {side}"
            out.append(("SIDEWAYS", how + _in_styles(sideways)))
        if height:
            out.append(("HEIGHT", f"height set {side}" + _in_styles(height)))
    if char in LEVEL and not _at_anchor(per_style, "above"):
        glyph, other, _ = LEVEL[char]
        out.append(("LEVEL", ("capital form, " if glyph else "") + f"level with {other}"))
    if char in NESTED_ACUTE:
        out.append(("NESTED_ACUTE", f"ring as on {NESTED_ACUTE[char][0]}, acute over it"))
    for chars, where, size, on_axis, _ in NESTED_DOT:
        if char in chars:
            what = " and ".join(["resized"] * (size is not None) + ["centred"] * on_axis)
            out.append(("NESTED_DOT", f"dot {what}" + _in_styles(where)))
    split = {s for s, r in (per_style or {}).items() if r.split}
    if split:
        out.append(("split", "split, stacked by the font" + _in_styles(split)))
    return out


def _tex_escape(text):
    return text.replace("_", r"\_").replace("&", r"\&").replace("#", r"\#")


def _tex_number(value):
    text = f"{value:+d}".replace("-", "$-$")
    return f"\\textcolor{{big}}{{{text}}}" if abs(value) >= THRESHOLD else text


def _tex_delta(value, decided):
    text = f"{value:+d}".replace("-", "$-$")
    return f"\\textcolor{{dim}}{{{text}}}" if decided else f"\\textcolor{{big}}{{{text}}}" if abs(value) >= OPEN_REACH else text


def _tex_beside(cp, style, res, records):
    """The distance between two accents side by side, and whether it was checked."""
    state, record = beside_checks.status(records, chr(cp), style, res.beside)
    text = str(res.beside[0]) if res.beside else "?"
    if state == CHANGED:
        text += f", {CHANGED}" + (f" (was {record['clearance']})" if not res.beside or res.beside[0] != record["clearance"] else "")
    else:
        text += f", {state}"
    return r"\textcolor{" + {CHANGED: "big", TO_CHECK: "check"}.get(state, "dim") + "}{" + text + "}"


def _beside_states(entries, records):
    """{state: number of letter-styles}."""
    count = dict.fromkeys((CHANGED, TO_CHECK, SET, CHECKED), 0)
    for cp, per in entries:
        for style, res in per.items():
            count[beside_checks.status(records, chr(cp), style, res.beside)[0]] += 1
    return count


def _tex_rows(entries, letters, stacks=False):
    """Letters with an open difference: the precomposed glyph, the composed form, and composed - precomposed."""
    rows = []
    for cp, r in entries:
        text = letters[cp]
        composed = "".join(f'\\char"{ord(c):04X}\\relax' + (r"\cgj" if i == 0 else "")
                           for i, c in enumerate(text))
        label = _letter_label(cp, text)
        for _, change in _changes(cp, r):
            label += r"\\[-1pt]{\scriptsize\color{moved}" + change + "}"
        if stacks and not _is_split(r) and _beside(r):
            label += r"\\[-1pt]{\scriptsize\color{big}beside or nested, not listed}"
        cells = [r"\shortstack[l]{" + label + "}"]
        for s in STYLES:
            if s not in r:
                cells += ["", ""]
                continue
            res = r[s]
            glyphs = f'{{\\LARGE{STYLE_TEX[s]} \\char"{cp:04X}\\relax\\,{composed}}}'
            vals = [(r"$\approx$" if approx else "") + ", ".join(
                        _tex_delta(value, decided or res.split) for value, decided in zip((dx, dy), _decided(cp, side, s, dy)))
                    for _, side, dx, dy, approx in res.rows]
            if res.problem:
                vals.append(r"\textcolor{dim}{?}")
            if res.no_anchor:
                vals.append(r"\textcolor{dim}{no anchor}")
            if stacks:
                gaps = "; ".join("?" if gap is None else f"{gap:+d}, {sdx:+d}"
                                 for _, gap, sdx in res.stacks) or "?"
                vals.append(r"\textcolor{dim}{" + gaps.replace("-", "$-$") + "}")
            cells += [glyphs, r"\shortstack[r]{\footnotesize " + r"\\\footnotesize ".join(vals or ["—"]) + "}"]
        rows.append(" & ".join(cells) + r"\\[12pt]")
    return rows


def _tex_table(rows):
    cols = "l" + "cr" * len(STYLES)
    head = ("& " + " & ".join(r"\multicolumn{2}{c}{" + STYLE_LABEL[s] + "}" for s in STYLES)
            + r"\\\midrule\endhead")
    return "\n".join([r"\begin{longtable}{" + cols + r"}\toprule", head] + rows
                     + [r"\bottomrule\end{longtable}"])


def _tex_arrow(cp, style, size=r"\LARGE"):
    """The designer's glyph in gray, an arrow, and what the patched font shows."""
    glyph = f'{STYLE_TEX[style]}\\char"{cp:04X}\\relax'
    return f"{{{size}{{\\color{{dim}}\\Released{glyph}}}\\,{{\\normalsize$\\to$}}\\,{{{glyph}}}}}"


def _tex_move(move):
    """dx, dy of one accent, designer to patch; gray where it did not move, a dash where it cannot be measured."""
    if move.dx is None:
        return r"\textcolor{dim}{---}"
    text = (r"$\approx$" if move.approx else "") + f"{move.dx:+d}, {move.dy:+d}".replace("-", "$-$").replace("+0", "0")
    return text if move.size else r"\textcolor{dim}{" + text + "}"


def _move_size(moves):
    return max((m.size for per in moves.values() for m in per), default=0)


def _before_after_table(entries, letters, moves, records=None, notes=None, changes=True):
    """Letters with nothing open: designer -> patch, with how far each accent moved; the largest moves first within the
    order given by an open difference or a clearance to check. records: the clearance checks, shown only where one is
    not up to date. notes: {letter: [text]} for the label."""
    rows = []
    for cp, r in entries:
        label = _letter_label(cp, letters[cp])
        lines = [("moved", change) for _, change in _changes(cp, r) if changes]
        if chr(cp) in NARROW:
            lines.append(("dim", "accent narrower than the combining one"))
        lines += [("moved", note) for note in (notes or {}).get(chr(cp), ())]
        left = max((max(abs(dx), abs(dy)) for res in r.values() if not res.split for *_, dx, dy, _ in res.rows), default=0)
        if cp not in FINE:
            if _open(cp, r) and not _is_split(r):
                lines.append(("big", f"open: {_open(cp, r)} from the anchor"))
            elif left > SNAP_RESIDUE:
                lines.append(("dim", f"up to {left} from the anchor, kept"))
        if records is not None:
            lines += [("dim", _tex_escape(note)) for note in
                      sorted({c["note"] for c in records.get(chr(cp), {}).values() if c.get("note")})]
        label += "".join(r"\\[-1pt]{\scriptsize\color{" + colour + "}" + text + "}" for colour, text in lines)
        cells = [r"\shortstack[l]{" + label + "}"]
        for s in STYLES:
            if s not in r:
                cells += ["", ""]
                continue
            vals = [_tex_move(m) for m in moves[cp][s]]
            if records is not None and beside_checks.status(records, chr(cp), s, r[s].beside)[0] != CHECKED:
                vals.append(_tex_beside(cp, s, r[s], records))
            cells += [_tex_arrow(cp, s), r"\shortstack[r]{\footnotesize " + r"\\\footnotesize ".join(vals) + "}"]
        rows.append(" & ".join(cells) + r"\\[12pt]")
    return _tex_table(rows)


# Words with the letters whose accent goes above the ascender.
WORDS = (
    ("Skolt Sami", "sääʹmǩiõll"),
    ("Lakota", "wičháȟpi, maȟpíya"),
    ("Macedonian, romanized", "kuḱa, noḱ"),
)

# The other strategies that the sections before do not explain: (title, text, ((style, letters), ...)), shown released and patched.
STRATEGIES = (
    ("Two accents side by side, alike on a, e and o",
     "The second accent stands from the circumflex as in one model letter, where the designer had a different distance on each. In the semibold styles the small acute and grave of the capitals are heavier; "
     "in semibold italic the grave moves to the left of the circumflex, as in the other styles; and pairs that the designer drew as one outline (italic Ấ ấ Ẳ, semibold italic ế) are separated.",
     (("italic", "ẤẾỐ"), ("semibold_italic", "ẦỀỒ"), ("semibold_italic", "ầềồ"))),
    ("Heavier accents in the semibold styles",
     "Many accents of the capitals, the rings and the commas below were hardly heavier than in the light styles. They are redrawn with about the gain in weight that the designer gave the lowercase accents.",
     (("semibold", "ÉŠĞ"), ("semibold", "åů"), ("semibold_italic", "ÉŠĞ"))),
    ("Round dots in the italic styles",
     "The dots and diaereses that were leaning ovals are round, on the same centre.",
     (("italic", "ėṅö"), ("semibold_italic", "ėṅö"))),
    ("Letters rebuilt from the plain letter",
     "Italic Ǧ Ǩ Ǐ Ĵ Ǣ were drawn on another form of the letter, of another width. They are rebuilt from the plain letter and the accent; so is semibold italic Ĵ.",
     (("italic", "ǦǨǏĴǢ"), ("semibold_italic", "Ĵ"))),
)


def _redraw_section():
    """What the sections before do not explain: the accents above h and k, then the other strategies in brief."""
    letters = sorted((cp for cp in PLACE if decompose(cp)[0] in "hk"), key=lambda cp: (decompose(cp)[0], cp))
    out = [r"""\section{Other redrawing strategies}
The introduction lists how accents are moved to the anchors. This section adds only what is not explained there or in the sections on stacks and attached accents.

\subsection{Accents above the ascender: ĥ ȟ ḧ ḱ ǩ}
The designer set most of these accents in the space right of the ascender, at uneven heights. In the patch they are above the ascender, where the anchors of h and k put them, as in Brill, Gentium Plus, Noto Serif, STIX Two, Junicode and TeX Gyre Pagella. They take the flatter capital forms, as every letter with an ascender does in composed text, and as the designer's own ĺ does. The letter itself is not redrawn.

For Skolt Sami, the character variant \texttt{cv01} (in \texttt{fontspec}, \texttt{RawFeature=+cv01}) gives an alternate ǩ with the caron beside the ascender. Default and alternate: """
           + ", ".join(f"{{\\Large{STYLE_TEX[s]} ǩ {{\\addfontfeatures{{RawFeature=+cv01}}ǩ}}}}" for s in STYLES)
           + ".\n\n" r"\begin{center}\renewcommand{\arraystretch}{1}\begin{tabular}{l*{4}{@{\hspace{9mm}}c}}\toprule" "\n"
           "& " + " & ".join(STYLE_LABEL[s] for s in STYLES) + "\\\\\\midrule\n"]
    for cp in letters:
        cells = [f"U+{cp:04X}"] + [_tex_arrow(cp, s, "\\fontsize{32}{32}\\selectfont") for s in STYLES]
        out.append(" & ".join(cells) + "\\\\[6pt]\n")
    out.append("\\bottomrule\\end{tabular}\\end{center}\n\n"
               "\\begin{center}\\begin{tabular}{llllll}\\toprule & & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + "\\\\\\midrule\n")
    for label, words in WORDS:
        for family, name, version in (("\\Released", label, "released"), ("", "", "patch")):
            out.append(f"{name} & {version} & " + " & ".join(f"{{{family}\\Large{STYLE_TEX[s]} {words}}}" for s in STYLES)
                       + ("\\\\\n" if family else "\\\\[5pt]\n"))
    out.append("\\bottomrule\\end{tabular}\\end{center}\n\n"
               "\\newpage\\subsection{In brief}\nIn each sample the designer's glyphs are in gray, then the patch.\n\n")
    for title, text, samples in STRATEGIES:
        shown = "\\qquad ".join(
            f"{{\\small {STYLE_LABEL[s]}}}\\enspace{{\\fontsize{{26}}{{32}}\\selectfont{STYLE_TEX[s]} {{\\color{{dim}}\\Released{STYLE_TEX[s]} {chars}}}"
            f"\\,{{\\normalfont\\normalsize$\\to$}}\\,{chars}}}" for s, chars in samples)
        out.append(f"\\textbf{{{title}.}} {text}\n\n{shown}\n\n\\bigskip\n")
    return "".join(out)


def _fine_section(results, letters, moves):
    """The letters that are fine as drawn, by reason, designer -> patch."""
    out = ["\n\\subsection*{Not compared with the anchors}\n"
           f"These {len(FINE)} letters are not built from a letter and the ordinary accent, so they are not compared with the anchors (\\texttt{{data/precomposed\\_fine.py}}).\n\n"
           "\\textbf{Caron as an apostrophe} (ď Ľ ľ ť): the Czech and Slovak form, a drawing of its own. It could be built with a comma above right, which is not worth a redraw. The patch corrects only the space after them (stages 2b and 9e).\n\n"
           "\\textbf{Ring merged with the apex} (Å): on purpose; the letter is one of its own in the Scandinavian languages. The combining ring keeps its clearance.\n\n"
           "\\textbf{Horn and accent above}: the accent stands where the plain letter has it (ớ as ó), clear of the horn (stage 9-, 2026-12-30). Ơ ơ ư have no above anchor on purpose: Vietnamese has every combination it needs as a precomposed letter, and other marks would run into the horn. (Ư has U's anchor, because on it no mark touched the horn.)\n\n"
           ]
    entries = [(cp, results[cp]) for reason in (CARON, RING, HORN) for cp in FINE if FINE[cp] == reason and cp in results]
    out.append(_before_after_table(entries, letters, moves, changes=False))
    return "".join(out)


CHECK_LEGEND = ("Where the clearance between the two accents, the nearest distance between their outlines, is not checked by eye as they stand, it is the last number. It is\n"
                "\\begin{{itemize}}\\itemsep0pt\n"
                "\\item \\textcolor{{check}}{{to check}} ({to_check} letter-styles, with the nested ones): nobody has recorded looking at it;\n"
                "\\item \\textcolor{{dim}}{{set}} ({set}): set by the patch, by a rule approved on a test sheet (touching or joined accents, the grave of semibold italic), but not checked for the letter by itself;\n"
                "\\item not shown ({checked}): checked by eye, and the accents stand as they did then;\n"
                "\\item \\textcolor{{big}}{{changed}} ({changed}): checked, but the accents have moved since, by more than {same}.\n"
                "\\end{{itemize}}\n"
                "To record a check: \\texttt{{run\\_precomposed\\_redraw\\_report.py -{{}}-checked}} with the letters, and \\texttt{{-{{}}-styles}} and \\texttt{{-{{}}-note}} if needed.\n\n")


def _beside_section(title, lead, decisions, entries, letters, records, moves):
    """The letters of BESIDE or NESTED: designer -> patch, since that they are not stacked is decided."""
    rank = {CHANGED: 0, TO_CHECK: 1}

    def order(entry):
        cp, per = entry
        return (_open(cp, per) == 0, min(rank.get(beside_checks.status(records, chr(cp), s, r.beside)[0], 2) for s, r in per.items()),
                -_move_size(moves[cp]))

    chars = "".join(char for chars, _ in decisions for char in chars)
    chosen = sorted(((cp, r) for cp, r in entries if chr(cp) in chars), key=order)
    reasons = "".join(f"\\item {' '.join(chars)}: {reason}.\n" for chars, reason in decisions)
    return (f"\n\\subsection{{{title} ({len(chosen)})}}\n{lead}\n"
            f"\\begin{{itemize}}\\itemsep0pt\n{reasons}\\end{{itemize}}\n"
            + _before_after_table(chosen, letters, moves, records=records))


def _attached_table(attached, fonts):
    """Letters with only attached accents: designer -> patch, and whether the drawing changed."""
    from .precomposed_before_after import same_drawing   # it imports this module
    rows = []
    for cp in attached:
        cells = [r"\shortstack[l]{" + _letter_label(cp, decompose(cp)) + "}"]
        for s in STYLES:
            released, patched = fonts[s]
            if cp not in released.cmap or cp not in patched.cmap:
                cells += ["", ""]
                continue
            same = same_drawing(released, patched, chr(cp))
            cells += [_tex_arrow(cp, s), r"\footnotesize\textcolor{" + ("dim}{same" if same else "moved}{changed") + "}"]
        rows.append(" & ".join(cells) + r"\\[12pt]")
    return _tex_table(rows)


def write_sheet(results, attached, letters):
    from .precomposed_before_after import moves as measure   # it imports this module
    fonts = {s: (Style(s, released=True), Style(s)) for s in STYLES}
    moves = {cp: {s: measure(*fonts[s], cp, letters[cp]) for s in per} for cp, per in results.items()}
    flat, stacked = _ranked(results)
    over = sum(1 for _, r in flat if _size(r) >= THRESHOLD)
    still = sum(1 for cp, r in flat if _open(cp, r) >= OPEN_REACH)
    problems = sorted((cp, s, r.problem) for cp, per in results.items() if cp not in FINE
                      for s, r in per.items() if r.problem and not r.split)
    missing = {}
    for cp, per in results.items():
        for s, r in per.items():
            for side, _ in (r.no_anchor if cp not in FINE else ()):
                missing.setdefault((letters[cp][0], side), {}).setdefault(s, set()).add(chr(cp))

    count = {}
    for cp, per in results.items():
        for rule in {rule for rule, _ in _changes(cp, per)}:
            count[rule] = count.get(rule, 0) + 1

    off = max((max(abs(dx), abs(dy)) for cp, per in results.items() if cp not in FINE for s, r in per.items() if not r.split
               for _, side, dx, dy, _ in r.rows if s in _moves(chr(cp), side)[0]), default=0)

    head = r"""% Generated by run_precomposed_redraw_report.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\Released{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]
\newcommand{\cgj}{\char"034F\relax}
\definecolor{dim}{RGB}{120,120,120}\definecolor{big}{RGB}{180,30,30}\definecolor{moved}{RGB}{30,80,160}\definecolor{check}{RGB}{190,100,0}
\begin{document}
\section*{Precomposed letters: every letter against the patched anchors, and the letters whose accents the patch moves}
\tableofcontents
"""
    unmatched = "listed near the end, unless the font splits the letter" if problems else "only in letters that the font splits"
    intro = f"""\\newpage\\section{{Introduction: how to read the tables}}
HarfBuzz substitutes the precomposed glyph wherever there is one, so where its accent is away from the place the patched anchors give, letters with and without a precomposed form disagree. Sections 2 and 3 show every letter: those with at most one accent above and one below, and the stacks (two accents above), which are apart because the designer's own cannot be reconstructed by anchoring. The letters with a difference that is still open come first. Once a letter has nothing open, its table shows \\textbf{{the designer's glyph $\\to$ the patched one}}. Of the {len(flat)} letters that are not stacks, {over} are {THRESHOLD} or more units off in some style, and {still} have an open difference of {OPEN_REACH} or more.

\\textbf{{What the patch has already moved.}} The main strategy is \\textbf{{snapping to the anchors}}: the accent of the precomposed letter is put where the patched anchors put the combining mark, so that both forms of the letter agree. The letters are marked \\textcolor{{moved}}{{in blue}} in the tables, with the styles where it is not all four, and listed by letter in \\texttt{{data/precomposed\\_redraw.py}}:
\\begin{{itemize}}\\itemsep0pt
\\item \\textcolor{{moved}}{{snapped}} ({count['SNAP']} letters): the designer's accent, its drawing kept, is moved to the anchor. Sideways it goes exactly there. Its height, where it was out of line, is set to that of the combining mark, along the slant, one height per accent and style; where it already agreed it is left. What remains between accent and anchor is at most {off}. Six letters count as snapped because they are measured within {MEASURED} of the anchor in every style, though another rule put them there: ḃ ḋ ḣ ỵ, only set in height (the dot anchors take their place sideways from these letters, so there the agreement is no independent check), and Ÿ Ẅ, whose diaeresis is replaced by the capital form, level with Ü's. On ĩ ī ĭ ȋ the accent is at the anchor, but the designer drew it about 10\\% narrower than the combining mark, in every style, and the patch keeps that: a letter with a CGJ before the accent has the wider one. The heights set are, above, those of the dot, hook, macron, double grave, diaeresis and the ring of å ẘ ẙ ů, and of some circumflexes, acutes, graves, tildes and carons; below, those of the dot, diaeresis, macron, comma, circumflex and tilde, and of the breve in semibold.
\\item \\textcolor{{moved}}{{redrawn}} ({count['PLACE']} letters: ĥ ȟ ḧ ḱ ǩ, explained in the last section): snapped too, but the accent is replaced by the combining mark, so it is exactly at the anchor.
\\item \\textcolor{{moved}}{{moved sideways}} ({count['SIDEWAYS']} letters): not fully snapped, on purpose. In the romans ì moves only as far as î, and À Ȁ as far as Â, because the anchor would put the grave further right than the comparison fonts have it; Ȁ also has its \\textcolor{{moved}}{{height set}}, as the other double graves. The lower accent of Ẫ Ễ Ỗ Ẵ Ẳ keeps a height that leaves room for the upper one. Ů is \\textcolor{{moved}}{{level with}} Û's accent.
\\item \\textcolor{{moved}}{{dot resized, centred}} ({count['NESTED_DOT']} letters: Ṥ Ṧ ṥ ṧ): the second accent only.
\\item \\textcolor{{moved}}{{split}} ({count['split']} letters, all with two accents): the font does not use the designer's glyph but stacks the accents itself (\\texttt{{ccmp}}), so they are shown apart, at the end of the section on stacks, measured as the glyphs that make the stack.
\\end{{itemize}}

\\textbf{{Comparison with the anchors}} (what is open). Each precomposed Latin letter (U+00C0--U+024F, U+1E00--U+1EFF, U+2C60--U+2C7F, U+A720--U+A7FF) is decomposed canonically, one level at a time, but an attached accent (horn, cedilla, ogonek) is never split off: Ữ is Ư + tilde, Ḉ is Ç + acute, as HarfBuzz composes them. The cedilla of Ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ is drawn as a comma, and is read as U+0326. The decomposition is shaped with HarfBuzz in the patched font, with a CGJ after the letter so that it is not recomposed: ccmp still gives the dotless i and j and the \\texttt{{.cap}} accents, and both mark lookups (the main one and the dot lookup) apply. Each shaped glyph's outline is then found in the precomposed glyph (contours matched by translation, within 1 unit; the other form of an accent, \\texttt{{.cap}} or not, where the precomposed glyph uses it). Where the letter is not an exact copy it is located by stage 9's ink fit (\\texttt{{fit\\_base}}); where the accent is not, it is taken as the contours wholly above or below the letter. Both are marked $\\approx$: less exact, and an accent drawn differently from the combining one (scaled, redrawn) shows its drawing difference too.

\\textbf{{Reading the tables.}} \\textcolor{{dim}}{{Gray}} $\\to$ black: the designer's glyph (the released font), then what the patched font shows. \\textbf{{dx, dy = how far the patch moved the accent}}, measured from the letter, positive to the right and up; one pair for each accent, in decomposition order. dx is at the middle of the accent's outline box, across the slant in the italics, so an accent that moves along the slant has dx 0; dy is at the edge next to the letter (bottom above, top below). \\textcolor{{dim}}{{0, 0}}: not moved. $\\approx$: the accent or the letter is also drawn differently (heavier, rounder, replaced), so the numbers include that. \\textcolor{{dim}}{{---}}: not measurable, because the designer's accent is joined to the letter or to the other accent, or drawn in more parts. In gray under the letter, an accent that stays some distance from the anchor on purpose.

\\textbf{{Open letters}}, if there are any, are shown differently: the precomposed glyph and beside it the composed letter + CGJ + accent, what a redraw would give, with dx, dy = composed $-$ precomposed, how far the accent would still have to move. \\textcolor{{dim}}{{?}}: an accent that could not be matched ({unmatched}). Under each code point: the letter and its accents.
"""
    body = [head, intro]

    def by_move(entry):
        return -_move_size(moves[entry[0]]), entry[0]

    still_open = any(_open(cp, r) for cp, r in flat)
    body.append(f"\\newpage\\section{{One accent above, below or both ({len(flat)})}}\n"
                + (ORDER if still_open else "Every letter with at most one accent above and one below, the largest moves first.\n"))
    for title, text, chosen in _groups(flat):
        if not chosen:
            continue
        body.append(f"\n\\subsection{{{title} ({len(chosen)})}}\n{text}\n\n")
        body.append(_before_after_table(sorted(chosen, key=by_move), letters, moves) if title == DONE
                    else _tex_table(_tex_rows(chosen, letters)))
    body.append(_fine_section(results, letters, moves))

    records = beside_checks.load()
    beside = [(cp, r) for cp, r in stacked if chr(cp) in BESIDE_LETTERS and not _is_split(r)]
    drawn = [(cp, r) for cp, r in stacked if chr(cp) not in BESIDE_LETTERS and not _is_split(r)]
    body.append(f"\n\\newpage\\section{{Stacks: two accents above ({len(stacked)})}}\n"
                "The designer's glyph, then the patch, with the move of the first accent (the one next to the letter) and below it that of the second. Any letters with an open difference come first, then those whose accents are side by side or nested on purpose, and last those that the font splits. "
                "Only the first accent is compared with the anchors. The second one, where the letter is not split, is the designer's composition, which the patch's rule for stacks (stage 9d) would set otherwise.\n"
                + ("In the tables of open letters, in gray: the gap from the first accent to the second, and the second's horizontal offset from the first.\n" if any(_open(cp, r) for cp, r in drawn) else ""))
    split = [(cp, r) for cp, r in stacked if _is_split(r)]
    how = {char: (f"designer: {what}", f"stacked since {day}") for chars, what, day in UNSTACKED for char in chars}
    changed = [(cp, r) for cp, r in split if any(chr(cp) in chars for chars, *_ in UNSTACKED)]
    count = _beside_states(beside, records)
    legend = (f"The clearance between the two accents was checked by eye in every letter and style ({count[CHECKED]}, with the nested ones), and they stand as they did then; if one moves, its clearance is shown here in red. "
              if count[CHECKED] == sum(count.values()) else "") or CHECK_LEGEND.format(to_check=count[TO_CHECK], set=count[SET], checked=count[CHECKED], changed=count[CHANGED], same=beside_checks.SAME)
    for title, text, chosen in _groups(drawn):
        done = title == DONE
        if done:
            body.append(_beside_section(
                "Side by side on purpose",
                "The second accent next to the first, by decision (\\texttt{data/precomposed\\_beside.py}). The stack that the anchors would give is not shown, and the height of the first accent is no open difference. " + legend + "Decided:",
                BESIDE, beside, letters, records, moves))
            body.append(_beside_section(
                "Nested on purpose",
                "The second accent between the parts of the first or in its bowl, by decision (the same file), checked as in the last section. Decided:",
                NESTED, beside, letters, records, moves))
            title = "Stacked by the designer, and kept"
            text = "Nothing is open: the first accent is at the anchor or decided. The font uses these glyphs, with the second accent above the first as the designer composed it; it does not split them, as it does those of the next two sections."
        if not chosen:
            continue
        body.append(f"\n\\subsection{{{title} ({len(chosen)})}}\n{text}\n\n")
        body.append(_before_after_table(sorted(chosen, key=by_move), letters, moves) if done
                    else _tex_table(_tex_rows(chosen, letters, stacks=True)))
    body.append(f"\n\\subsection{{Changed to stacked ({len(changed)})}}\n"
                "A reminder: the designer had these side by side or nested, and the patch stacks them, by decision (\\texttt{UNSTACKED} in \\texttt{data/precomposed\\_beside.py}). The patch shows the letter with its first accent (Ē for Ḗ) and a combining mark, stacked by the patch's rule (split in \\texttt{ccmp}). Nothing is left to do.\n\n"
                + _before_after_table(sorted(changed, key=by_move), letters, moves, notes=how, changes=False))
    body.append(f"\n\\subsection{{Stacked by the designer too, now by the font ({len(split) - len(changed)})}}\n"
                "Split in the same way, so that they agree with the letters that have no precomposed form: the designer had the second accent above the first, but unevenly, or joined to the first (Ǖ Ǟ Ȫ in semibold italic, Ǻ). Nothing is left to do.\n\n"
                + _before_after_table(sorted((e for e in split if e not in changed), key=by_move), letters, moves, changes=False))

    if missing:
        body.append(f"\n\\newpage\\section{{Letters without an anchor ({len(missing)})}}\n"
                "The letter has no above or below anchor for the accent in the patched font, so the composed accent is not placed and the comparison says nothing about the precomposed glyph. A gap in the anchors, to fill.\n\n\\begin{itemize}\\itemsep0pt\n")
    for (base, side), per in sorted(missing.items()):
        uses = "; ".join(f"{STYLE_LABEL[s]}: {' '.join(sorted(cs))}" for s, cs in per.items())
        body.append(f"\\item {base} U+{ord(base):04X} {side}, used by {uses}\n")
    if missing:
        body.append("\\end{itemize}\n")

    body.append(f"\n\\newpage\\section{{Only attached accents ({len(attached)})}}\n"
                "In " + " ".join(chr(cp) for cp in attached if chr(cp) != "ģ") + " the cedilla, ogonek or horn is part of the letter's drawing, not placed by the above or below anchor, so there is no dx or dy to give; the table says whether the patch changed the drawing (a move of the whole letter or a new width is not counted). "
                "They were reviewed separately (\\texttt{attached\\_test\\_sheet.pdf}, \\texttt{horn\\_caron\\_test\\_sheet.pdf}), and nothing is open here.\n\n"
                "\\textbf{In the patch} these letters keep the designer's cedilla, ogonek and horn, and text shows these glyphs, also when the mark is typed separately. The exceptions:\n"
                "\\begin{itemize}\\itemsep0pt\n"
                "\\item italic Ą is rebuilt from the plain A, with its own ogonek;\n"
                "\\item Ę in the italic styles loses a stray point at the foot of its lower arm;\n"
                "\\item the horn of Ư in the italic styles is nearer the stem;\n"
                "\\item the dot of semibold į is level with that of i;\n"
                "\\item some advance widths change in the semibold styles, and in semibold italic some letters move sideways as a whole.\n"
                "\\end{itemize}\n"
                "The patch's new cedilla and ogonek anchors (stage 9a2) serve the letters that have no precomposed form, such as ɔ̨ and o̧. "
                "An above or below accent added to a letter of this section (Ḉ, ớ, ǭ) is compared in the sections before.\n\n"
                "Also not compared: ģ, whose cedilla is drawn as a turned comma above the letter, so the below anchor does not place it. In the semibold styles the patch makes this comma as heavy as the others. "
                "The other letters that have a cedilla in Unicode and a comma in the font (Ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ) are compared as letter + U+0326, in the section on single accents.\n\n"
                + _attached_table(attached, fonts) + "\n")

    if problems:   # none since the joined accents were separated (JOINED, 2026-12-30)
        body.append(f"\n\\section{{Not compared ({len(problems)} letter-styles)}}\n"
                    "The letter or an accent is neither an exact copy in the precomposed glyph nor found by the fallbacks: two accents merged into one outline, or a letter redrawn beyond the fit. "
                    "Letters that the font splits (\\texttt{ccmp}) are not listed, since their own glyph is not used; they are at the end of the section on stacks.\n\n"
                    "{\\small\\begin{longtable}{lll}\\toprule letter & style & what\\\\\\midrule\\endhead\n")
        for cp, s, problem in problems:
            body.append(f"{chr(cp)} U+{cp:04X} & {STYLE_LABEL[s]} & {_tex_escape(problem)}\\\\\n")
        body.append("\\bottomrule\\end{longtable}}\n")
    body.append("\n\\newpage\n" + _redraw_section() + "\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    return flat, stacked, over


def write_report(checked=(), styles=STYLES, note=""):
    """checked: letters whose clearance between side-by-side accents was checked by eye, in styles; recorded first."""
    letters = _letters()
    results, attached = collect()
    if checked:
        measured = {(chr(cp), s): r.beside for cp, per in results.items() for s, r in per.items()}
        print("\n".join(beside_checks.record(measured, checked, styles, note)))
    flat, stacked, over = write_sheet(results, attached, letters)
    print(f"{len(results)} letters compared: {len(flat)} that are not stacks "
          f"({over} reach {THRESHOLD}), {len(stacked)} stacks")
    count = _beside_states([(cp, r) for cp, r in stacked if chr(cp) in BESIDE_LETTERS], beside_checks.load())
    print("side by side, clearance: " + ", ".join(f"{n} {state}" for state, n in count.items()) + " (letter-styles)")
    print(f"wrote {TEX_PATH.relative_to(ROOT)}; PDF: cd tex && xelatex precomposed_redraw_sheet.tex (three runs)")
