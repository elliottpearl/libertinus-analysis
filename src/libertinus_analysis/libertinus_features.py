"""
The complete GSUB feature text of a Libertinus Serif style.

Libertinus keeps its GSUB in feature files with C preprocessor lines
(sources/features/gsub.fea and the files it includes) and compiles them with
tools/build.py. data/fea/libertinus/ holds unmodified copies of those files
from release v7.051. `gsub_feature_text` puts them together as build.py does,
with the style's own data/fea/{style}/ccmp.fea in place of upstream's, and adds
the rule build.py generates for the overline and double low line (U+0305,
U+0332, whose width follows the letter's).
"""

import re
from pathlib import Path

FEATURES_DIR = Path("data/fea/libertinus")

_DIRECTIVE = re.compile(r"^\s*#(ifdef|ifndef|if|else|endif|define|include)\b\s*(.*?)\s*$")


def _preprocess(path, defines, replacements, out):
    """Append the lines of `path` to `out`, resolving the preprocessor lines.
    `replacements` maps an included file name to the path read in its place."""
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
            _preprocess(replacements.get(name, FEATURES_DIR / name), defines, replacements, out)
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


def gsub_feature_text(ttfont, font_key, ccmp_path=None):
    """The whole GSUB of `font_key` as feature text; `ccmp_path` replaces
    upstream's ccmp.fea (None: upstream's own, to rebuild the release's GSUB)."""
    defines = {"ITALIC"} if "italic" in font_key else set()
    replacements = {} if ccmp_path is None else {"ccmp.fea": Path(ccmp_path)}
    out = []
    _preprocess(FEATURES_DIR / "gsub.fea", defines, replacements, out)
    return "\n".join(out) + "\n" + _line_feature(ttfont) + "\n"
