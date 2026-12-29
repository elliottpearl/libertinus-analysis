"""
Stage 9a (2026-12-24): above anchors on precomposed letters that already
carry one above mark (č, ä, Ẽ), for a second mark (č̓).

The shaper composes c + caron into č before positioning, so the second mark
attaches to č by mark-to-base and needs an above anchor on č. The original
italic and semibold lack nearly all of these; semibold italic has about forty,
most with regular's X, which leaves the second mark upright over a slanted
letter. The rule replaces the designer's anchors too.

    Y  CLEARANCE above the glyph's top: the designer's median on the lowercase
       letters that have such an anchor (166-173 in every style). Capitals:
       CAPITAL_CLEARANCE, for a second mark in its flatter capital form, which
       ccmp gives it after the letters of @accented_capitals (all but the hook
       above; data/fea/{style}/ccmp.fea), and which hangs lower from its anchor.
    X  the axis of the accent drawn on the letter, carried up along the style's
       slant: the drawn accent is matched with the style's own mark (ordinary
       or capital form), whose mark anchor, moved with it, is where the letter
       would attach that mark. So the second mark sits over the first as both
       would sit over one letter. In semibold italic the mark anchors contain K.
       Where the drawn accent is not the style's mark (ĩ ī ĭ ȋ Å, and italic Ḉ:
       MATCH_TOLERANCE), X is the base letter's own above anchor, moved with the
       base (fit_base) and carried up the same way. Until later on 2026-12-24
       that was the rule for every letter, but the designer's accents are often
       off the base's anchor (Ẽ 34-45, semibold italic É 87), and the second
       mark then looked displaced (Ẽ + grave).

Lowercase letters with an ascender (2026-12-27; ascender_letters) follow the rule
of the capitals: ĥ ĺ ǩ ȟ ḧ ḱ ḹ ḟ ẛ, whose accent stands above the ascender. The dot
of ḃ ḋ ḣ stands beside it, so there X is the plain letter's (DOT_BESIDE). ṫ ẗ are
in the lowercase list: t has no full ascender.
Left out: the apostrophe carons ď ľ ť Ľ, which take no second above mark in Czech
or Slovak, and the letters with two above marks. Test sheet: tex/stacking_anchors_sheet.pdf.
Where Unicode has the letter with both marks (ǖ ȭ ṓ), the shaper uses that
glyph, and ccmp splits most of them again (ccmp_split_capitals, ccmp_split_lowercase),
so that they stack by this rule; in the others (ǘ ǜ ǚ ḯ ǻ ṥ ṧ, Vietnamese) the
designer's spacing stands.

Below (2026-12-28; below_letters, set_stacking_below): letters with one mark below,
or a cedilla or ogonek, get a below anchor for a second mark below (ḏ̣ ǫ̱ ç̣).

    Y  BELOW_CLEARANCE under the glyph's lowest point, so under the ogonek or
       cedilla too, as in Gentium Plus, Noto Serif and Brill.
    X  the axis of the mark drawn on the letter, found as above; under a cedilla
       or ogonek, or a mark that is another drawing, the plain letter's below
       anchor. Carried down along the slant.

ģ, whose comma stands above, is left to stage 9.
"""

import math
import unicodedata

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen

from .font_patching_inherit import (
    ensure_base_record_for_glyph, find_mark_to_base_subtables, fit_base,
    get_anchor_from_baserec, get_base_record_for_glyph, set_anchor_in_baserec,
)

CLEARANCE = 170
CAPITAL_CLEARANCE = 190
BELOW_CLEARANCE = 100  # 110 would repeat the distance to a letter; two marks stand a little closer, as above
ABOVE, BELOW = 0, 2
MIN_FIT = 0.8
# Largest difference (width + height) between a drawn accent and the style's mark.
MATCH_TOLERANCE = 25
CAP_FORMS = {
    0x0300: "grave.cap", 0x0301: "acute.cap", 0x0302: "circumflex.cap", 0x0303: "tildecomb.cap", 0x0306: "breve.cap",
    0x0307: "dotaccent.cap", 0x0308: "dieresis.cap", 0x0309: "hookabovecomb.cap", 0x030B: "hungarumlaut.cap",
    0x030C: "caron.cap", 0x030F: "uni030F.cap", 0x0311: "breveinvertedcmb.cap",
}
ASCENDERS = set("bdfhklþßſ")  # not t, which has no full ascender
APOSTROPHE_CARONS = set("ďľťĽ")
DOT_BESIDE = set("ḃḋḣ")  # the dot stands beside the ascender, at the height of ȧ's
DOTLESS = {"i": "ı", "j": "ȷ"}
SLOPE = {"regular": 0.0, "semibold": 0.0, "italic": math.tan(math.radians(12)), "semibold_italic": math.tan(math.radians(11.5))}


def precomposed_with_one_above(cmap):
    """[(letter, its base letter)]: Latin letters with exactly one above mark, not the horn letters."""
    result = []
    for cp in [*range(0xC0, 0x250), *range(0x1E00, 0x1F00)]:
        parts = unicodedata.normalize("NFD", chr(cp))
        above = [m for m in parts[1:] if unicodedata.combining(m) == 230]
        if cp in cmap and len(above) == 1 and "\u031b" not in parts:
            result.append((chr(cp), DOTLESS.get(parts[0], parts[0])))
    return result


def lowercase_letters(cmap):
    return [(l, b) for l, b in precomposed_with_one_above(cmap) if l.islower() and b not in ASCENDERS and l not in APOSTROPHE_CARONS]


def ascender_letters(cmap):
    """Lowercase letters with an ascender. The ccmp class @accented_ascenders lists the same letters."""
    return [(l, b) for l, b in precomposed_with_one_above(cmap) if l.islower() and b in ASCENDERS and l not in APOSTROPHE_CARONS]


def capital_letters(cmap):
    """Not Ľ, whose caron is an apostrophe beside the letter. The ccmp class @accented_capitals lists the same letters."""
    return [(l, b) for l, b in precomposed_with_one_above(cmap) if l.isupper() and l not in APOSTROPHE_CARONS]


def below_letters(cmap):
    """[(letter, its base letter)]: Latin letters with exactly one mark below, cedilla or ogonek, whatever is above; not ģ."""
    result = []
    for cp in [*range(0xC0, 0x250), *range(0x1E00, 0x1F00)]:
        parts = unicodedata.normalize("NFD", chr(cp))
        if cp in cmap and chr(cp) != "ģ" and sum(unicodedata.combining(m) in (202, 220) for m in parts[1:]) == 1:
            result.append((chr(cp), DOTLESS.get(parts[0], parts[0])))
    return result


def _contour_bounds(glyphs, name):
    pen, contours = DecomposingRecordingPen(glyphs), []
    glyphs[name].draw(pen)
    for operator, operands in pen.value:
        if operator == "moveTo":
            contours.append(RecordingPen())
        getattr(contours[-1], operator)(*operands)
    bounds = []
    for contour in contours:
        pen = BoundsPen(None)
        contour.replay(pen)
        bounds.append(pen.bounds)
    return bounds


def _union(bounds):
    return min(b[0] for b in bounds), min(b[1] for b in bounds), max(b[2] for b in bounds), max(b[3] for b in bounds)


def drawn_accent_anchor(cmap, glyphs, mark_anchors, letter, ccc=230):
    """
    (mark, (x, y)): the style's mark that the accent drawn on the letter is,
    and the base anchor at which that mark would lie on it; None if it is
    not the same drawing. ccc=220: the mark drawn below.
    """
    accent = next((ord(m) for m in unicodedata.normalize("NFD", letter)[1:] if unicodedata.combining(m) == ccc), None)
    if accent is None:      # a cedilla or ogonek
        return None
    side = 1 if ccc == 230 else -1
    contours = sorted(_contour_bounds(glyphs, cmap[ord(letter)]), key=lambda b: -side * (b[1] + b[3]))
    best = None
    for mark in (cmap.get(accent), CAP_FORMS.get(accent)):
        if mark not in mark_anchors:
            continue
        parts = _contour_bounds(glyphs, mark)
        m, d = _union(parts), _union(contours[:len(parts)])
        difference = abs((d[2] - d[0]) - (m[2] - m[0])) + abs((d[3] - d[1]) - (m[3] - m[1]))
        if difference <= MATCH_TOLERANCE and (best is None or difference < best[0]):
            x, y = mark_anchors[mark]
            best = (difference, mark, (x + (d[0] + d[2] - m[0] - m[2]) / 2, y + (d[1] + d[3] - m[1] - m[3]) / 2))
    return best and best[1:]


def set_stacking_anchors(ttfont, font_key, lookup_index, letters, clearance, touched=None, use_accent=True):
    """
    Set the above anchor of each (letter, base). Returns [(letter, glyph, old, new, note)].
    use_accent=False takes X from the base letter everywhere (the first version of the rule, for the test sheet).
    """
    cmap, glyphs = ttfont.getBestCmap(), ttfont.getGlyphSet()
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if cmap[0x0301] in s.MarkCoverage.glyphs)
    mark_anchors = {glyph: (record.MarkAnchor.XCoordinate, record.MarkAnchor.YCoordinate)
                    for glyph, record in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if record.Class == ABOVE}
    report = []
    for letter, base in letters:
        glyph, base_glyph = cmap[ord(letter)], cmap[ord(base)]
        found = drawn_accent_anchor(cmap, glyphs, mark_anchors, letter) if use_accent and letter not in DOT_BESIDE else None
        if found:
            mark, xy = found
            note = f"on the axis of its {mark}"
        else:
            record, _ = get_base_record_for_glyph(sub, base_glyph)
            xy = get_anchor_from_baserec(record, ABOVE) if record is not None else None
            if xy is None:
                report.append((letter, glyph, None, None, f"base '{base_glyph}' has no above anchor; SKIPPED"))
                continue
            # The accent is on the above side, so the base is fitted on the below side.
            dx, match, _ = fit_base(ttfont, font_key, glyph, base_glyph, BELOW, xy)
            if match < MIN_FIT:
                report.append((letter, glyph, None, None, f"base '{base_glyph}' fits {match:.0%}; SKIPPED"))
                continue
            note = f"from '{base_glyph}' {xy}, shift {dx:+d}, fit {match:.0%}"
            xy = (xy[0] + dx, xy[1])
        y = round(_union(_contour_bounds(glyphs, glyph))[3]) + clearance
        x = round(xy[0] + (y - xy[1]) * SLOPE[font_key])
        new, _ = ensure_base_record_for_glyph(sub, glyph)
        old = get_anchor_from_baserec(new, ABOVE)
        set_anchor_in_baserec(new, ABOVE, x, y)
        if touched is not None:
            touched.add((glyph, ABOVE))
        report.append((letter, glyph, old, (x, y), note))
    return report


def set_stacking_below(ttfont, font_key, lookup_index, letters, clearance=BELOW_CLEARANCE, touched=None):
    """Set the below anchor of each (letter, base). Returns [(letter, glyph, old, new, note)]."""
    cmap, glyphs = ttfont.getBestCmap(), ttfont.getGlyphSet()
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if cmap[0x0323] in s.MarkCoverage.glyphs)
    mark_anchors = {glyph: (record.MarkAnchor.XCoordinate, record.MarkAnchor.YCoordinate)
                    for glyph, record in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if record.Class == BELOW}
    report = []
    for letter, base in letters:
        glyph, base_glyph = cmap[ord(letter)], cmap[ord(base)]
        found = drawn_accent_anchor(cmap, glyphs, mark_anchors, letter, ccc=220)
        if found:
            mark, xy = found
            note = f"on the axis of its {mark}"
        else:
            record, _ = get_base_record_for_glyph(sub, base_glyph)
            xy = get_anchor_from_baserec(record, BELOW) if record is not None else None
            if xy is None:
                report.append((letter, glyph, None, None, f"base '{base_glyph}' has no below anchor; SKIPPED"))
                continue
            # The mark is on the below side, so the base is fitted on the above side.
            dx, match, _ = fit_base(ttfont, font_key, glyph, base_glyph, ABOVE, xy)
            if match < MIN_FIT:
                dx = 0
            note = f"from '{base_glyph}' {xy}, shift {dx:+d}, fit {match:.0%}"
            xy = (xy[0] + dx, xy[1])
        y = round(_union(_contour_bounds(glyphs, glyph))[1]) - clearance
        x = round(xy[0] + (y - xy[1]) * SLOPE[font_key])
        new, _ = ensure_base_record_for_glyph(sub, glyph)
        old = get_anchor_from_baserec(new, BELOW)
        set_anchor_in_baserec(new, BELOW, x, y)
        if touched is not None:
            touched.add((glyph, BELOW))
        report.append((letter, glyph, old, (x, y), note))
    return report


def patch_stacking_anchors(ttfont, font_key, lookup_index, touched=None):
    """Stage 9a. Returns report lines."""
    cmap = ttfont.getBestCmap()
    report = set_stacking_anchors(ttfont, font_key, lookup_index, lowercase_letters(cmap), CLEARANCE, touched)
    report += set_stacking_anchors(ttfont, font_key, lookup_index, ascender_letters(cmap) + capital_letters(cmap), CAPITAL_CLEARANCE, touched)
    report += set_stacking_below(ttfont, font_key, lookup_index, below_letters(cmap), touched=touched)
    return [f"stacking: {letter} {glyph} {old or 'none'} -> {new} {note}" for letter, glyph, old, new, note in report]
