# mark_zones.py
"""
Mark outline zones: two TikZ figures per style, overlaying the outlines of
marks on a solid base, each mark placed on the base's anchor for its class, so
that it sits where the shaper puts it. One has the above and below marks on o,
the other the capital alternates (grave.cap, ...) on O. Read from the patched
fonts.

The grid is in font units of the base. The common marks (MARK_COMMON) are black
outlines; the others are gray with a light fill, so that the fill builds up
into the zone and the common outlines stay legible on it.
"""

import math

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

from data.ipa.ipa_unicode import MARK_ABOVE, MARK_BELOW, MARK_COMMON
from .config import TEX_INPUT_DIR
from .font_context import FONTS, extract_mark_attachment_data
from .font_patching_capmarks import CAP_MARKS
from .fontmetrics_helpers import SHIFT_K

STYLE_KEYS = ["regular", "italic", "semibold", "semibold_italic"]

ABOVE = 0
BELOW = 2

BASE = "o"
CAP_BASE = "O"

# 3 x the 0.075 of the anchor model figures.
SCALE = 0.225

GRID = 100
LABEL_EVERY = 200
Y_RANGE = (-300, 800)
CAP_Y_RANGE = (-100, 900)

# The sides of the figure are at multiples of this. The O is wide, so its figures
# are cut closer to fit four in a row.
X_SNAP = 100
CAP_X_SNAP = 50


def _number(value):
    return f"{round(value, 1):g}"


def _point(point, dx, dy):
    return f"({_number(point[0] + dx)},{_number(point[1] + dy)})"


def _outline(glyphset, glyph_name, dx=0, dy=0):
    """A TikZ path for the glyph's outline, moved by (dx, dy)."""
    pen = RecordingPen()
    glyphset[glyph_name].draw(pen)
    path = []
    for operator, operands in pen.value:
        if operator == "moveTo":
            path.append(_point(operands[0], dx, dy))
        elif operator == "lineTo":
            path.append("-- " + _point(operands[0], dx, dy))
        elif operator == "curveTo":
            a, b, c = (_point(p, dx, dy) for p in operands)
            path.append(f".. controls {a} and {b} .. {c}")
        elif operator == "closePath":
            path.append("-- cycle")
    return " ".join(path)


def _placed_marks(anchors, base, marks, anchor_class):
    """
    (glyph name, dx, dy, codepoint) for each mark of the class: the move that
    puts the mark's anchor on the base's anchor. marks: {codepoint: glyph name}.
    """
    base_anchor = anchors[base][anchor_class]
    placed = []
    for codepoint, glyph_name in marks.items():
        mark_anchor = anchors.get(glyph_name, {}).get(anchor_class)
        if mark_anchor is None:
            continue
        placed.append((glyph_name,
                       base_anchor.XCoordinate - mark_anchor.XCoordinate,
                       base_anchor.YCoordinate - mark_anchor.YCoordinate,
                       codepoint))
    return placed


def _x_range(glyphset, base, marks, snap):
    xs = []
    for glyph_name, dx, _, _ in marks + [(base, 0, 0, None)]:
        pen = RecordingPen()
        glyphset[glyph_name].draw(pen)
        xs += [p[0] + dx for _, operands in pen.value for p in operands]
    return math.floor(min(xs) / snap) * snap, math.ceil(max(xs) / snap) * snap


def _load(style_key):
    """The style's patched font, its mark-to-base anchors and its cmap."""
    info = FONTS[f"{style_key}_patch"]
    ttfont = TTFont(info["path"])
    anchors, _ = extract_mark_attachment_data(ttfont, info["lookup_index"])
    return ttfont, anchors, ttfont.getBestCmap()


def mark_zone_figure(style_key):
    """A tikzpicture for the style: above and below marks on o."""
    ttfont, anchors, cmap = _load(style_key)
    marks = []
    for codepoints, anchor_class in ((MARK_ABOVE, ABOVE), (MARK_BELOW, BELOW)):
        glyph_names = {codepoint: cmap.get(codepoint) for codepoint in codepoints}
        marks += _placed_marks(anchors, BASE, glyph_names, anchor_class)
    return _figure(ttfont, anchors, BASE, marks, (ABOVE, BELOW), Y_RANGE, X_SNAP,
                   style_key), len(marks)


def cap_mark_zone_figure(style_key):
    """A tikzpicture for the style: capital alternates of the above marks on O."""
    ttfont, anchors, _ = _load(style_key)
    marks = _placed_marks(anchors, CAP_BASE, CAP_MARKS, ABOVE)
    return _figure(ttfont, anchors, CAP_BASE, marks, (ABOVE,), CAP_Y_RANGE,
                   CAP_X_SNAP, style_key), len(marks)


def _figure(ttfont, anchors, base, marks, anchor_classes, y_range, x_snap, style_key):
    glyphset = ttfont.getGlyphSet()
    x_min, x_max = _x_range(glyphset, base, marks, x_snap)
    y_min, y_max = y_range

    lines = [f"\\begin{{tikzpicture}}[x=1pt,y=1pt,scale={SCALE}]"]

    lines.append(f"\\draw[black!12,line width=0.1pt,step={GRID}] "
                 f"({x_min},{y_min}) grid ({x_max},{y_max});")
    for y in range(y_min, y_max + 1, GRID):
        if y % LABEL_EVERY == 0:
            lines.append(f"\\node[left,font=\\tiny,inner sep=1pt] at ({x_min},{y}) {{{y}}};")
    for x in range(math.ceil(x_min / GRID) * GRID, x_max + 1, GRID):
        if x % LABEL_EVERY == 0:
            lines.append(f"\\node[below,font=\\tiny,inner sep=1pt] at ({x},{y_min}) {{{x}}};")

    lines.append(f"\\fill[black!28,even odd rule] {_outline(glyphset, base)};")

    common_last = sorted(marks, key=lambda mark: mark[3] in MARK_COMMON)
    for glyph_name, dx, dy, codepoint in common_last:
        command = ("\\draw[black,line width=0.25pt]" if codepoint in MARK_COMMON else
                   "\\filldraw[draw=black!35,line width=0.1pt,fill=black,fill opacity=0.03,"
                   "draw opacity=1,even odd rule]")
        lines.append(f"{command} {_outline(glyphset, glyph_name, dx, dy)};")

    # The blue dot is where the marks are centred. In semibold italic that is the
    # anchor plus K (anchor X = centre - K, in the base and the marks alike); the
    # anchor itself is then the light blue dot.
    for anchor_class in anchor_classes:
        anchor = anchors[base][anchor_class]
        k = SHIFT_K.get(style_key, {}).get(str(anchor_class), 0)
        if k:
            lines.append(f"\\fill[blue!35] ({anchor.XCoordinate},{anchor.YCoordinate}) circle (7);")
        lines.append(f"\\fill[blue] ({anchor.XCoordinate + k},{anchor.YCoordinate}) circle (7);")

    lines.append("\\end{tikzpicture}")
    return "\n".join(lines) + "\n"


def write_mark_zone_figures():
    """Write tex/input/mark_zones_{style}.tex and mark_zones_cap_{style}.tex for every style."""
    for prefix, figure_function in (("mark_zones", mark_zone_figure),
                                    ("mark_zones_cap", cap_mark_zone_figure)):
        for style_key in STYLE_KEYS:
            figure, count = figure_function(style_key)
            path = TEX_INPUT_DIR / f"{prefix}_{style_key}.tex"
            path.write_text(figure, encoding="utf-8")
            print(f"{path.name}: {count} marks")
