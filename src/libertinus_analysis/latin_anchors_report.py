# latin_anchors_report.py
"""
The per-letter blocks of LATIN-ANCHORS.md: for each letter of A-Z a-z, its above and below base anchor in
each style, who set it (data/anchor_provenance/{style}.json, the patch's record) and the reason recorded for
it: the curated anchor's comment (data/fontanchors_human/{style}.py), the KEEP or DELETE reason
(data/anchor_deletions.py), or the stage rule. Run by run_latin_anchors_report.py after run_patch_font.py.
It rewrites what is between each pair of markers

    <!-- BEGIN GENERATED: <group> -->
    <!-- END GENERATED: <group> -->

in LATIN-ANCHORS.md, one pair per group of GROUPS; the rest of the file is hand-written.
"""

import json
import re
from pathlib import Path

from fontTools.ttLib import TTFont

from .font_context import FONTS
from .font_patching_deleteanchors import load_deletions, load_keeps
from .font_patching_letterrules import RULES

OUT = Path("LATIN-ANCHORS.md")
STYLES = ["regular", "italic", "semibold", "semibold_italic"]
LABEL = {"regular": "regular", "italic": "italic", "semibold": "semibold", "semibold_italic": "semibold italic"}
SIDE = {0: "above", 2: "below"}
# Groups by letterform; the keys are the marker names in LATIN-ANCHORS.md.
GROUPS = {
    "round": "oce",
    "bowl and stem": "bdpq",
    "two-storey": "ag",
    "arches": "hnmru",
    "stems": "ijlft",
    "diagonals": "kvwxyz",
    "s": "s",
    "round capitals": "OCGQ",
    "bowl capitals": "BDPR",
    "stem capitals": "EFHIJLT",
    "diagonal capitals": "AKMNVWXYZ",
    "S U": "SU",
}
OWNER = {
    "designer": "designer",
    "normalized": "designer, Y snapped to the reference (stage 5)",
    "heuristic": "metric candidate (stage 6)",
    "curated": "curated (stage 7)",
    "stem": "stem-axis rule (stage 7b)",
    "rule": "letter rule (stage 7b2)",
    "rounded": "rounded letter rule, or the peak rule for O C G Q and U below (stage 7c)",
    "derived": "inherited from its base letter (stage 8)",
    "precomposed": "inherited (stage 9)",
}


def _base_anchors(st, font):
    """{glyph: {class: (x, y)}} from the main mark-to-base lookup (FONTS' lookup_index)."""
    lookup = font["GPOS"].table.LookupList.Lookup[FONTS[st + "_patch"]["lookup_index"]]
    out = {}
    for sub in lookup.SubTable:
        sub = getattr(sub, "ExtSubTable", sub)
        if type(sub).__name__ != "MarkBasePos":
            continue
        for g, rec in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
            for c, a in enumerate(rec.BaseAnchor):
                if a is not None and c in SIDE:
                    out.setdefault(g, {}).setdefault(c, (a.XCoordinate, a.YCoordinate))
    return out


def _curated_comment(st, cp, cls):
    """The comments of the curated entry for cp: the entry's own, then the class line's.

    A comment line after a class line continues that class's comment. An entry comment that is only the
    letter, or that speaks of the other side alone ("P: below at …" for the above anchor), is left out.
    """
    lines = Path(f"data/fontanchors_human/{st}.py").read_text(encoding="utf-8").splitlines()
    key = re.compile(rf"^\s*0x{cp:04X}\s*:", re.I)
    for i, line in enumerate(lines):
        if not key.match(line):
            continue
        head, cls_text, current = [], [], None
        if "#" in line:
            head.append(line.split("#", 1)[1].strip())
        for line2 in lines[i + 1:i + 20]:
            if re.match(r"^\s*0x[0-9A-F]+\s*:", line2, re.I) or line2.strip().startswith("}"):
                break
            m = re.match(r"^\s*(\d)\s*:", line2)
            if m:
                current = int(m.group(1))
                if current == cls and "#" in line2:
                    cls_text.append(line2.split("#", 1)[1].strip())
                continue
            if line2.strip().startswith("#"):
                text = line2.strip().lstrip("#").strip()
                if current is None:
                    head.append(text)
                elif current == cls:
                    cls_text.append(text)
        head = re.sub(r"^\S+:\s*", "", " ".join(head), count=1) if head else ""
        side, other = ("above", "below") if cls == 0 else ("below", "above")
        if len(head) <= 1 or (head.lower().startswith(other) and side not in head.lower()):
            head = ""
        return head, " ".join(cls_text)
    return "", ""


def _reason(st, glyph, cp, cls, owner):
    keep = load_keeps(st).get((glyph, cls))
    dele = load_deletions(st).get((glyph, cls))
    if owner == "curated":
        head, note = _curated_comment(st, cp, cls)
        return (head or ("" if note else "no comment")), note
    if owner == "stem":
        return "X on the stem's axis", (f"the designer's was deleted: {dele[1]}" if dele else "")
    if owner == "rule":
        return f"X by the letter rule: {RULES[(cp, cls, st)][0]}", (f"the designer's was deleted: {dele[1]}" if dele else "")
    if owner == "rounded":
        return ("X by the peak rule" if cp in (0x4F, 0x43, 0x47, 0x51, 0x55) else "X by the rounded letter rule"), (f"the designer's was deleted: {dele[1]}" if dele else "")
    if keep:
        return f"the designer's, kept: {keep[1]}", ""
    if dele:
        return f"the designer's was deleted: {dele[1]}", ""
    if owner in ("designer", "normalized"):
        return "not reviewed", ""
    if owner == "heuristic":
        return "no designer anchor", ""
    return "", ""


def _letter_block(ch, fonts, anchors, owners):
    cp = ord(ch)
    out = [f"**{ch}**", ""]
    for cls in (0, 2):
        cells = []
        for st in STYLES:
            g = fonts[st].getBestCmap()[cp]
            owner = owners[st].get(g, {}).get(str(cls), "")
            xy = anchors[st].get(g, {}).get(cls)
            reason, note = _reason(st, g, cp, cls, owner)
            cells.append((st, xy, OWNER.get(owner, owner or "no anchor"), reason, note))
        # one line per distinct (owner, reason), naming the styles that share it; under it, each style's
        # anchor and its own note (a curated entry's class comment)
        seen = {}
        for st, xy, own, reason, note in cells:
            seen.setdefault((own, reason), []).append((st, xy, note))
        for (own, reason), sts in seen.items():
            where = "all styles" if len(sts) == 4 else ", ".join(LABEL[s] for s, _, _ in sts)
            out.append(f"- {SIDE[cls]}, {where}: {own}" + (f". {reason[0].upper() + reason[1:]}" if reason else ""))
            for st, xy, note in sts:
                pos = f"({xy[0]}, {xy[1]})" if xy else "no anchor"
                out.append(f"  - {LABEL[st]} {pos}" + (f": {note}" if note else ""))
    out.append("")
    return out


def write_latin_anchors_report():
    fonts = {st: TTFont(str(FONTS[st + "_patch"]["path"])) for st in STYLES}
    anchors = {st: _base_anchors(st, fonts[st]) for st in STYLES}
    owners = {st: json.load(open(f"data/anchor_provenance/{st}.json")) for st in STYLES}
    text = OUT.read_text(encoding="utf-8")
    for name, letters in GROUPS.items():
        begin, end = f"<!-- BEGIN GENERATED: {name} -->", f"<!-- END GENERATED: {name} -->"
        if begin not in text or end not in text:
            raise ValueError(f"{OUT}: no markers for group {name!r}")
        body = [b for ch in letters for b in _letter_block(ch, fonts, anchors, owners)]
        a, b = text.index(begin) + len(begin), text.index(end)
        text = text[:a] + "\n\n" + "\n".join(body).rstrip() + "\n\n" + text[b:]
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
