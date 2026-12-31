"""
The complete GSUB feature text of a Libertinus Serif style.

Libertinus keeps its GSUB in feature files with C preprocessor lines
(sources/features/gsub.fea and the files it includes) and compiles them with
tools/build.py. data/fea/libertinus/ holds unmodified copies of those files
from release v7.051. `gsub_feature_text` puts them together as build.py does,
with the patch's own data/fea/ccmp.fea in place of upstream's, and adds
the rule build.py generates for the overline and double low line (U+0305,
U+0332, whose width follows the letter's), and the patch's split of a
ligature followed by a mark (`_ligatures_before_marks`, 2026-12-23).
"""

import re
import unicodedata
from pathlib import Path

FEATURES_DIR = Path("data/fea/libertinus")
PATCH_CCMP = Path("data/fea/ccmp.fea")   # the patch's own, for all styles
NESTED = "uni01E9.nested"

_DIRECTIVE = re.compile(r"^\s*#(ifdef|ifndef|if|else|endif|define|include)\b\s*(.*?)\s*$")


def _preprocess(path, defines, replacements, out, after=None):
    """Append the lines of `path` to `out`, resolving the preprocessor lines.
    `replacements` maps an included file name to the path read in its place;
    `after` maps an included file name to a line appended after it."""
    active = [True]
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = _DIRECTIVE.match(line)
        if not m:
            if active[-1]:
                out.append(line)
            continue
        word, arg = m.groups()
        if word in ("ifdef", "ifndef", "if"):
            if word == "if":
                names = re.findall(r"defined\((\w+)\)", arg)
                if not names or re.sub(r"defined\(\w+\)|\|\||\s", "", arg):
                    raise ValueError(f"{path}:{number}: unsupported condition: {line.strip()}")
                value = any(name in defines for name in names)
            else:
                value = (arg in defines) == (word == "ifdef")
            active.append(active[-1] and value)
        elif word == "else":
            if len(active) < 2:
                raise ValueError(f"{path}:{number}: #else without #if")
            active[-1] = active[-2] and not active[-1]
        elif word == "endif":
            if len(active) < 2:
                raise ValueError(f"{path}:{number}: #endif without #if")
            active.pop()
        elif active[-1] and word == "define":
            defines.add(arg.split()[0])
        elif active[-1] and word == "include":
            name = arg.strip('"')
            _preprocess(replacements.get(name, FEATURES_DIR / name), defines, replacements, out, after)
            if after and name in after:
                out.append(after[name])
    if len(active) != 1:
        raise ValueError(f"{path}: #if without #endif")


def _line_feature(ttfont):
    """build.py's `mark` substitution: an overline or low line after a letter
    takes the form as wide as the letter (to the nearest 50). The forms
    (uni0305.500 ...) are already in the font; a letter wider or narrower than
    all of them takes the nearest."""
    glyphs = ttfont.getGlyphOrder()
    bases = [n for n in ("uni0305", "uni0332") if n in ttfont.getReverseGlyphMap()]
    forms = {n: sorted(int(g[len(n) + 1:]) for g in glyphs if re.fullmatch(re.escape(n) + r"\.\d+", g))
             for n in bases}
    bases = [n for n in bases if forms[n]]
    if not bases:
        return ""
    if any(forms[n] != forms[bases[0]] for n in bases):
        raise ValueError("the widths of the overline and low line forms differ")

    classes = ttfont["GDEF"].table.GlyphClassDef.classDefs
    groups = {}
    for glyph in glyphs:
        advance = ttfont["hmtx"][glyph][0]
        if classes.get(glyph) != 3 and advance > 0:
            width = min(forms[bases[0]], key=lambda w: abs(w - max(round(advance / 50) * 50, 50)))
            groups.setdefault(width, []).append(glyph)

    lines = ["feature mark {", f"  @OverSet = [{' '.join(bases)}];",
             "  lookupflag UseMarkFilteringSet @OverSet;"]
    for width in sorted(groups):
        forms_text = " ".join(f"{n}.{width}" for n in bases)
        lines.append(f"  sub [{' '.join(groups[width])}] [{' '.join(bases)}]' by [{forms_text}];")
    lines.append("} mark;")
    return "\n".join(lines)


_LIGATURE_FEATURES = ("liga", "dlig", "hlig")
_LIGATURE_RULE = re.compile(r"^\s*sub\s+((?:[\w.]+\s+)+)by\s+([\w.]+)\s*;")
_FEATURE_START = re.compile(r"^\s*feature\s+(\w+)\s*\{")
_FEATURE_END = re.compile(r"^\s*\}\s*(\w+)\s*;")
_LIGATURE_MARK_SLOT = "# @@ligatures-before-marks@@"


def _ligatures_before_marks(ttfont, lines):
    """The patch's rule for the ligatures of liga, dlig and hlig (2026-12-23):
    a ligature followed by a mark is split again, its last letter apart
    (f_i + U+0325 -> f i, f_f_i -> f_f i), so the mark attaches to that letter.
    Libertinus's ligatures have no mark-to-ligature anchors, so a mark after
    one was set on the ligature's above / below anchor (fl + U+0329: 178 units
    left of the l). The split comes before calt, which then gives f its
    short form before the letter, as in unligated text. A CGJ between the
    ligature and the mark does not stop it (HarfBuzz skips CGJ in context).
    Returns feature text, or "" if there are no ligatures."""
    components = {}       # ligature -> components (ZWJ left out)
    feature = None
    for line in lines:
        m = _FEATURE_START.match(line)
        if m:
            feature = m.group(1)
            continue
        if _FEATURE_END.match(line):
            feature = None
            continue
        m = _LIGATURE_RULE.match(line)
        if m and feature in _LIGATURE_FEATURES:
            parts = [g for g in m.group(1).split() if g != "uni200D"]
            if len(parts) > 1:
                components.setdefault(m.group(2), parts)
    if not components:
        return ""
    by_parts = {tuple(parts): lig for lig, parts in components.items()}
    glyphs = set(ttfont.getGlyphOrder())
    classes = ttfont["GDEF"].table.GlyphClassDef.classDefs
    marks = [g for g in ttfont.getGlyphOrder() if classes.get(g) == 3]
    rules = []
    for lig, parts in components.items():
        head, last = parts[:-1], parts[-1]
        head = [by_parts.get(tuple(head), None)] if len(head) > 1 and tuple(head) in by_parts else head
        split = head + [last]
        if lig in glyphs and all(g in glyphs for g in split):
            rules.append(f"  sub {lig} by {' '.join(split)};")
    ligatures = [line.split()[1] for line in rules]
    text = ["@ligature_marks = [" + " ".join(marks) + "];",
            "lookup ligature_before_mark {", *rules, "} ligature_before_mark;"]
    for tag in _LIGATURE_FEATURES:
        text += [f"feature {tag} {{",
                 f"  sub [{' '.join(ligatures)}]' lookup ligature_before_mark @ligature_marks;",
                 f"}} {tag};"]
    return "\n".join(text)


def small_cap_accents(ttfont, lines):
    """The accented small capitals (2026-12-24; stage 9g, font_patching_smallcapaccents.py).
    Adds to upstream's smcp and c2sc lookups every accented Latin letter they leave out, as a
    small capital with its marks; changes `lines` in place and returns the text to append:
    - a drawn accented small capital (é) followed by another mark is split, so that the marks stack;
    - a mark that ccmp made flat because of the capital or tall letter before it (B̃, b̃) is the
      ordinary one again on a small capital, as on the designer's É Ñ."""
    from .font_patching_smallcapaccents import TOUCHING_MARKS, decomposition
    from .font_patching_stacking import CAP_FORMS

    cmap, glyphs = ttfont.getBestCmap(), set(ttfont.getGlyphOrder())
    if "uni0137.sc" not in glyphs:  # not a patched font
        return ""
    rule = re.compile(r"^\s*sub\s+(\S+)\s+by\s+([^;]+);")
    drawn = {}
    for lookup, upper in (("smcp_smallcap", False), ("c2sc_smallcap_fromcaps", True)):
        end = next(i for i, line in enumerate(lines) if re.match(rf"\s*}}\s*{lookup}\s*;", line))
        start = next(i for i, line in enumerate(lines) if re.match(rf"\s*lookup\s+{lookup}\s*{{", line))
        known = {m.group(1): m.group(2).split() for m in map(rule.match, lines[start:end]) if m}
        added = []
        for code, name in sorted(cmap.items()):
            char = chr(code)
            if not (0xC0 <= code < 0x250 or 0x1E00 <= code < 0x1F00) or char.isupper() != upper:
                continue
            low = char.lower()
            if len(low) != 1 or len(unicodedata.normalize("NFD", low)) < 2:
                continue
            out = decomposition(low, cmap, glyphs)
            if name in known:
                if out and len(known[name]) == 1 and len(out) > 1 and not TOUCHING_MARKS & set(unicodedata.normalize("NFD", low)):
                    drawn[known[name][0]] = out
            elif out:
                added.append(f"  sub {name} by {' '.join(out)};")
        if not upper:
            for name, char in (("uni1ECB.dotless", "ị"), ("uni1E2D.dotless", "ḭ"), ("iogonek.dotless", "į"), ("uni0237", "ȷ")):
                if name in glyphs and name not in known:
                    added.append(f"  sub {name} by {' '.join(decomposition(char, cmap, glyphs))};")
        lines[end:end] = added
        # The designer's ż had its dot 52 higher (semibold styles) or 28 lower (italic) than ė ṁ: z and the dot
        for i in range(start, end):
            lines[i] = re.sub(r"\bby\s+zdotaccent\.sc\s*;", f"by z.sc {cmap[0x307]};", lines[i])
    classes = ttfont["GDEF"].table.GlyphClassDef.classDefs
    marks = [n for n in ttfont.getGlyphOrder() if classes.get(n) == 3]
    small = [n for n in ttfont.getGlyphOrder() if n.endswith(".sc") and classes.get(n) != 3]
    flat = {form: cmap[code] for code, form in CAP_FORMS.items() if form in glyphs and code in cmap}
    text = [f"@sc_letters = [{' '.join(small)}];", f"@sc_marks = [{' '.join(marks)}];", f"@sc_flat = [{' '.join(flat)}];",
            "lookup sc_split_one {", *(f"  sub {n} by {' '.join(out)};" for n, out in drawn.items()), "} sc_split_one;",
            "lookup sc_ordinary_one {", *(f"  sub {f} by {n};" for f, n in flat.items()), "} sc_ordinary_one;",
            "lookup sc_split {", f"  sub [{' '.join(drawn)}]' lookup sc_split_one @sc_marks;", "} sc_split;",
            "lookup sc_ordinary {", "  lookupflag UseMarkFilteringSet @sc_flat;", "  sub @sc_letters @sc_flat' lookup sc_ordinary_one;", "} sc_ordinary;"]
    for tag in ("smcp", "c2sc"):
        text += [f"feature {tag} {{", "  lookup sc_split;", "  lookup sc_ordinary;", f"}} {tag};"]
    return "\n".join(text)


def nested_k_caron(ttfont):
    """cv01: ǩ with the caron beside the ascender, for a font that has the glyph (stage 9h, font_patching_nestedcaron.py)."""
    if NESTED not in ttfont.getGlyphOrder():
        return ""
    return f"""feature cv01 {{
  cvParameters {{
    FeatUILabelNameID {{ name "Nested caron on k"; }};
    FeatUITooltipTextNameID {{ name "Caron beside the ascender, for Skolt Sami"; }};
    Character 0x01E9;
  }};
  sub {ttfont.getBestCmap()[0x01E9]} by {NESTED};
}} cv01;
"""


# The Vietnamese letters whose second accent stands beside or in the first, or (the tilde) in a drawing of its own above it
VIETNAMESE_PAIRS = "ẤẦẨẪẾỀỂỄỐỒỔỖẮẰẲẴấầẩẫếềểễốồổỗắằẳẵ"


def stacked_accents(ttfont):
    """cv02 (2026-12-31): the two accents of VIETNAMESE_PAIRS stacked, as the same accents are on other letters (î́ ĭ́), for texts
    in other languages. Each letter is split into the letter with its first accent and a mark, as ccmp does with ḗ (ccmp_split_lowercase).
    The lookup comes after ccmp's, so a capital gets the flat form of the mark here, but not of the hook, as in
    ccmp_capital_forms. Only for a patched font."""
    from .font_patching_stacking import CAP_FORMS

    if NESTED not in ttfont.getGlyphOrder():
        return ""
    cmap, rules = ttfont.getBestCmap(), []
    for char in VIETNAMESE_PAIRS:
        first, mark = unicodedata.normalize("NFD", char)[:2], ord(unicodedata.normalize("NFD", char)[2])
        second = CAP_FORMS[mark] if char.isupper() and mark != 0x309 else cmap[mark]
        rules.append(f"  sub {cmap[ord(char)]} by {cmap[ord(unicodedata.normalize('NFC', first))]} {second};   # {char}")
    characters = "\n".join(f"    Character 0x{ord(c):04X};" for c in VIETNAMESE_PAIRS)
    return f"""feature cv02 {{
  cvParameters {{
    FeatUILabelNameID {{ name "Stacked accents"; }};
    FeatUITooltipTextNameID {{ name "Circumflex or breve with a second accent above it, not the Vietnamese form"; }};
{characters}
  }};
""" + "\n".join(rules) + "\n} cv02;\n"


def gsub_feature_text(ttfont, font_key, ccmp_path=None):
    """The whole GSUB of `font_key` as feature text; `ccmp_path` replaces
    upstream's ccmp.fea (None: upstream's own, to rebuild the release's GSUB).
    With `ccmp_path`, the patch's own rule for ligatures followed by a mark
    (`_ligatures_before_marks`) goes in after liga.fea, before calt.fea."""
    defines = {"ITALIC"} if "italic" in font_key else set()
    replacements = {} if ccmp_path is None else {"ccmp.fea": Path(ccmp_path)}
    after = {} if ccmp_path is None else {"liga.fea": _LIGATURE_MARK_SLOT}
    out = []
    _preprocess(FEATURES_DIR / "gsub.fea", defines, replacements, out, after)
    if after:
        slot = out.index(_LIGATURE_MARK_SLOT)
        out[slot] = _ligatures_before_marks(ttfont, out[:slot])
    small_caps = small_cap_accents(ttfont, out) if after else ""
    variants = nested_k_caron(ttfont) + stacked_accents(ttfont) if after else ""   # after sc.fea, so that small capitals win
    return "\n".join(out) + "\n" + small_caps + "\n" + variants + "\n" + _line_feature(ttfont) + "\n"
