#!/usr/bin/env python3
"""
Vowels with a mark below and a mark above: how far each mark is from its place on the same vowel with that mark alone.

    .venv/bin/python run_measure_two_marks.py        (from the repo root, after run_patch_font.py; a few seconds)

18 vowels x 7 below marks x 10 above marks, shaped with HarfBuzz as plain Unicode in the original and patched fonts. The distance is
the larger of the sideways and the vertical shift of the mark's middle, from the letter's left edge, per 1000. A mark that is not clear of the
letter (its outline not wholly above or below it) cannot be measured. Prints the figures of the report's section
"Vowels with a mark below and a mark above"; writes nothing.
"""
from concurrent.futures import ProcessPoolExecutor

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from libertinus_analysis.font_context import FONTS
from libertinus_analysis.font_patching_accents import _contour_bounds
from libertinus_analysis.font_patching_dotoutlines import _contours

VOWELS = "AEIOUƐƆƏaeiouɛɔəɪʊ"
BELOW = "\u0330\u0323\u0325\u0324\u0331\u032d\u0329"
ABOVE = "\u0301\u0300\u0302\u0303\u0304\u0306\u0308\u030b\u030c\u030f"
STYLES = ("regular", "italic", "semibold", "semibold_italic")
LIMITS = (20, 40)
CLEAR = 12


def _box(boxes):
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


class Font:
    def __init__(self, path):
        self.glyphs = TTFont(path).getGlyphSet()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self.cache = {}

    def boxes(self, text):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(self.hb, buffer)
        x, out = 0, []
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
            name = self.hb.glyph_to_string(info.codepoint)
            if name not in self.cache:
                self.cache[name] = [_contour_bounds([c]) for c in _contours(self.glyphs, name)]
            dx, dy = x + pos.x_offset, pos.y_offset
            out += [(a + dx, b + dy, c + dx, d + dy) for a, b, c, d in self.cache[name]]
            x += pos.x_advance
        return out

    def marks(self, vowel, text):
        """{side: middle of the marks on it, from the letter's left edge}"""
        _, bottom, _, top = _box(self.boxes("ı" if vowel == "i" else vowel))
        sides, letter = {"above": [], "below": []}, []
        for b in self.boxes(text):
            (sides["above"] if b[1] > top - CLEAR else sides["below"] if b[3] < bottom + CLEAR else letter).append(b)
        left = _box(letter)[0]
        found = {}
        for side, boxes in sides.items():
            if boxes:
                b = _box(boxes)
                found[side] = ((b[0] + b[2]) / 2 - left, (b[1] + b[3]) / 2)
        return found


def measure(key):
    font, shifts, unmeasured = Font(FONTS[key]["path"]), [], 0
    for vowel in VOWELS:
        for below in BELOW:
            for above in ABOVE:
                both, alone = font.marks(vowel, vowel + below + above), {**font.marks(vowel, vowel + below), **font.marks(vowel, vowel + above)}
                if len(both) < 2 or len(alone) < 2:
                    unmeasured += 1
                    continue
                each = {side: tuple(a - b for a, b in zip(both[side], alone[side])) for side in both}
                shifts.append((max(abs(v) for d in each.values() for v in d), vowel + below + above, each))
    return key, sorted(shifts, key=lambda s: -s[0]), unmeasured


if __name__ == "__main__":
    print(len(VOWELS) * len(BELOW) * len(ABOVE), "combinations per style")
    with ProcessPoolExecutor(4) as pool:
        for key, shifts, unmeasured in pool.map(measure, [s + end for end in ("", "_patch") for s in STYLES]):
            counts = ", ".join(f"{sum(s[0] > limit for s in shifts)} over {limit}" for limit in LIMITS)
            print(f"{key:22} {counts}; {unmeasured} not measured; largest:",
                  "  ".join(f"{text} " + " ".join(f"{side} {dx:+.0f},{dy:+.0f}" for side, (dx, dy) in each.items()) for _, text, each in shifts[:4]))
