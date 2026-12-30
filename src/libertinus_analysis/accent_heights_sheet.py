# accent_heights_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: three accents whose height differs between the precomposed letter and the same letter with the
combining mark. The test fonts are built by accent_proposal.build().

    comma below   one height, -54, for the drawn comma of ș ț Ș Ț ķ ļ ņ ŗ ḑ Ģ ... and for U+0326, in every style
    ȉ             its double grave level with the combining one, as on ȅ ȍ ȑ ȕ
    ḹ             its macron where the combining one stands on l
"""

import unicodedata

from data.precomposed_redraw import COMMA_BELOW

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

from .accent_proposal import BELOW, FONTS, PATCH, REST, Proposal, _comparison_paths, _sample, _signed, path
from .cap_anchors_sheet import CGJ, Letters, _head
from .config import TEX_DIR
from .kerning_sheet import patched
from .precomposed_redraw_report import ALL, SLOPE, STYLE_LABEL, STYLES

COMMA_TOP = -54
UNEVEN = "comma at uneven heights; level with the combining comma"
COMMA = {"regular": (-235, -97), "italic": (-255, -97), "semibold": (-235, -81), "semibold_italic": (-236, -86)}   # anchor of U+0326: 15 15 8 4 higher
GRAVES = {"regular": 482, "italic": 482, "semibold": 481, "semibold_italic": 482}
MACRON_ON_L = {"regular": 758, "italic": 783, "semibold": 775, "semibold_italic": 781}
PROPOSAL = Proposal(
    "accentheight", "accent_heights_test_sheet", "run_accent_heights_sheet", "", [], (),
    marks={style: {"\u0326": {BELOW: xy}} for style, xy in COMMA.items()},
    top=[(COMMA_BELOW, ALL, COMMA_TOP, UNEVEN)],
    foot=[("ȉ", (style,), y, "double grave 27 higher than on ȅ ȍ") for style, y in GRAVES.items()]
    + [("ḹ", (style,), y, "macron off the combining one's height over l") for style, y in MACRON_ON_L.items()],
)
INTRO = r"""\section*{Heights: the comma below, ȉ, ḹ (proposal, 2026-12-30)}
\textbf{Recommended:}\begin{enumerate}\itemsep0pt
\item \textbf{Comma below:} its top at $-54$ in every style, drawn and combining (U+0326): the middle of the comparison fonts, each of which has one height for all. Now the drawn ones are at $-41$ in regular and vary from $-20$ to $-62$ in the other styles, and the combining one is at $-58$ to $-69$. All letters with this comma go together: """ + " ".join(COMMA_BELOW) + r""". Their small capitals are not changed.
\item \textbf{ȉ:} its double grave 27 lower, level with that of ȅ ȍ ȑ ȕ, as in the comparison fonts.
\item \textbf{ḹ:} its macron where the combining macron stands on l: 22 to 27 higher, in italic 5 lower.
\end{enumerate}
\textbf{Not in the patch.} The test fonts are the whole patch with these changes added.
"""


class Heights(Letters):
    def contours(self, char):
        """The boxes of the letter's contours, per 1000."""
        if ord(char) not in self.cmap:
            return None
        recording, boxes, contour = DecomposingRecordingPen(self.glyphset), [], []
        self.glyphset[self.cmap[ord(char)]].draw(recording)
        for op, args in recording.value:
            contour.append((op, args))
            if op == "closePath":
                pen = BoundsPen(None)
                for name, points in contour:
                    getattr(pen, name)(*points)
                boxes.append([v * self.scale for v in pen.bounds])
                contour = []
        return boxes

    def top_below(self, char):
        boxes = self.contours(char)
        return boxes and round(max(b[3] for b in boxes if b[3] < -10))

    def foot_above(self, char, base):
        """The foot of the accent from the top of the letter."""
        boxes = self.contours(char)
        if not boxes:
            return None
        top = max(b[3] for b in self.contours(base))
        return round(min(b[1] for b in boxes if b[1] > top - 15) - top)


def _table(fonts, text, number, composed=""):
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l" * 4 + r"@{}}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for label, family in ((r"\textbf{Proposed}", REST), ("Now", PATCH), *FONTS):
        cells = []
        for style in STYLES:
            m = fonts[style][label]
            shown = "".join(c for c in text if ord(c) in m.cmap) + (composed if family in (REST, PATCH) else "")
            cells.append(rf"\shortstack[l]{{{_sample(family, style, shown, 25) if family else ''}\\{{\footnotesize {number(m)}}}}}")
        out.append(f"{label} & " + " & ".join(cells) + r"\\[3pt]")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par"]) + "\n"


def write_heights_sheet():
    p = PROPOSAL
    fonts = {style: {"Now": Heights(patched(style), SLOPE[style]), r"\textbf{Proposed}": Heights(path(p, style), SLOPE[style]),
                     **{name: Heights(f"fonts/{_comparison_paths(name)[i]}", SLOPE[style]) for name, _ in FONTS}} for i, style in enumerate(STYLES)}

    def commas(m):
        ours = m in [fonts[s][label] for s in STYLES for label in ("Now", r"\textbf{Proposed}")]
        tops = [t for t in (m.top_below(c) for c in (COMMA_BELOW if ours else "șțȘȚ")) if t]
        return _signed(tops[0]) if len(set(tops)) == 1 else f"{_signed(min(tops))} to {_signed(max(tops))}"

    def gaps(*pairs):
        return lambda m: ", ".join(f"{char} {_signed(v)}" for char, base in pairs if (v := m.foot_above(char, base)) is not None) or "--"

    combining = r"\,".join(rf'{b}\cgj \char"0326\relax' for b in "seo")
    bar = r"\,\textbar\,"
    body = [_head((r"\Rest", p.name)), INTRO,
            r"\newpage\section*{1. The comma below}" "\n" "The number is the comma's top, per 1000: in our fonts on every letter with this comma, in the others on ș ț Ș Ț (some draw a cedilla on the rest). After the bar: the combining comma on s e o. Brill in the numbers only.\n\n",
            _table(fonts, "șțȘȚļņĢ", commas, bar + combining),
            r"\newpage\section*{2. ȉ}" "\n" "The gap between the letter and the accent's foot (for ȉ from the dotless ı). After the bar: i with the combining double grave.\n\n",
            _table(fonts, "ȉȅȍȕ", gaps(("ȉ", "ı"), ("ȅ", "e"), ("ȍ", "o")), bar + r'i\cgj \char"030F\relax'),
            r"\newpage\section*{3. ḹ}" "\n" "The gap between the letter and the accent's foot. After the bar: l with the combining macron.\n\n",
            _table(fonts, "ḹḡē", gaps(("ḹ", "l"), ("ḡ", "x")), bar + r'l\cgj \char"0304\relax'), "\\end{document}\n"]
    (TEX_DIR / f"{p.tex}.tex").write_text(unicodedata.normalize("NFC", "".join(body)), encoding="utf-8")
    print(f"wrote {p.tex}.tex")
