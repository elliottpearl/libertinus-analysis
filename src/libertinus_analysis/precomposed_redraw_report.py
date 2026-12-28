# precomposed_redraw_report.py
"""
Precomposed letters whose accents sit away from where the patched anchors put
the same accent on the same letter: candidates for redrawing the precomposed
glyph to the patch's anchors.

Each precomposed Latin letter is decomposed canonically, one level at a time,
but an attached accent (horn, cedilla, ogonek) is never split off: Ữ is Ư +
tilde, Ḉ is Ç + acute, as HarfBuzz composes them. Letters whose only accents
are attached (Ç ş ơ) are not compared. The decomposition is shaped with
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

Only the first accent on each side is compared. A letter with a second accent
on the same side (a stack) is listed apart from the ranking: the second accent
is placed on the first by stage 9d's mark-to-mark, and many stacks are the
designer's own composition (data/precomposed_designer_stacks.py). For each
stack the precomposed glyph's gap between the two accents and the second
accent's horizontal offset are given; a negative gap (the second accent beside
the first) marks a stack like the designer's.

Letters that are fine as drawn (data/precomposed_fine.py: the apostrophe carons, the
ring of Å, the Vietnamese horn letters) are neither compared nor ranked, only shown. The sheet ends
with the letters that stage 9- of the patch redraws (PLACE in data/precomposed_redraw.py,
font_patching_accents.py), released against patched. The letters whose accent the patch moves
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

from data.precomposed_designer_stacks import DESIGNER_STACKS
from data.precomposed_fine import CARON, FINE, HORN, RING
from data.precomposed_redraw import ALL, FOOT, ITALICS, LEVEL, NESTED_DOT, PLACE, ROMANS, SHIFT, TOP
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
BELOW = 220

# A letter is a redraw candidate from this delta (units, the larger of |dx|, |dy|).
THRESHOLD = 20

# Lowercase letters whose hook or short stem gives the accent above a place of its own: outliers
# of any group they are in, so the patterns table gives them apart.
NARROW = "fſt"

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
        self.problem = None   # what could not be matched
        self.attached = False
        self.split = False    # ccmp splits the precomposed letter, so that the font stacks its accents
        self.no_anchor = []   # (side, letter glyph) where the letter has no anchor

    @property
    def stacked(self):
        return bool(self.stacks)


class Style:
    def __init__(self, style_key, ttfont=None):
        """The style's patched font, or `ttfont` (a patched font in memory)."""
        self.key = style_key
        path = FONTS[f"{style_key}_patch"]["path"]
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
            self.ttfont, FONTS[f"{style_key}_patch"]["lookup_index"])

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
        return result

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
                     key=lambda i: (i[0] not in DESIGNER_STACKS, not _beside(i[1]), -_size(i[1]), i[0]))
    return flat, stacked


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


def _changes(cp, per_style=None):
    """What the patch does to the letter's accents, as [(rule, text)], from the lists in data/precomposed_redraw.py."""
    char, out = chr(cp), []
    if cp in PLACE:
        out.append(("PLACE", "redrawn" + _in_styles(PLACE[cp][0])))
    for side in ("above", "below"):
        styles = {s for chars, where, which, _ in SHIFT if char in chars and which == side for s in where}
        if styles:
            out.append(("SHIFT", f"moved sideways {side}" + _in_styles(styles)))
    if char in LEVEL:
        glyph, other, _ = LEVEL[char]
        out.append(("LEVEL", ("capital form, " if glyph else "") + f"level with {other}"))
    for rule, entries, side in (("FOOT", FOOT, "above"), ("TOP", TOP, "below")):
        styles = {s for chars, where, _, _ in entries if char in chars for s in where}
        if styles:
            out.append((rule, f"height set {side}" + _in_styles(styles)))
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


def _tex_rows(entries, letters, stacks=False):
    rows = []
    for cp, r in entries:
        text = letters[cp]
        composed = "".join(f'\\char"{ord(c):04X}\\relax' + (r"\cgj" if i == 0 else "")
                           for i, c in enumerate(text))
        label = _letter_label(cp, text)
        for _, change in _changes(cp, r):
            label += r"\\[-1pt]{\scriptsize\color{moved}" + change + "}"
        if stacks:
            tag = "D" if cp in DESIGNER_STACKS else ("beside" if _beside(r) else "")
            if tag:
                label += r"\\{\scriptsize\color{dim}" + tag + "}"
        cells = [r"\shortstack[l]{" + label + "}"]
        for s in STYLES:
            if s not in r:
                cells += ["", ""]
                continue
            res = r[s]
            glyphs = f'{{\\LARGE{STYLE_TEX[s]} \\char"{cp:04X}\\relax\\,{composed}}}'
            vals = [(r"$\approx$" if approx else "") + f"{_tex_number(dx)}, {_tex_number(dy)}"
                    for _, _, dx, dy, approx in res.rows]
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


def _median_and_range(values):
    """Two cells: the median of sorted values, and the lowest to the highest."""
    return f"{_tex_number(values[len(values) // 2])} & ${values[0]:+d}$ to ${values[-1]:+d}$"


def _patterns(results, letters):
    """
    Groups of letters that differ alike: per style, accent and case, the
    exact measurements, where at least 3 letters and a quarter of the group reach
    the threshold. NARROW letters are left out of the group and given beside it.
    """
    groups, narrow = {}, {}
    for cp, per in results.items():
        if cp in FINE or _is_stacked(per):
            continue
        case = "capital" if unicodedata.category(chr(cp)) == "Lu" else "lowercase"
        for s, r in per.items():
            for mcp, side, dx, dy, approx in r.rows:
                if approx:
                    continue
                if letters[cp][0] in NARROW and side == "above":
                    narrow.setdefault((s, mcp, case), []).append((chr(cp), dx, dy))
                else:
                    groups.setdefault((s, mcp, case), []).append((dx, dy, chr(cp)))
    out = []
    for (s, mcp, case), values in groups.items():
        big = [v for v in values if max(abs(v[0]), abs(v[1])) >= THRESHOLD]
        if len(big) >= 3 and 4 * len(big) >= len(values):
            dxs = sorted(v[0] for v in values)
            dys = sorted(v[1] for v in values)
            out.append((len(big), s, mcp, case, len(values), dxs, dys, "".join(v[2] for v in big)))
    out.sort(key=lambda o: (-o[0], STYLES.index(o[1]), o[2]))
    rows = []
    for n, s, mcp, case, total, dxs, dys, chars in out:
        rows.append(f"{STYLE_LABEL[s]} & U+{mcp:04X} {_short_mark(chr(mcp))} & {case} & "
                    f"{n} / {total} & {_median_and_range(dxs)} & {_median_and_range(dys)} & "
                    f"{{{STYLE_TEX[s]} {chars}}} & "
                    + "; ".join(f"\\mbox{{{{{STYLE_TEX[s]} {c}}} ${dx:+d}, {dy:+d}$}}" for c, dx, dy in narrow.get((s, mcp, case), [])) + "\\\\")
    return ("{\\setlength{\\tabcolsep}{3.5pt}\\begin{longtable}{lllrrrrrp{6.5cm}>{\\raggedright\\arraybackslash}p{3.9cm}}\\toprule style & accent & case & "
            f"$\\geq${THRESHOLD} / all & median dx & range dx & median dy & range dy & letters $\\geq${THRESHOLD} & apart: f ſ t (dx, dy)\\\\"
            "\\midrule\\endhead\n" + "\n".join(rows) + "\n\\bottomrule\\end{longtable}}")


# Words with the redrawn letters, and each beside ĺ, whose accent the designer
# already set above the ascender, or beside ĥ, redrawn with them.
WORDS = (
    ("Skolt Sami", "sääʹmǩiõll"),
    ("Lakota", "wičháȟpi, ȟé, maȟpíya"),
    ("Macedonian, romanized", "kuḱa, noḱ, sreḱa"),
    ("Kurdish", "ḧeft, ḧeywan"),
    ("Esperanto", "eĥoŝanĝo, ĥoro"),
    ("beside ĺ and ĥ", "ĺḱĺ ĥȟĥ ĥḧĥ ĺǩĺ"),
)


# Capitals whose accent below is redrawn in semibold italic, in words; the rest of each word is for comparison.
WORDS_BELOW = (
    ("Venda", "Ṱhohoyanḓou, ṰHOHOYANḒOU, TSHIVENḒA"),
    ("Arabic, transliterated", "Ḍād, RAMAḌĀN, ḌḤṢṬẒ"),
    ("beside each other", "ḒḘḼṊṰṶ"),
)


def _redraw_below_section(changes):
    """The capitals redrawn in semibold italic only: released, patched, then in words and in numbers."""
    s = "semibold_italic"
    by = {c["cp"]: c for c in changes[s]}
    letters = sorted((cp for cp in PLACE if PLACE[cp][0] == (s,)), key=lambda cp: (len(decompose(cp)), decompose(cp)[1], cp))
    out = ["\n\\newpage\\subsection*{Accents below, semibold italic only}\n"
           "The accents of Ḓ Ḙ Ḽ Ṋ Ṱ Ṷ Ḍ are redrawn in semibold italic (decided 2026-12-26). The designer set them right of the letter's middle, by a different amount under each (24 to 144 units, across the slant), in this style only. Now they are where the patched below anchors put them, as in the designer's own italic and in Brill. The dot of Ḍ is level with those of Ḅ Ḥ Ḳ \\ldots, whose height is set too. The letters and their widths do not change.\n\n"
           "\\begin{center}\\begin{tabular}{l" + "c" * len(letters) + "}\\toprule\n"
           "& " + " & ".join(f"U+{cp:04X}" for cp in letters) + "\\\\\\midrule\n"]
    for label, family in (("released", "\\Released"), ("patch", "")):
        out.append(label + " & " + " & ".join(
            f"{{{family}\\fontsize{{44}}{{54}}\\selectfont{STYLE_TEX[s]}\\char\"{cp:04X}\\relax}}" for cp in letters) + "\\\\[14pt]\n")
    out.append("italic, patch & " + " & ".join(
        f"{{\\fontsize{{44}}{{54}}\\selectfont{STYLE_TEX['italic']}\\char\"{cp:04X}\\relax}}" for cp in letters) + "\\\\[14pt]\n")
    out.append("\\bottomrule\\end{tabular}\\end{center}\n\n\\begin{longtable}{lll}\\toprule & released & patch\\\\\\midrule\\endhead\n")
    for label, words in WORDS_BELOW:
        out.append(f"{{\\small {label}}} & {{\\Released\\Large{STYLE_TEX[s]} {words}}} & {{\\Large{STYLE_TEX[s]} {words}}}\\\\[5pt]\n")
    out.append("\\bottomrule\\end{longtable}\n\n{\\small\\begin{longtable}{llrrr}\\toprule letter & accent & top, released & patch & dx\\\\\\midrule\\endhead\n")
    for cp in letters:
        c = by[cp]
        mid = [(b[0] + b[2]) / 2 - SLOPE[s] * (b[1] + b[3]) / 2 for b in (c["old"], c["new"])]
        out.append(f"{chr(cp)} U+{cp:04X} & \\texttt{{{_tex_escape(c['mark'])}}} & {_tex_number(round(c['old'][3])).replace(chr(92) + 'textcolor{big}', '')} & "
                   f"{_tex_number(round(c['new'][3])).replace(chr(92) + 'textcolor{big}', '')} & "
                   f"{f'{round(mid[1] - mid[0]):+d}'.replace('-', '$-$')}\\\\\n")
    out.append("\\bottomrule\\end{longtable}}\n")
    return "".join(out)


def _redraw_section(changes):
    """The redrawn letters: released against patched, large, then in words, then in numbers."""
    by = {(c["cp"], s): c for s, cs in changes.items() for c in cs}
    letters = sorted((cp for cp in PLACE if PLACE[cp][0] == ALL), key=lambda cp: (decompose(cp)[0], cp))
    out = ["""\\section{The redrawn letters}
The letters whose accent is replaced (\\texttt{PLACE}). Those whose accent is only moved are on their own test sheets: \\texttt{accent\\_shift}, \\texttt{feet\\_below}, \\texttt{capital\\_ring}, \\texttt{hook\\_above}, \\texttt{dot\\_above}, \\texttt{dot\\_macron\\_below} and \\texttt{stacked\\_dot\\_test\\_sheet.pdf}.

\\subsection*{Accents above, on h and k, in all four styles}
The accents of ḱ ǩ ȟ ḧ ĥ are redrawn in the patch in all four styles (stage 9-; decided 2026-12-19, ĥ outside regular 2026-12-26). The designer set them in the space right of the ascender, at uneven heights, except on ĥ outside regular, where the accent is above the ascender but up to 40 units from where the others go. Now they sit above the ascender, where the patched anchors of h and k put them, as in Brill, Gentium Plus, Noto Serif, STIX Two, Junicode and TeX Gyre Pagella. They take the flatter capital forms that every letter with an ascender takes in composed text (caron, dieresis, acute, circumflex), and that the designer used on ĺ in every style and on ĥ in all but regular.

Only the accent is replaced: the redraw does not change the letter or its width. Semibold italic ḧ ḱ ǩ are wider than in the released font because stage 2b corrected their widths.

\\begin{center}\\renewcommand{\\arraystretch}{1}
\\begin{tabular}{l*{4}{@{\\hspace{9mm}}c@{\\hspace{4mm}}c}}\\toprule
""".replace("\\\\", "\\")]
    out.append("& " + " & ".join(r"\multicolumn{2}{c}{" + STYLE_LABEL[s] + "}" for s in STYLES) + r"\\" + "\n")
    out.append(("& released & patch " * 4) + r"\\\midrule" + "\n")
    for cp in letters:
        cells = [f"U+{cp:04X}"]
        for s in STYLES:
            glyph = f"{STYLE_TEX[s]}\\char\"{cp:04X}\\relax"
            cells.append("{\\Released\\fontsize{44}{44}\\selectfont" + glyph + "}")
            cells.append("{\\fontsize{44}{44}\\selectfont" + glyph + "}" if (cp, s) in by
                         else r"\textcolor{dim}{\small unchanged}")
        out.append(" & ".join(cells) + r"\\[10pt]" + "\n")
    out.append("\\bottomrule\\end{tabular}\\end{center}\n\n")

    out.append("\\newpage\\subsection*{In words}\nUpper line: released fonts. Lower line: the patch.\n\n"
               "{\\setlength{\\tabcolsep}{5pt}\\begin{longtable}{l" + "l" * 4 + "}\\toprule & "
               + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule\endhead" + "\n")
    for label, words in WORDS:
        for family, name in (("\\Released", label), ("", "")):
            out.append(f"{{\\small {name}}} & " + " & ".join(
                f"{{{family}\\Large{STYLE_TEX[s]} {words}}}" for s in STYLES)
                + (r"\\[3pt]" if family else r"\\[12pt]") + "\n")
    out.append("\\bottomrule\\end{longtable}}\n\n")

    out.append("\\subsection*{In numbers}\nBottom and top of the accent, and how far its middle moves "
               "(dx, across the slant in the italics). The ascender of h and k ends at 698.\n\n"
               "{\\small\\begin{longtable}{lllrrrl}\\toprule letter & style & new accent & released & patch & dx & "
               "advance (letter's)" + r"\\\midrule\endhead" + "\n")
    for cp in letters:
        for s in STYLES:
            c = by.get((cp, s))
            if c is None:
                continue
            o, n = c["old"], c["new"]
            mid = [(b[0] + b[2]) / 2 - SLOPE[s] * (b[1] + b[3]) / 2 for b in (o, n)]
            adv = f"{c['advance']}" + (f" \\textcolor{{big}}{{({c['base_advance']})}}"
                                       if c["advance"] != c["base_advance"] else "")
            out.append(f"{chr(cp)} U+{cp:04X} & {STYLE_LABEL[s]} & \\texttt{{{_tex_escape(c['mark'])}}} & "
                       f"{o[1]:.0f}--{o[3]:.0f} & {n[1]:.0f}--{n[3]:.0f} & "
                       f"{f'{round(mid[1] - mid[0]):+d}'.replace('-', '$-$')} & {adv}" + r"\\" + "\n")
    out.append("\\bottomrule\\end{longtable}}\n")
    return "".join(out) + _redraw_below_section(changes)


def _fine_section():
    """The letters that are fine as drawn: the glyphs only, by reason."""
    out = ["\n\\subsection*{Fine as they are}\n"
           f"These {len(FINE)} letters are not built from a letter and the ordinary accent, so they are not measured, and they are not to be redrawn (\\texttt{{data/precomposed\\_fine.py}}).\n\n"
           "\\textbf{Caron as an apostrophe} (ď Ľ ľ ť): the Czech and Slovak form, a drawing of its own. It could be built with a comma above right, which is not worth a redraw.\n\n"
           "\\textbf{Ring merged with the apex} (Å): on purpose; the letter is one of its own in the Scandinavian languages. The combining ring keeps its clearance.\n\n"
           "\\textbf{Horn and accent above}: the designer's own compositions for Vietnamese. Ơ ơ ư have no above anchor on purpose: Vietnamese has every combination it needs as a precomposed letter, and other marks would run into the horn. (Ư has U's anchor, because on it no mark touched the horn. The accents of Ứ Ừ Ử Ữ are left alone with the rest.)\n\n"
           "{\\Large\\begin{longtable}{llll}\\toprule & {\\normalsize caron} & {\\normalsize ring} & {\\normalsize horn}\\\\\\midrule\\endhead\n"]
    for s in STYLES:
        cells = [" ".join(chr(cp) for cp in FINE if FINE[cp] == reason) for reason in (CARON, RING, HORN)]
        out.append(f"{{\\normalsize {STYLE_LABEL[s]}}} & " + " & ".join(f"{{{STYLE_TEX[s]} {c}}}" for c in cells) + "\\\\[3pt]\n")
    out.append("\\bottomrule\\end{longtable}}\n")
    return "".join(out)


def write_sheet(results, attached, letters, changes):
    flat, stacked = _ranked(results)
    over = sum(1 for _, r in flat if _size(r) >= THRESHOLD)
    problems = sorted((cp, s, r.problem) for cp, per in results.items() if cp not in FINE
                      for s, r in per.items() if r.problem)
    missing = {}
    for cp, per in results.items():
        for s, r in per.items():
            for side, _ in (r.no_anchor if cp not in FINE else ()):
                missing.setdefault((letters[cp][0], side), {}).setdefault(s, set()).add(chr(cp))

    count = {}
    for cp, per in results.items():
        for rule in {rule for rule, _ in _changes(cp, per)}:
            count[rule] = count.get(rule, 0) + 1

    head = r"""% Generated by run_precomposed_redraw_report.py; do not edit.
\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}\usepackage{array}\usepackage{longtable}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1.2cm,right=1.2cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\LTleft}{0pt}\setlength{\LTright}{\fill}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\Released{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]
\newcommand{\cgj}{\char"034F\relax}
\definecolor{dim}{RGB}{120,120,120}\definecolor{big}{RGB}{180,30,30}\definecolor{moved}{RGB}{30,80,160}
\begin{document}
\section*{Precomposed letters: every letter against the patched anchors, and the letters whose accents the patch moves}
\tableofcontents
"""
    intro = f"""\\newpage\\section{{Introduction: how to read the tables}}
HarfBuzz substitutes the precomposed glyph wherever there is one, so where its accent is away from the place the patched anchors give, letters with and without a precomposed form disagree. Sections 3 and 4 show every letter: those with one accent per side, by how far they are off, and the stacks (two accents on one side), which are apart because the designer's own cannot be reconstructed by anchoring. In each table, the composed form on the right is what a redraw would give. Of the {len(flat)} letters with one accent per side, {over} are {THRESHOLD} or more units off (red) in some style. The vertical differences are mostly rules, alike for a whole group of letters (the patterns table); the horizontal ones differ from letter to letter. 

\\textbf{{What the patch has already moved.}} The patched fonts are measured, so these changes are in the numbers. The letters are marked \\textcolor{{moved}}{{in blue}} in the tables, with the styles where it is not all four, and listed by letter in \\texttt{{data/precomposed\\_redraw.py}}:
\\begin{{itemize}}\\itemsep0pt
\\item \\textcolor{{moved}}{{redrawn}} ({count['PLACE']} letters, the last section): the accent is replaced by the combining mark where the patched anchors put it, so dx and dy are 0.
\\item \\textcolor{{moved}}{{moved sideways}} ({count['SHIFT']} letters): the designer's accent, moved to the anchor's dx only; its height stays, so dy need not be 0. In the romans ì and ȉ go by the circumflex of î, not by their own accent.
\\item \\textcolor{{moved}}{{height set}} (above: {count['FOOT']} letters, the dot and the hook; below: {count['TOP']}, the dot, the diaeresis and the macron): the edge of the designer's accent that faces the letter is set at a fixed height, along the slant; its horizontal place stays the designer's, so dx still varies from letter to letter.
\\item \\textcolor{{moved}}{{level with}} ({count['LEVEL']} letters: Ů Ÿ Ẅ): the accent stands level with that of another capital; dx stays.
\\item \\textcolor{{moved}}{{dot resized, centred}} ({count['NESTED_DOT']} letters: Ṥ Ṧ ṥ ṧ): the second accent only.
\\item \\textcolor{{moved}}{{split}} ({count['split']} letters, all with two accents): the font does not use the designer's glyph but stacks the accents itself (\\texttt{{ccmp}}), so what is shown on the left is the font's stack, while the numbers still measure the designer's glyph.
\\end{{itemize}}

\\textbf{{Method.}} Each precomposed Latin letter (U+00C0--U+024F, U+1E00--U+1EFF, U+2C60--U+2C7F, U+A720--U+A7FF) is decomposed canonically, one level at a time, but an attached accent (horn, cedilla, ogonek) is never split off: Ữ is Ư + tilde, Ḉ is Ç + acute, as HarfBuzz composes them. The decomposition is shaped with HarfBuzz in the patched font, with a CGJ after the letter so that it is not recomposed: ccmp still gives the dotless i and j and the \\texttt{{.cap}} accents, and both mark lookups (the main one and the dot lookup) apply. Each shaped glyph's outline is then found in the precomposed glyph (contours matched by translation, within 1 unit; the other form of an accent, \\texttt{{.cap}} or not, where the precomposed glyph uses it). Where the letter is not an exact copy it is located by stage 9's ink fit (\\texttt{{fit\\_base}}); where the accent is not, it is taken as the contours wholly beyond the letter on its side. Both are marked $\\approx$: less exact, and an accent drawn differently from the combining one (scaled, redrawn) shows its drawing difference too.

\\textbf{{Reading the tables.}} Each style shows the precomposed glyph (left) and the composed letter + CGJ + accent (right). \\textbf{{dx, dy = composed $-$ precomposed}}: how far the precomposed accent would move to match the patch, one pair per side with an accent, in decomposition order. dx is at the middle of the accent's outline box, across the slant in the italics; dy is at its inner edge (bottom above, top below), so +dy above is a looser gap and +dy below a tighter one. \\textcolor{{dim}}{{?}}: an accent that could not be matched (listed near the end); ---: nothing compared in that style. Under each code point: the letter and its accents.
"""
    body = [head, intro]

    body.append(f"\\newpage\\section{{Patterns: accents that differ alike}}\n"
                f"Per style, accent and case, over the exact measurements (no $\\approx$) of the letters with one accent per side: how many reach {THRESHOLD} units, the median and the range (lowest to highest) of dx and dy over all of them, and the letters that reach {THRESHOLD}. Read the two together. A large median with a narrow range means the difference is the rule, not the letter: the patch moved the accent or the letter's anchor for every letter, and redrawing them is one decision. So it was with the dot below, until its height was set on 2026-12-27. With a wide range the letters differ one by one, whatever the median. So it is with dx in most groups. A group is listed only if at least 3 of its letters, and a quarter of them, reach {THRESHOLD}: fewer are single letters, to be found in the next section, not a pattern. Lowercase f, ſ and t are not counted in the groups with an accent above, because the hook of f and ſ and the short stem of t give the accent a place of its own (ḟ ẛ ṫ were the extremes of the dot above in the italics); they are in the last column.\n\n")
    body.append(_patterns(results, letters))

    body.append(f"\n\\newpage\\section{{Letters with one accent per side ({len(flat)}), by largest delta}}\n"
                f"Every letter that has at most one accent above and one below. The {over} letters at the top reach {THRESHOLD} units in some style; the rest follow, down to 0.\n\n")
    body.append(_tex_table(_tex_rows(flat, letters)))
    body.append(_fine_section())

    body.append(f"\n\\newpage\\section{{Stacks: two accents on one side ({len(stacked)})}}\n"
                "Not ranked with the rest: only the first accent is compared (dx, dy), since the second is placed on the first by the patch's mark-to-mark rule (stage 9d), one distance for every letter, not by an anchor of the letter. In gray, the precomposed glyph's gap from the first accent to the second (negative: they overlap in height, the second beside the first) and the second accent's horizontal offset from the first. "
                "\\textcolor{dim}{D}: the designer's own composition, not reconstructible by anchoring (\\texttt{data/precomposed\\_designer\\_stacks.py}, chosen by eye 2026-12-18); "
                "\\textcolor{dim}{beside}: not in that list, but the second accent is beside the first in some style, like those. Ordered D, beside, the rest, each by delta.\n\n")
    body.append(_tex_table(_tex_rows(stacked, letters, stacks=True)))

    if missing:
        body.append(f"\n\\newpage\\section{{Letters without an anchor ({len(missing)})}}\n"
                "The letter has no anchor for the accent's side in the patched font, so the composed accent is not placed and the comparison says nothing about the precomposed glyph. A gap in the anchors, to fill.\n\n\\begin{itemize}\\itemsep0pt\n")
    for (base, side), per in sorted(missing.items()):
        uses = "; ".join(f"{STYLE_LABEL[s]}: {' '.join(sorted(cs))}" for s, cs in per.items())
        body.append(f"\\item {base} U+{ord(base):04X} {side}, used by {uses}\n")
    if missing:
        body.append("\\end{itemize}\n")

    body.append(f"\n\\newpage\\section{{Only attached accents ({len(attached)})}}\n"
                "A horn, cedilla or ogonek is part of the letter, not placed by the above or below anchor; not compared: "
                + " ".join(chr(cp) for cp in attached) + ".\n")

    body.append(f"\n\\section{{Not compared ({len(problems)} letter-styles)}}\n"
                "The letter or an accent is neither an exact copy in the precomposed glyph nor found by the fallbacks: mostly the first accent of a stack, drawn smaller or flatter than the combining mark (Ǖ Ǟ Ȫ \\ldots), or a letter redrawn beyond the fit.\n\n"
                "{\\small\\begin{longtable}{lll}\\toprule letter & style & what\\\\\\midrule\\endhead\n")
    for cp, s, problem in problems:
        body.append(f"{chr(cp)} U+{cp:04X} & {STYLE_LABEL[s]} & {_tex_escape(problem)}\\\\\n")
    body.append("\\bottomrule\\end{longtable}}\n")
    body.append("\n\\newpage\n" + _redraw_section(changes) + "\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    return flat, stacked, over


def write_report():
    letters = _letters()
    results, attached = collect()
    from .font_patching_accents import changes_from_released   # it imports this module
    flat, stacked, over = write_sheet(results, attached, letters, changes_from_released())
    print(f"{len(results)} letters compared: {len(flat)} with one accent per side "
          f"({over} reach {THRESHOLD}), {len(stacked)} stacks")
    print(f"wrote {TEX_PATH.relative_to(ROOT)}; PDF: cd tex && xelatex precomposed_redraw_sheet.tex (three runs)")
