# curated_part3_sheet.py
"""
Section 1 approved 2027-01-01, except D above (see anchor_rules_sheet.py), and in the patch; a record. Run again, it would compare
the patch with itself.

Test sheet: the 74 base anchors still curated after part 2 (curated_part2_sheet.py, its part C), each with the reason
for its place, what the rules would give, what the patch would do without it, the comparison fonts, and how often LangSci's
books put a mark there (data/letter_mark_counts.tsv, run_count_letter_marks.py). Proposes rules for 37 of them, and anchors
for ȿ, which has its glyph in every style but an anchor only in regular.

Measure: as in curated_check_sheet.py (the macron's middle from the middle of the letter's ink, across the slant, per 1000).

fonts/*-curatedpart3.otf, test fonts: copies of the patched fonts with the proposed anchors (the letters' own only). Brill is
measured in memory, never drawn. .cache/curatedpart3.json: the anchors of a patch run without the curated base anchors.
"""

import contextlib
import csv
import importlib
import io
import json
import tempfile
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from statistics import median

from fontTools.ttLib import TTFont

from .cap_anchors_sheet import COMPARISON, _comparison_paths, _head
from .config import TEX_DIR
from .curated_check_sheet import ALL, B, BI, I, ITALICS, R, ROMAN, SIDE, _lined, _off, _ours, _range, _read, _signed
from .curated_part2_sheet import Part2Rules
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_anchors import load_human_anchors
from .font_patching_derivedanchors import outline_shift, tail_anchor
from .font_patching_inherit import (
    ensure_base_record_for_glyph, find_mark_to_base_subtables, fit_base, get_anchor_from_baserec, get_base_record_for_glyph,
    intervals, set_anchor_in_baserec,
)
from .font_patching_letterrules import _bounds, _upright_box, glyph_segments
from .font_patching_roundedletters import _path, _rect, ink_centroid
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLES

NAME = "curatedpart3"
TEX_PATH = TEX_DIR / "curated_part3_test_sheet.tex"
WITHOUT = Path(".cache/curatedpart3.json")
COUNTS = "data/letter_mark_counts.tsv"
BOOKS = 330


def path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-{NAME}.otf"


# ------------------------------------------------------------
# The rules: each takes (letter, class, y) and returns the anchor's X
# ------------------------------------------------------------
class Part3Rules(Part2Rules):
    def _part(self, char, low, high):
        """The middle of the ink's box between two shares of the letter's height, across the slant."""
        glyph = self.cmap[ord(char)]
        _, y0, _, y1 = _bounds(self.glyphs, glyph)
        h = y1 - y0
        return sum(_upright_box(glyph_segments(self.glyphs, glyph), self.slope, y0 + low * h, y0 + high * h - 1)) / 2

    def top(self, char, cls, y):
        return self._carried(self._part(char, .75, 1), cls, y)

    def rounded(self, char, cls, y):
        return self._from_7c(ink_centroid(self.font, self.style, self.cmap[ord(char)]), cls, y)

    def axes(self, char, cls, y):
        """Letters of two strokes: the line halfway between the axes of the strokes, followed to the letter's top or
        foot, where the mark is. Fitted where a height crosses exactly two strokes, off the ends (serifs, apex), for U above its bowl."""
        glyph = self.cmap[ord(char)]
        segs, (_, low, _, high) = glyph_segments(self.glyphs, glyph), _bounds(self.glyphs, glyph)
        first, last = (.45, .90) if char == "U" else (.12, .88)
        rows = []
        for percent in range(round(first * 100), round(last * 100)):
            at = low + (high - low) * percent / 100 + .3
            strokes = intervals(segs, self.slope, at)
            if len(strokes) == 2 and max(b - a for a, b in strokes) < .45 * (high - low):
                rows.append((at, (sum(strokes[0]) + sum(strokes[1])) / 4))
        middle_y, middle_x = (sum(v) / len(rows) for v in zip(*rows))
        lean = sum((a - middle_y) * (x - middle_x) for a, x in rows) / sum((a - middle_y) ** 2 for a, _ in rows)
        return self._carried(middle_x + lean * ((high if cls == 0 else low) - middle_y), cls, y)

    def upper(self, char, cls, y):
        """The centroid of the ink of the letter's upper half."""
        from fontTools.pens.statisticsPen import StatisticsPen
        from pathops import PathOp, op, simplify
        ink = _path(self.glyphs, self.cmap[ord(char)], (1, 0, -self.slope, 1, 0, 0))
        _, low, _, high = ink.bounds
        pen = StatisticsPen()
        simplify(op(ink, _rect(-9999, 9999, (low + high) / 2, high), PathOp.INTERSECTION)).draw(pen)
        return self._carried(pen.meanX, cls, y)

    def _from_base(self, base, shift):
        def rule(char, cls, y):
            xy = self.anchor(base, cls)
            return round(xy[0] + shift(self.cmap[ord(char)], self.cmap[ord(base)], cls, xy) + (y - xy[1]) * self.slope)
        return rule

    def inherit(self, base):
        """Stage 8 by the fit of the strokes on the mark's side."""
        return self._from_base(base, lambda d, b, cls, xy: fit_base(self.font, self.style, d, b, cls, xy)[0])

    def borrow(self, base):
        """Stage 8 for letters with a height of their own (derived_y): X by the shift of the whole outline."""
        return self._from_base(base, lambda d, b, cls, xy: outline_shift(self.font, d, b)[0])

    def give(self, rule, char, cls, y):
        name, *arg = rule if isinstance(rule, tuple) else (rule,)
        method = getattr(self, name)
        return (method(*arg) if arg else method)(char, cls, y)


NAMES = {"candidate": "metric", "ink": "ink", "top": "top quarter", "rounded": "rounded", "upper": "upper half", "stems": "stems", "axes": "stroke axes",
         "outer_feet": "feet", "shared_stroke": "shared stroke"}


LONG = {"rounded": "rounded letter rule", "top": "top quarter rule (new)", "ink": "middle of the ink", "axes": "stroke axes rule (new)"}


def _proposal(key):
    """The heading's proposal: the rule and the styles that would take it."""
    proposal = C[key][1]
    if not proposal:
        return "keep by hand" + (" (not needed in practice)" if C[key][2] == UNUSED else "")
    rule, styles = proposal
    name = f"inherit from {rule[1]}" if isinstance(rule, tuple) else LONG[rule]
    return name + " in " + ("all styles" if len(styles) == 4 else ", ".join(STYLE_LABEL[s].lower() for s in STYLES if s in styles))


def _rule_name(rule):
    return rf"from {rule[1]}" if isinstance(rule, tuple) else NAMES[rule]


# ------------------------------------------------------------
# The letters
# ------------------------------------------------------------
# (letter, class): (rules to show, (proposed rule, styles) or None, verdict, why the curated place, what the rules say, notation)
RULE, STAY, UNUSED = "Hand to a rule", "Keep by hand", "Keep by hand; not needed in practice"
C = {
    ("a", 2): (("candidate", "rounded"), ("rounded", ROMAN), RULE,
        "Under the bowl. The tail sticks out at the right.",
        "The rounded letter rule, which already sets a above: the centre of gravity of the whole letter, tail included. It is 8 further right, still inside the comparison fonts' range. Upright styles only, because the letter changes shape: italic a has one storey, and there the rule would move the mark 3 and 10 right, away from most comparison fonts.",
        "Creaky, breathy and voiceless vowels, nasal or non-syllabic vowels; Vietnamese and Semitic ạ."),
    ("A", 0): (("candidate", "top"), ("top", ALL), RULE,
        "Over the middle of the apex. Regular's apex is cut at an angle, and its middle is right of the letter's.",
        "The middle of the top quarter is the same point, and within 3 of the present place in the other styles.",
        "Ä, Å, Á and so on, all ready-made letters; A with a tone mark also stands for `any low vowel'."),
    ("æ", 0): (("candidate", "top", "shared_stroke"), ("top", ALL), RULE,
        "Over the middle of the letter's top quarter, 8 right of the whole letter's middle, where regular's own anchor is.",
        "The top quarter is the definition, so the rule gives it exactly. The digraph rule (the stroke shared by a and e) would be 8 further left.",
        "Old English and Old Norse ǣ ǽ; nasal æ̃; tones on æ."),
    ("z", 0): (("candidate", "top"), ("top", ALL), RULE,
        "On the middle of the top stroke. In the italics the foot of z reaches further right, along the slant, than its top.",
        "The middle of the top quarter is 3 to 4 further left in the italics, and 1 to 6 right of the present place in the upright styles.",
        "ž, ź, ż: among the most frequent of all accented consonants."),
    ("D", 0): (("candidate", "top"), ("top", ALL), RULE,
        "Left of the middle, over the straight top edge of D. The bowl's right side is lower and rounds away.",
        "The middle of the top quarter is that edge: 0 to 3 from the curated place, and 5 from regular's own anchor.",
        "Ď and Ḋ in names; D̄, D́ rarely, as abbreviations."),
    ("H", 0): (("candidate", "top"), ("top", ALL), RULE,
        "Between the two stems. The designer's anchor was V's, 23 left of this.",
        "The middle of the top quarter is 2 further left, and within 1 of the present place in the other styles. The metric candidate is 13 right, because the advance lane of italic H is not centred on its ink.",
        "Ĥ (Esperanto), Ḥ Ḧ in names; H́ for a high tone that is itself accented."),
    ("A", 2): (("candidate", "outer_feet", "axes"), ("axes", ALL), RULE,
        "Halfway between the serifs of the two feet; the accent of Ạ is there. The left stroke is thin and the right one thick.",
        "The line halfway between the axes of the two strokes, followed down to the baseline, is 1 from the curated place. \\textbf{Visible in the semibold styles: 22 and 15 left.} They have the middle of the ink now, which ignores the difference in weight; in semibold most comparison fonts are left of it too.",
        "Vietnamese Ạ; A̰ `any creaky low vowel'."),
    ("U", 0): (("candidate", "stems", "axes"), ("axes", ALL), RULE,
        "On the letter's axis, 12 right of the middle: the left stem is the thicker one, so the line between the stems is right of the middle of the ink.",
        "The line halfway between the axes of the stems, followed up to the top, is within 7 in every style. The older stems rule measures at half height and goes on at the nominal slant; the stems of semibold italic U lean less than that, so it lands 8 too far right.",
        "Ü, Ú, Ù: ready-made letters, very frequent."),
    ("ʌ", 2): (("candidate", "stems", "axes"), ("axes", ALL), RULE,
        "Between the two feet, by eye.",
        "The line halfway between the axes of the strokes, followed down to the baseline, is within 8 in every style. The older stems rule, which the upright styles have, measures at half height and misses the italics by 10 and 16.",
        "ʌ̰, ʌ̞ and the like: an ordinary vowel, rarely in italics."),
    ("ɝ", 0): (("candidate", ("borrow", "ɜ")), (("borrow", "ɜ"), ALL), RULE,
        "Over ɜ without its hook: the mark belongs to the vowel. The height is raised just enough to clear the hook.",
        "It is ɜ's anchor carried over, within 1, so stage 8 can give X. The height stays a fixed number per style.",
        "Stressed r-coloured vowel, mostly American English. A tone or nasal mark on it is possible, but rare."),
    ("ɚ", 0): (("candidate", ("borrow", "ə")), (("borrow", "ə"), ALL), RULE,
        "Over ə without its hook.",
        "ə's anchor carried over is 4 to 12 further left, towards the two or three fonts that do the same. The others centre the mark on the whole letter.",
        "Unstressed r-coloured vowel: American English and Mandarin erhua; nasal ɚ̃ is the usual case."),
    ("ƈ", 0): (("candidate", ("borrow", "c")), (("borrow", "c"), ALL), RULE,
        "Over c without its hook. The hook turns away to the right, so the height can stay that of c.",
        "c's anchor carried over is within 4. Stage 8 already finds it in three styles, but 10 to 18 too high, on account of the hook.",
        "Voiceless palatal implosive, in the IPA from 1989 to 1993, and a letter of Serer. It is a consonant that takes no tone; a mark above is unlikely."),
    ("ƈ", 2): (("candidate", ("borrow", "c")), (("borrow", "c"), (I,)), RULE,
        "Under c without its hook, as for the mark above it. Only italic needs it: its ƈ is the roman form slanted, and stage 8 did not recognise italic c in it.",
        "c's anchor carried over is 4 further left.",
        "The palatal implosive is voiceless by itself, so the ring and wedge below have no use; no other mark is known to us."),
    ("ɮ", 2): (("candidate", ("inherit", "ʒ")), (("inherit", "ʒ"), ALL), RULE,
        "Under the ezh part, which is what reaches down, not under the l. So the mark stands right of the middle.",
        "ʒ's anchor carried over gives it within 1, and in italic within 6.",
        "Voiced lateral fricative. A voiceless or syllabic mark would contradict or strain the letter; dental ɮ̪ is the likely one."),
    ("Ʊ", 0): (("candidate", "ink"), ("ink", ALL), RULE,
        "A hand value without a recorded reason.",
        "The ink rule, which Ʋ has had since 2026-12-31, puts it on the middle, where the comparison fonts have it. \\textbf{Visible: about 20 left in three styles.} The italics are not curated; they have the metric candidate, which is as far off.",
        "Capital of ʊ in West African orthographies (Kabiye, Anyin, Akebu). High tone on a capital is possible there."),
    ("Ʊ", 2): (("candidate", "ink"), ("ink", ALL), RULE,
        "A hand value without a recorded reason.",
        "The ink rule, as for Ʋ: on the middle in every style. Italic moves 23 left, semibold 8 right.",
        "Capital of ʊ in West African orthographies. They do not use marks below it, as far as we know."),
    ("ȿ", 0): (("candidate", ("inherit", "s")), (("inherit", "s"), ALL), "New anchors, by a rule",
        "No anchor in any style, so a mark above lands wherever its own outline puts it. The letter itself is there in all four styles.",
        "ȿ is s with a tail, and s fits it exactly (100\\,\\%). It was simply missing from the lists of letters that inherit.",
        "Whistled or labialised s, not IPA: once used for Shona, and by some authors for Chinese dialects, as here in ȿa\\textsuperscript{213}. Tones are written as figures after the syllable, so marks are unlikely."),
    ("ȿ", 2): (("candidate", ("inherit", "s")), (("inherit", "s"), ALL), "New anchors, by a rule",
        "Regular: under the tail, at s's place. The other three styles have no anchor.",
        "s's anchor carried over, at the height that clears the tail, as for ʂ. Regular moves 5 right and 25 up.",
        "Not IPA (see above). A mark below is unlikely."),

    ("g", 0): (("candidate", "rounded"), None, STAY,
        "Over the bowls. The ear sticks out at the right, so the middle of the whole letter is too far right.",
        "The rounded letter rule fits regular, italic and semibold within 4, but would move semibold italic 18 left, past every comparison font. Our g has two storeys in all four styles, so there is no reason why the rule should hold in only three.",
        "Turkish ğ, Arabic transliteration ġ ǧ ḡ, Maltese ġ."),
    ("R", 0): (("candidate", "upper"), None, STAY,
        "As far left as regular's own anchor: over the bowl and stem, not over the leg.",
        "The centroid of the upper half gives B, P and R within 3 in this style, but is 17 off on R in the italics. You declined that rule on 2026-11-06.",
        "Ř in Czech names; Ȓ."),
    ("R", 2): (("candidate", "outer_feet"), None, STAY,
        "Nearer the stem than the leg, as in four of the five comparison fonts that have it.",
        "No rule is near: the candidate is 25 right, the feet rule 64 right.",
        "Sanskrit Ṛ, R̥ (R̥gveda); R̥ as `any syllabic liquid' in Indo-European formulas."),
    ("B", 0): (("candidate", "upper"), None, STAY,
        "Over the centroid of the upper bowl, since the lower bowl is wider. The designer left semibold without an anchor.",
        "Equal to the upper-half centroid (see R above, declined as a rule).",
        "Ḃ in older Irish spelling and B́ hardly ever."),
    ("P", 0): (("candidate", "upper"), None, STAY,
        "As far right as in the other three styles, over the bowl.",
        "Equal to the upper-half centroid (see R above, declined as a rule).",
        "Ṗ in older Irish spelling; Ṕ, P̂ as abbreviations."),
    ("D", 2): (("candidate", "rounded"), None, STAY,
        "Left of the middle, because the stem side is the heavier; semibold as regular, semibold italic as italic.",
        "Nothing agrees. The rounded letter rule gives almost the middle.",
        "Ḍ in Arabic and Indic transliteration (a ready-made letter, set from this anchor)."),
    ("t", 2): (("candidate", "rounded"), None, STAY,
        "A little right of the middle, towards the curled foot.",
        "No rule within 10. The metric candidate would be 12 left.",
        "ṭ and dental t̪: among the most frequent marks below of all."),
    ("S", 0): (("candidate", "top"), None, STAY,
        "Over the middle of the upper half, where semibold italic has it too.",
        "The top quarter fits italic, and regular, but is 16 left in semibold and 10 left in semibold italic. It agrees by chance.",
        "Š, Ś: names, and Sanskrit and Semitic transliteration."),
    ("ʀ", 0): (("candidate", "upper"), None, STAY,
        "A little left of the middle, over the bowl, as on R, but less, since ʀ is smaller.",
        "The metric candidate is 8 to 13 right, and the comparison fonts are further left than we are, so a move there would be the wrong way.",
        "Uvular trill. The breve ʀ̆ (a tap) is the one likely mark; voiceless ʀ̥ has its ring below."),
    ("ɽ", 0): (("candidate", ("inherit", "r")), None, STAY,
        "Midway between the stem and the ball. The slab serif at the left does not count.",
        "r's anchor does not carry over (the letter is drawn differently), and the candidate takes in the serif. We are 7 right of the furthest comparison font.",
        "Retroflex flap; nasal ɽ̃ is real (Indic languages)."),
    ("ʐ", 0): (("candidate", "top", ("inherit", "z")), None, STAY,
        "On the middle of the top bar. The hook at the lower right does not count.",
        "The top quarter is 10 left. z's anchor is 3 left, but the two outlines hardly match (21 and 15\\,\\%), so that is chance.",
        "Syllabic ʐ̍ in Mandarin and its relatives: the line goes above, as the tail is below. Real."),
    ("Æ", 0): (("candidate", "top", "shared_stroke"), None, STAY,
        "Between the macron of Ǣ and the acute of Ǽ, as the designer drew them: over the E side, where the top edge is.",
        "The top quarter comes nearest, but is off by up to 22. The shared stroke is right only for marks below.",
        "Ǣ, Ǽ in Old English and Old Norse: real, but not with a mark in any of these books."),
    ("Ƣ", 2): (("candidate", "outer_feet"), None, UNUSED,
        "Midway between the bowl's left edge and the descending stem, the only place where no mark touches the descender; as Gentium Plus.",
        "No rule does this. The candidate runs into the descender.",
        "Gha, in the Latin alphabets of Turkic languages of the Soviet Union (1927 to 1940). No diacritics were used with it."),
    ("ƣ", 2): (("candidate", "outer_feet"), None, UNUSED,
        "Midway between the bowl's left edge and the descending stem, as for the capital. Without it there is no anchor at all.",
        "No rule does this: the candidate runs into the descender, and the feet rule lands right of it.",
        "Small gha; no diacritics were used with it."),
    ("ƴ", 0): (("candidate", ("inherit", "y")), None, UNUSED,
        "Over y without its hook, at the x-height; the hook turns away.",
        "y's anchor carried over is 13 right in semibold and 8 left in semibold italic, where the letter is drawn narrower than y.",
        "Glottalised y in Fula and in Hausa as written in Niger. A consonant; no mark above is known to us."),
    ("Ʒ", 2): (("candidate", "ink"), None, UNUSED,
        "Only the height is by hand: 23 lower than the candidate's, as the other styles; otherwise five marks touch the tail.",
        "The candidate gives the same X.",
        "Skolt Sami has Ʒ and Ǯ, with the caron above. A mark below is not used."),
    ("ɖ", 0): (("rounded", "candidate"), None, UNUSED,
        "Only the height is by hand: 9 higher, as the ascender of italic ɖ is 9 taller than d's. X is the rounded letter rule's.",
        "Without it the designer's anchor returns at the x-height, across the ascender.",
        "Retroflex stop; also Ewe and Fon. Marks go below, or beside (ɖʰ). The tie bar does not use this anchor."),
    ("ʔ", 0): (("candidate", "ink"), None, UNUSED,
        "Only the height is by hand: 17 higher, to clear the overshoot of the bowl.",
        "The candidate gives the same X, at the capital height.",
        "The letter is in 131 books, never with a mark above. Creaky or extra-short ʔ̆ is possible."),
    ("ʕ", 0): (("candidate", "ink"), None, UNUSED,
        "Only the height is by hand: 28 higher, to clear the overshoot of the bowl.",
        "The candidate gives the same X, at the capital height.",
        "Pharyngeal fricative. No mark above is known to us."),
}
# Parts A and B (approved 2027-01-01): notation only
DONE = {
    ("ȴ", 2): "Alveolo-palatal l of Sinologists, not IPA. Marks with it: none known to us.",
    ("ɭ", 2): "Retroflex lateral (Dravidian, Norwegian). Syllabic ɭ̩ is possible (Norwegian, Swedish); voiceless goes above, ɭ̊, for lack of room.",
    ("ʗ", 0): "Click letter of the IPA until 1989. No mark above is known to us.",
    ("t", 0): "ť, ṫ, ẗ, t́, t̄: transliteration (Syriac, Arabic), Indo-European, and tone-bearing t in rules.",
    ("æ", 2): "æ̰, æ̞, æ̝, æ̯: phonetic detail. Real.",
    ("β", 2): "β̞, the bilabial approximant (Spanish and many others): real.",
    ("Æ", 2): "No use known to us.",
    ("Œ", 0): "Capital of œ in French and Old Norse; with a mark (Œ́) only in all-capitals text.",
    ("Œ", 2): "No use known to us.",
    ("œ", 0): "French œ̃, and long œ̄. Real.",
    ("œ", 2): "œ̞, œ̯, œ̥: phonetic detail. Real, rare.",
    ("ɶ", 0): "Open front rounded vowel, itself very rare (Danish, Austrian German). Nasal ɶ̃ is possible.",
    ("ɶ", 2): "As above.",
    ("V", 2): "V for `any vowel': V̰ creaky, V̥ voiceless, V̯ non-syllabic. Real.",
    ("W", 2): "W̥ for a voiceless glide in a formula.",
    ("y", 2): "Front rounded vowel: y̟, y̠, y̝, y̯; Vietnamese ỵ. Real, and the italic is used when a word is cited.",
    ("W", 0): "Welsh Ŵ, Ẃ, Ẁ, Ẅ.",
}


def _styles(key):
    """The styles in which the letter is curated now."""
    return tuple(s for s in STYLES if key[1] in load_human_anchors(s)["bases"].get(ord(key[0]), {}))


# ------------------------------------------------------------
# The test fonts
# ------------------------------------------------------------
def _without(style):
    """Patch without the curated base anchors, in a temporary folder: {letter+class: (x, y, owner)}."""
    from . import font_patching
    importlib.import_module(f"data.fontanchors_human.{style}").anchors["bases"] = {}
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        font_patching.PROVENANCE_DIR = folder / "provenance"
        with contextlib.redirect_stdout(io.StringIO()):
            font_patching.patch_font(style, output_path=folder / f"LibertinusSerif-{FILES[style]}-without.otf")
        rules = Part3Rules(TTFont(folder / f"LibertinusSerif-{FILES[style]}-without.otf"), style)
        owners = json.loads((folder / "provenance" / f"{style}.json").read_text(encoding="utf-8"))
    return {f"{char}{cls}": (*xy, owners.get(rules.cmap[ord(char)], {}).get(str(cls), ""))
            for char, cls in C if (xy := rules.anchor(char, cls))}


def _build(style):
    font = TTFont(patched(style))
    rules, new = Part3Rules(font, style), []
    for (char, cls), (_, proposal, *_) in C.items():
        if proposal is None or style not in proposal[1]:
            continue
        old = rules.anchor(char, cls)
        glyph = rules.cmap[ord(char)]
        if char == "ȿ":     # as stage 8 would, once it is listed as derived from s, with a tail
            x, y, _ = (lambda r: (*r[0], r[1]))(tail_anchor(font, style, ord(char), glyph, rules.cmap[ord("s")], rules.anchor("s", cls), cls))
            new.append((char, cls, old, (x, y)))
        else:
            new.append((char, cls, old, (rules.give(proposal[0], char, cls, old[1]), old[1])))
    for char, cls, _, (x, y) in new:    # set together, so that no rule reads a changed anchor
        set_anchor_in_baserec(ensure_base_record_for_glyph(rules.sub, rules.cmap[ord(char)])[0], cls, x, y)
    from .font_patching_sortcoverage import sort_mark_to_base_coverage
    sort_mark_to_base_coverage(font, FONTS[style + "_patch"]["lookup_index"])
    save_renamed(font, path(style))
    return style, new


def build_fonts(without=True):
    """without=False: keep .cache/curatedpart3.json (it changes only with the patch or the curated data)."""
    if without:
        with ProcessPoolExecutor(4) as pool:
            found = pool.map(_without, STYLES)
            WITHOUT.parent.mkdir(exist_ok=True)
            WITHOUT.write_text(json.dumps(dict(zip(STYLES, found)), ensure_ascii=False), encoding="utf-8")
    with ProcessPoolExecutor(4) as pool:    # new processes: the ones above have no curated anchors
        for style, new in pool.map(_build, STYLES):
            print(style, "  ".join(f"{c} {SIDE[k]} {a}->{b}" for c, k, a, b in new))


# ------------------------------------------------------------
# Use in the books
# ------------------------------------------------------------
@cache
def _counts():
    with open(COUNTS, encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    return {(r["letter"], r["side"], r["mark"]): int(r["books"]) for r in rows}


def _plural(n):
    return f"{n} book" + ("" if n == 1 else "s")


def _marked(char, cls):
    return _counts().get((char, SIDE[cls], "*"), 0)


def _examples(char, cls, most=5):
    found = sorted(((n, mark) for (c, side, mark), n in _counts().items() if c == char and side == SIDE[cls] and "*" not in mark),
                   key=lambda t: (-t[0], t[1]))
    return ", ".join(unicodedata.normalize("NFC", char + chr(int(mark, 16))) + f" {n}" for n, mark in found[:most])


def _use(char, cls):
    n, letter = _marked(char, cls), _counts().get((char, "letter", ""), 0)
    has = "" if char.isascii() else f"the letter is in {_plural(letter)}; " if letter else "the letter is in none of the books; "
    if not n:
        return has + f"\\textbf{{none}} has a mark {SIDE[cls]} it" if letter or char.isascii() else has.rstrip("; ")
    return has + f"\\textbf{{{n}}} " + ("has" if n == 1 else "have") + f" a mark {SIDE[cls]} it ({_examples(char, cls)})"


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
@cache
def _rules(style):
    return Part3Rules(TTFont(patched(style)), style)


@cache
def _missing():
    return json.loads(WITHOUT.read_text(encoding="utf-8"))


OWNERS = {"designer": "designer", "normalized": "designer", "heuristic": "metric", "derived": "stage 8", "rounded": "rounded"}


def _place(style, char, cls, x, y):
    """The place of an anchor (x, y), by the measure of the sheet."""
    now = _rules(style).anchor(char, cls)
    return round(_off(_ours(style), char, cls) + x - now[0] - (y - now[1]) * SLOPE[style])


def _after(style):
    return _read(path(style), SLOPE[style])


def _sample(m, family, style, char, cls, size, bold=False, theirs=False):
    value = _off(m, char, cls)
    if value is None:
        return r"\textcolor{gray}{--}"
    if theirs and value not in _range(style, char, cls):
        return r"\textcolor{gray}{\footnotesize unplaced}"
    number = rf"\textbf{{{_signed(value)}}}" if bold else _signed(value)
    return rf"{_lined(m, family, style, char, cls, size)}\hspace{{4pt}}{number}"


def _block(number, key):
    char, cls = key
    rules, proposal, _, why, says, notation = C[key]
    curated = _styles(key)
    head = ["now"] + ([r"\textbf{proposed}"] if proposal else []) + ["without it"] + [_rule_name(r) for r in rules]
    head += ["Brill"] + [name for name, _ in COMPARISON]
    rows = []
    for i, style in enumerate(STYLES):
        m, r = _ours(style), _rules(style)
        anchor = r.anchor(char, cls)
        cells = [_sample(m, r"\Patch", style, char, cls, 33, style in curated)]
        if proposal:
            cells.append(_sample(_after(style), r"\Check", style, char, cls, 33, True) if style in proposal[1] else r"\textcolor{gray}{unchanged}")
        gone = _missing()[style].get(f"{char}{cls}")
        if style not in curated:
            cells.append(r"\textcolor{gray}{not curated}")
        elif gone is None:
            cells.append("no anchor")
        else:
            height = "" if gone[1] == anchor[1] else r"\newline{\scriptsize " + f"{abs(gone[1] - anchor[1])} " + ("higher" if gone[1] > anchor[1] else "lower") + "}"
            cells.append(rf"{_signed(_place(style, char, cls, *gone[:2]))} {{\scriptsize {OWNERS.get(gone[2], gone[2])}}}{height}")
        for rule in rules:
            if anchor is None:
                new = _rules_new(style).anchor(char, cls)
                value = _off(_after(style), char, cls) + _rules(style).give(rule, char, cls, new[1]) - new[0]
            else:
                value = _place(style, char, cls, r.give(rule, char, cls, anchor[1]), anchor[1])
            cells.append(_signed(round(value)))
        cells.append(_signed(_off(_read(f"fonts/{_comparison_paths('Brill')[i]}"), char, cls)))
        cells += [_sample(_read(f"fonts/{_comparison_paths(name)[i]}"), family, style, char, cls, 22, theirs=True) for name, family in COMPARISON]
        low, high = (-11, 42) if cls == 0 else (-20, 38)
        rows.append(rf"\rule[{low}pt]{{0pt}}{{{high}pt}}{STYLE_LABEL[style]} & " + " & ".join(cells) + r"\\")
    wide = char in "ÆƢ"
    columns = r"@{}l" + f"p{{{2.9 if wide else 2.3}cm}}" * (2 if proposal else 1) + r"p{1.75cm}" + r"p{1.25cm}" * len(rules) + "p{.9cm}" + f"p{{{2.4 if wide else 2.05}cm}}" * 5 + "@{}"
    names = ", ".join(STYLE_LABEL[s].lower() for s in curated)
    title = rf"\subsection*{{{number}. {char} {SIDE[cls]} \quad {{\normalfont\normalsize {'curated in ' + names if curated else 'no anchor in any style'} \quad \textbf{{Proposal: {_proposal(key)}}}}}}}"
    return "\n".join([r"\begin{minipage}{\textwidth}", title,
                      rf"\textbf{{{'Why curated' if curated else 'Now'}:}} {why} \textbf{{{'Why this rule' if proposal else 'Why no rule'}:}} {says}\par \textbf{{In the books:}} {_use(char, cls)}. \textbf{{Notation:}} {notation}\par\smallskip",
                      r"{\small\begin{tabular}{" + columns + r"}\toprule & " + " & ".join(head) + r"\\\midrule", *rows, r"\bottomrule\end{tabular}}\end{minipage}\par\bigskip"])


@cache
def _rules_new(style):
    return Part3Rules(TTFont(path(style)), style)


def _check():
    """Every curated base anchor is on the sheet, and every number in the text has its font."""
    here = {(chr(cp), cls) for s in STYLES for cp, classes in load_human_anchors(s)["bases"].items() for cls in classes}
    if here - set(C) or {k for k in C if not _styles(k)} - {("ȿ", 0)}:
        raise ValueError(f"not on the sheet: {here - set(C)}; not curated: {[k for k in C if not _styles(k)]}")


def _intro(total, ruled, stay):
    g = [_off(_ours(R), "g", 0)] + [_off(_read(f"fonts/{_comparison_paths(n)[0]}"), "g", 0) for n in ("Brill", *(n for n, _ in COMPARISON))]
    fonts = ", ".join(f"{n} {_signed(v)}" for n, v in zip(("Brill", *(n for n, _ in COMPARISON)), g[1:]) if v is not None)
    return rf"""\section*{{Curated anchors, part 3: the {total} that are still set by hand}}
\textbf{{Record: section 1 approved 2027-01-01 and in the patch, except D above, which is proposed again with another rule on \texttt{{anchor\_rules\_sheet.pdf}}. ``Now'' is the patch before.}}\par\medskip
\textbf{{Recommended:}}
\begin{{enumerate}}\itemsep0pt
\item \textbf{{Hand {ruled} of the {total} to a rule}} (section 1). Visible: Ʊ, about 20 to the left, and A below in the semibold styles, 22 and 15 to the left. The rest moves by 12 or less, mostly by 4 or less.
\item \textbf{{Give ȿ its anchors in all four styles}} (section 1, last two). The glyph is there in every style, so nothing has to be drawn. What was missing is the anchors; only regular had one, below.
\item \textbf{{Keep the other {stay} as they are}} (section 2). No rule gives their place.
\item \textbf{{Spend no more time on those that no one needs}} (section 3, and the list at the end). They do no harm.
\end{{enumerate}}

\subsection*{{What the words and numbers mean}}
\textbf{{Curated:}} the anchor was set by hand, for this letter in this style, and overrules the designer's anchor and the rules.

\textbf{{``14 left'', or $-$14:}} put a macron on the letter. The middle of the macron stands 14 units left of the \textcolor{{red}}{{red line}}. The red line runs through the middle of the letter's ink (halfway between its leftmost and rightmost points), along the slant of the style. A unit is a thousandth of the type size, so 14 units are 0.14\,pt, or 0.05\,mm, in 10\,pt type. Differences under about 10 are hard to see in text. 0 is on the line; plus is right.

\textbf{{``14 left in both, as the comparison fonts''}} was the note on g above in part 2. In full: g above is curated in two styles, regular and semibold. In both, the mark stands 14 units left of the middle of the letter. Most of the comparison fonts put theirs at about the same distance on the same side, so 14 left is usual type design and not a peculiarity of ours. In regular: {fonts}. A font is never copied; it only shows whether our place is a normal one.

\textbf{{Comparison fonts:}} Brill is measured but not shown, for its licence. A dash: the font lacks the letter, or has no anchor there. ``Unplaced'': the mark lands more than 100 from where every other font has it, so the font evidently has no anchor for it.

\subsection*{{The columns}}
\begin{{description}}\itemsep0pt
\item[now] the patch as it is. \textbf{{Bold}}: curated in this style. Not bold: set by another stage, for comparison.
\item[proposed] the test font, where a change is proposed.
\item[without it] what the patch does if the curated anchor is deleted and nothing else is done, and where that comes from: the designer's anchor, the metric candidate or inheritance (stage 8).
\item[metric] the metric candidate: the middle of the letter's box, and in the italics the middle of its advance width, along the slant.
\item[ink] the middle of the ink, so 0 by definition, whatever the advance width.
\item[rounded] the rounded letter rule: the centre of gravity of the ink within the height of o (not ascenders, descenders or the lower bowl of g). It sets o, b, d, p, q and a above.
\item[top quarter] (new) the middle of the ink in the top quarter of the letter's height. For letters whose top is narrower than the whole, or to one side.
\item[upper half] the centre of gravity of the ink in the upper half.
\item[stroke axes] (new) for a letter of two strokes, at its open end: the line halfway between the axes of the two strokes, followed to the top or the foot, where the mark is. Where one stroke is thicker, this line is off the middle of the ink, towards the thinner stroke. At the pointed end (A above, V below) the mark goes to the point instead.
\item[stems, feet, shared stroke] halfway between the two outer stems at half height; halfway between the outer feet; the stroke that two joined letters share.
\item[from c] the anchor of the plain letter (here c) carried over to the letter with the hook or tail.
\end{{description}}

\subsection*{{In the books}}
Counted in the TeX sources of {BOOKS} books of Language Science Press, comments left out. ``10 books have a mark above it'' counts ready-made letters (ž) and composed ones (ɛ́) alike, names and references included. Whether a word is in italics or bold cannot be counted. \textbf{{Notation}} is general knowledge of linguistic and orthographic practice, not a count, and not checked against a source. Section 4 lists all letters of parts A to C by use.
"""


def _use_table():
    """Every letter of parts A to C, the unused first."""
    keys = [("A, B", k, note) for k, note in DONE.items()] + [("C", k, C[k][5]) for k in C if k not in DONE]
    groups = ((0, 0, "No mark there in any book"), (1, 9, "In 1 to 9 books"), (10, 10**6, "In 10 books or more"))
    out = [r"{\small\begin{longtable}{@{}llp{9.5cm}p{12cm}@{}}\toprule & part & in the books & notation\\\midrule\endhead"]
    for low, high, title in groups:
        out.append(rf"\multicolumn{{4}}{{@{{}}l}}{{\rule{{0pt}}{{14pt}}\textbf{{{title}}}}}\\")
        for part, (char, cls), note in sorted((k for k in keys if low <= _marked(*k[1]) <= high), key=lambda k: _marked(*k[1])):
            note = C[(char, 1 - cls + 1)][5] if note == "As above." and (char, 2 - cls) in C else DONE.get((char, 2 - cls), note) if note == "As above." else note
            out.append(rf"{char} {SIDE[cls]} & {part} & {_use(char, cls)} & {note}\\")
    return "\n".join([*out, r"\bottomrule\end{longtable}}"])


def write_sheet():
    _check()
    total = sum(len(_styles(k)) for k in C)
    ruled = sum(len(set(_styles(k)) & set(p[1])) for k, (_, p, *_) in C.items() if p)
    for key, (rules, proposal, *_) in C.items():
        if proposal:
            print(key[0], SIDE[key[1]], *(f"{_off(_ours(s), *key)}->{_off(_after(s), *key)}" for s in proposal[1]))
    print(f"curated {total}, to a rule {ruled}, stay {total - ruled}")
    body = [_head((r"\Check", NAME)).replace("run_cap_anchors_sheet", "run_curated_part3_sheet").replace(
        r"\begin{document}", "\\usepackage{longtable}\n\\renewcommand\\arraystretch{1}\n\\begin{document}\\raggedright", 1), _intro(total, ruled, total - ruled)]
    number = 0
    for title, verdicts in (("1. A rule can set these", (RULE, "New anchors, by a rule")), ("2. Keep by hand", (STAY,)),
                            ("3. Keep by hand; not needed in practice", (UNUSED,))):
        body.append(rf"\newpage\section*{{{title}}}" + "\n")
        for key in C:
            if C[key][2] in verdicts:
                number += 1
                body.append(_block(number, key) + "\n")
    body.append("\\newpage\\section*{4. Which of these anchors does anyone need? Parts A to C}\nParts A and B are the letters approved on 2027-01-01. An anchor without use costs nothing, and none was given up for it; the list shows where further work would be wasted.\n" + _use_table())
    body.append("\n\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}")
