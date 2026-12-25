"""
Base + combining mark combinations in the TeX sources of LangSci's books and in Glossa
XML files, and how the original and patched fonts handle each one.

    .venv/bin/python run_count_combos.py        (from the repo root, after run_patch_font.py)

Reads ../raw_texfiles (github.com/langsci/raw_texfiles, read-only) and
tex/proofreading/glossa/*.xml; writes data/combo_counts.tsv (every combination) and
COMBO-COUNTS.md (the summary). The sources themselves are not copied, except one sample
word per combination.

Counting. A combination is a letter and the marks after it, in NFC, so a + U+0301 is the
letter á and is not listed; a precomposed letter is listed only if a font has to build it
from parts. Comments are dropped; accent macros (\\'e, \\v{s}, \\textsubring{n}, TIPA's
\\s{n}, \\r*{n}, \\|[{t}) and the letters inside \\textipa are converted to Unicode. A one-letter macro that a book
defines itself (\\newcommand{\\v}) is not read as an accent there. Rank by BOOKS: one
dictionary can hold tens of thousands of a combination. To limit double counting, a file
identical to one already read is skipped, and so is a line repeated within a book.
Not known from the source: the style (roman, italic, bold), so every combination is
tested in all four; whether a file is really part of the published book.

Testing. Each combination is shaped with HarfBuzz. "missing": a character has no glyph.
"unanchored": a mark has no mark-to-base anchor on the shaped base. "overlap": the ink of
a mark overlaps the base or another mark by more than MIN_OVERLAP square units (not
tested for marks that are meant to touch, TOUCHING). A combination with a tie bar or other
double mark (DOUBLE) is only tested for missing glyphs: they are placed without an anchor.
Overlap is a hint for the eye, not a verdict; a mark that is badly placed but clear is
not detected.
"""
import hashlib
import html
import re
import sys
import unicodedata as ud
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path[:0] = ["src", "."]
from data.tipa_t3 import T3  # noqa: E402

TEX = Path("../raw_texfiles")
XML = Path("tex/proofreading/glossa")
WORKERS = 6
STYLES = ("regular", "italic", "semibold", "semibold_italic")
SHORT = {"regular": "R", "italic": "I", "semibold": "S", "semibold_italic": "SI"}
MIN_OVERLAP = 200
MIN_BOOKS = 3          # in the summary's tables
SKIP_DIR = re.compile(r"^(lsp-?|langsci|skeleton)$|\.lsp$", re.I)
TOUCHING = {0x031B, 0x0321, 0x0322, 0x0327, 0x0328, *range(0x0334, 0x0339)}
DOUBLE = {*range(0x035C, 0x0363), 0x1DCD, 0x1DFC}

# --- 1. TeX -> Unicode -------------------------------------------------------

ACCENT = {"'": 0x301, "`": 0x300, "^": 0x302, "~": 0x303, '"': 0x308, "=": 0x304, ".": 0x307,
          "v": 0x30C, "u": 0x306, "r": 0x30A, "H": 0x30B, "c": 0x327, "k": 0x328, "d": 0x323, "b": 0x331,
          "s": 0x329, "textsubring": 0x325, "textsyllabic": 0x329, "textsubbridge": 0x32A,
          "textinvsubbridge": 0x33A, "textsubsquare": 0x33B, "textsubtilde": 0x330, "textsubumlaut": 0x324,
          "textsubwedge": 0x32C, "textsubbar": 0x331, "textsubdot": 0x323, "textsubgrave": 0x316,
          "textsubacute": 0x317, "textsubcircum": 0x32D, "textsubarch": 0x32F, "textsublhalfring": 0x31C,
          "textsubrhalfring": 0x339, "textsubplus": 0x31F, "textraising": 0x31D, "textlowering": 0x31E,
          "textadvancing": 0x318, "textretracting": 0x319, "textseagull": 0x33C, "textovercross": 0x33D,
          "textsuperimposetilde": 0x334, "textdoublegrave": 0x30F, "textpolhook": 0x328}
STAR = {"'": 0x317, "`": 0x316, "^": 0x32D, "~": 0x330, '"': 0x324, "=": 0x331, ".": 0x323,
        "v": 0x32C, "u": 0x32E, "r": 0x325, "H": 0x30F}
OMNI = {"[": 0x32A, "]": 0x33A, "(": 0x31C, ")": 0x339, "+": 0x31F, "'": 0x31D, "`": 0x31E, "<": 0x318,
        ">": 0x319, "x": 0x33D, "m": 0x33C}
SYMBOL = {cs[1:]: u for _, cs, u in T3.values() if u and cs and re.fullmatch(r"\\text[a-zA-Z]+", cs)}
TIPA_KEY = {chr(code): u for code, _, u in T3.values() if u and (chr(code).isupper() or chr(code) in "0123456789@&?") and code < 127}
TIPA_ESC = {":": dict(zip("tdnlszr", "ʈɖɳɭʂʐɽ")), "!": dict(zip("bdgGj", "ɓɗɠʛʄ")),
            ";": dict(zip("BGHLNR", "ʙɢʜʟɴʀ")), "*": dict(zip("rktw", "ɹʞʇʍ"))}

ARG = r"\s*(?:\{\s*([^\\{}]+?)\s*\}|([^\W\d_]))"
SYM_ACC = re.compile(r"\\(['`^~\"=.])(\*?)" + ARG)
OMNI_ACC = re.compile(r"\\\|([\[\]()+'`<>xm])" + ARG)
LET_ACC = re.compile(r"\\([vurHcbkds])(\*?)(?:(?<=\*)\s*|\s+|(?=\{))(?:\{\s*([^\\{}]+?)\s*\}|([^\W\d_]))")
CMD_ACC = re.compile(r"\\(text[a-z]+)(?:\s+|(?=\{))(?:\{\s*([^\\{}]+?)\s*\}|([^\W\d_]))")
SYM = re.compile(r"\\(text[a-zA-Z]+)(?:\{\}|\s+|(?![a-zA-Z]))")
DOTLESS = re.compile(r"\\([ij])(?:\{\}|\s+|(?![a-zA-Z]))")
GROUPED = re.compile(r"\{([^\W\d_][\u0300-\u036f]*)\}")
DEFINED = re.compile(r"\\(?:(?:re|provide)?newcommand|renewcommand|DeclareRobustCommand|providecommand|def|let)\*?\s*\{?\\([a-zA-Z])(?![a-zA-Z])")
COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
TIPA_CMD = re.compile(r"\\textipa\s*\{")
MARKS = r"[\u0300-\u034e\u0350-\u036f\u1ab0-\u1aff\u1dc0-\u1dff\u20d0-\u20f0\ufe20-\ufe2f]"
COMBO = re.compile(rf"([^\W\d_]|[\u25cc\u00a0]){MARKS}+|[\u0180-\u024f\u1e00-\u1eff]")
WORDCH = rf"(?:[^\W_]|{MARKS}|[ʼ’\-])"


def put(arg, mark):
    """arg with the mark after its first letter's own marks."""
    m = re.match(rf"([^\W\d_])({MARKS}*)", arg)
    if not m:
        return None
    base = {"ı": "i", "ȷ": "j"}.get(m[1], m[1]) if ud.combining(chr(mark)) == 230 else m[1]
    return base + m[2] + chr(mark) + arg[m.end():]


def tipa(s):
    """\\textipa{...} with TIPA's keyboard letters as Unicode (left alone if it holds Unicode already)."""
    out, i = [], 0
    for m in TIPA_CMD.finditer(s):
        if m.start() < i:
            continue
        depth, j = 1, m.end()
        while j < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            j += 1
        body = s[m.end():j - 1]
        if body.isascii():
            def key(t):
                t = t[0]
                if t[0] == "\\":
                    return TIPA_ESC.get(t[1], {}).get(t[2:], t) if len(t) == 3 else t
                return TIPA_KEY.get(t, t)
            body = re.sub(r"\\\|.|\\[:!;*][a-zA-Z]|\\[a-zA-Z]+|\\.|[^\\]", key, body)
        out += [s[i:m.start()], body]
        i = j
    return "".join(out) + s[i:]


def untex(s, own):
    s = s.replace("\\\\", "\n")
    s = tipa(s)
    s = SYM.sub(lambda m: SYMBOL.get(m[1], m[0]), s)
    s = DOTLESS.sub(lambda m: {"i": "ı", "j": "ȷ"}[m[1]], s)

    def acc(table, name, star, arg, whole):
        mark = (STAR if star else table).get(name)
        return (put(arg, mark) if mark and name not in own else None) or whole
    for _ in range(4):      # nested accents, inner first
        t = GROUPED.sub(r"{\1}", s)
        t = SYM_ACC.sub(lambda m: acc(ACCENT, m[1], m[2], m[3] or m[4], m[0]), t)
        t = OMNI_ACC.sub(lambda m: acc(OMNI, m[1], "", m[2] or m[3], m[0]), t)
        t = LET_ACC.sub(lambda m: acc(ACCENT, m[1], m[2], m[3] or m[4], m[0]), t)
        t = CMD_ACC.sub(lambda m: acc(ACCENT, m[1], "", m[2] or m[3], m[0]), t)
        if t == s:
            break
        s = t
    return s


def scan(text, counts, sample):
    text = text.replace("\u034f", "")
    for m in COMBO.finditer(text):
        k = ud.normalize("NFC", m[0])
        if len(k) == 1 and (ord(k) < 0x180 or not ud.decomposition(k)):
            continue
        counts[k] += 1
        if k not in sample:
            a, b = max(0, m.start() - 25), m.end() + 25
            left = re.search(rf"{WORDCH}*$", text[a:m.start()])[0]
            sample[k] = ud.normalize("NFC", left + m[0] + re.match(rf"{WORDCH}*", text[m.end():b])[0])


def read_source(job):
    """(source, counts, samples) of one book or article."""
    name, files = job
    counts, sample = Counter(), {}
    if name.startswith("glossa"):
        body = Path(files[0]).read_text(encoding="utf8", errors="replace")
        scan(html.unescape(re.sub(r"<[^>]+>", "", body)), counts, sample)
        return name, counts, sample
    texts = []
    for f in files:
        b = Path(f).read_bytes()
        try:
            texts.append(b.decode("utf8"))
        except UnicodeDecodeError:
            texts.append(b.decode("latin1"))
    own = set().union(*(DEFINED.findall(t) for t in texts))
    seen = set()
    for t in texts:
        keep = []
        t = re.sub(r"\\begin\{tabbing\}.*?\\end\{tabbing\}", "", t, flags=re.S)   # \= \' \` are tab stops there
        for line in t.splitlines():
            if line.isascii() and "\\" not in line:
                continue
            line = COMMENT.sub(r"\1", line).strip()
            if not line or (len(line) >= 15 and line in seen):
                continue
            seen.add(line)
            keep.append(line)
        scan(untex("\n".join(keep), own), counts, sample)
    return name, counts, sample


def jobs():
    seen, out, skipped = set(), [], 0
    for d in sorted((p for p in TEX.iterdir() if p.name.isdigit()), key=lambda p: int(p.name)):
        files = []
        for f in sorted(d.rglob("*.tex")):
            if any(SKIP_DIR.search(x) for x in f.relative_to(d).parts[:-1]):
                continue
            h = hashlib.md5(f.read_bytes()).digest()
            if h in seen:
                skipped += 1
                continue
            seen.add(h)
            files.append(str(f))
        if files:
            out.append((d.name, files))
    print(f"{len(out)} books, {sum(len(f) for _, f in out)} files ({skipped} identical copies skipped)")
    out += [(f.stem, [str(f)]) for f in sorted(XML.glob("*.xml"))]
    return sorted(out, key=lambda j: -sum(Path(f).stat().st_size for f in j[1]))   # largest first


# --- 2. shape ----------------------------------------------------------------

_font = {}


def load(key):
    if key not in _font:
        import uharfbuzz as hb
        from fontTools.ttLib import TTFont
        from libertinus_analysis.font_context import FONTS
        p = str(FONTS[key]["path"])
        tt = TTFont(p)
        m2b = []
        for lk in tt["GPOS"].table.LookupList.Lookup:
            for st in lk.SubTable:
                st = getattr(st, "ExtSubTable", st)
                if st.LookupType == 4:
                    marks = {g: r.Class for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord)}
                    bases = {g: {i for i, a in enumerate(r.BaseAnchor) if a}
                             for g, r in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord)}
                    m2b.append((marks, bases))
        _font[key] = (hb.Font(hb.Face(hb.Blob.from_file_path(p))), m2b, tt.getGlyphSet(), {})
    return _font[key]


def ink(key, glyph, dx, dy):
    import pathops
    from fontTools.pens.transformPen import TransformPen
    p = pathops.Path()
    gs = load(key)[2]
    gs[glyph].draw(TransformPen(p.getPen(glyphSet=gs), (1, 0, 0, 1, dx, dy)))
    return p


def overlap(a, b):
    import pathops
    A, B = a.bounds, b.bounds
    if A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1]:
        return 0
    return abs(pathops.op(a, b, pathops.PathOp.INTERSECTION).area)


def test(key, combo):
    """"ok", "missing", "unanchored" or "overlap"."""
    import uharfbuzz as hb
    font, m2b, _, _ = load(key)
    buf = hb.Buffer()
    buf.add_str(combo)
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    out, pen = [], 0
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((i.codepoint, font.glyph_to_string(i.codepoint), pen + p.x_offset, p.y_offset))
        pen += p.x_advance
    if any(g[0] == 0 for g in out):
        return "missing"
    base = out[0][1]
    cps = [ord(c) for c in ud.normalize("NFD", combo)[1:]]
    if any(c in DOUBLE for c in cps):
        return "ok"      # tie bars etc. need no anchor: drawn to span two letters from the first one's advance
    for _, g, _, _ in out[1:]:
        if not any(g in marks and marks[g] in bases.get(base, ()) for marks, bases in m2b):
            return "unanchored"
    if len(out) > 1 and not any(c in TOUCHING for c in cps):
        paths = [ink(key, g, x, y) for _, g, x, y in out]
        for i, a in enumerate(paths):
            if any(overlap(a, b) > MIN_OVERLAP for b in paths[i + 1:]):
                return "overlap"
    return "ok"


def test_chunk(combos):
    return {c: {k: test(k, c) for s in STYLES for k in (s, s + "_patch")} for c in combos}


# --- 3. report ---------------------------------------------------------------

def cps(s):
    return " ".join(f"{ord(c):04X}" for c in s)


def group(c):
    b = ud.normalize("NFD", c)[0]
    if b in "\u00a0\u25cc":
        return "carrier"
    n = ud.name(b, "")
    if n.startswith("LATIN") or 0x250 <= ord(b) <= 0x2FF or b in "βθχ":
        return "latin"
    return n.split()[0].lower() if n else "unknown"


def main():
    todo = jobs()
    with ProcessPoolExecutor(WORKERS) as ex:
        total, books, arts, sample = Counter(), defaultdict(set), defaultdict(set), {}
        for name, counts, smp in ex.map(read_source, todo):
            for k, n in counts.items():
                total[k] += n
                (arts if name.startswith("glossa") else books)[k].add(name)
                sample.setdefault(k, (smp[k], name))
        keys = sorted(total)
        res = {}
        for r in ex.map(test_chunk, [keys[i::WORKERS * 4] for i in range(WORKERS * 4)]):
            res.update(r)
    # a precomposed letter that every font has is not a combination
    keys = [k for k in keys if len(k) > 1 or any(v != "ok" for v in res[k].values())]
    keys.sort(key=lambda k: (-len(books[k]), -total[k], k))

    def bad(k, suffix, what=None):
        return [SHORT[s] for s in STYLES if (res[k][s + suffix] == what if what else res[k][s + suffix] != "ok")]
    with open("data/combo_counts.tsv", "w", encoding="utf8") as f:
        print("combo", "codepoints", "script", "books", "articles", "n", *STYLES, *(s + "_patch" for s in STYLES),
              "sample", "source", sep="\t", file=f)
        for k in keys:
            print(k, cps(k), group(k), len(books[k]), len(arts[k]), total[k], *(res[k][s] for s in STYLES),
                  *(res[k][s + "_patch"] for s in STYLES), *sample[k], sep="\t", file=f)

    latin = [k for k in keys if group(k) == "latin"]
    L = ["# Base + mark combinations in LangSci's books and Glossa articles", "",
         "Generated by `run_count_combos.py`; do not edit. Method and limits are in its docstring; every "
         "combination is in `data/combo_counts.tsv`. Styles: R regular, I italic, S semibold, SI semibold italic.", "",
         f"{sum(not n.startswith('glossa') for n, _ in todo)} books, {sum(n.startswith('glossa') for n, _ in todo)} "
         f"articles; {len(latin)} different combinations on Latin and IPA letters, {sum(total[k] for k in latin)} "
         f"occurrences; {sum(len(books[k]) >= MIN_BOOKS for k in latin)} combinations are in {MIN_BOOKS} books or more.", "",
         "| Result | Font | R | I | S | SI |", "|---|---|---|---|---|---|"]
    for what in ("missing", "unanchored", "overlap"):
        for suf, lab in (("", "original"), ("_patch", "patched")):
            cells = []
            for s in STYLES:
                ks = [k for k in latin if res[k][s + suf] == what]
                cells.append(f"{len(ks)} ({sum(len(books[k]) >= MIN_BOOKS for k in ks)})")
            L.append(f"| {what} | {lab} | " + " | ".join(cells) + " |")
    L += ["", f"Combinations (in brackets: those in {MIN_BOOKS} books or more).", ""]

    def table(title, ks, what):
        L.extend([f"## {title}", ""])
        if not ks:
            L.extend(["None.", ""])
            return
        L.extend(["| Combo | Code points | Books | Articles | n | Patched | Original | Sample | Source |",
                  "|---|---|---|---|---|---|---|---|---|"])
        for k in ks:
            L.append(f"| {k} | {cps(k)} | {len(books[k])} | {len(arts[k])} | {total[k]} | {' '.join(bad(k, '_patch', what))} | "
                     f"{' '.join(bad(k, '', what)) or 'ok'} | {sample[k][0]} | {sample[k][1]} |")
        L.append("")
    often = [k for k in latin if len(books[k]) >= MIN_BOOKS or arts[k]]
    for what, title in (("missing", "Patched fonts: a character is missing"),
                        ("unanchored", "Patched fonts: a mark has no anchor"),
                        ("overlap", "Patched fonts: marks overlap (check by eye)")):
        table(f"{title} ({MIN_BOOKS} books or more, or a Glossa article)", [k for k in often if bad(k, "_patch", what)], what)
    L.extend(["## Most widespread combinations", "", "| Combo | Code points | Books | n | Patched |", "|---|---|---|---|---|"])
    for k in latin[:60]:
        st = "; ".join(f"{w} {' '.join(bad(k, '_patch', w))}" for w in ("missing", "unanchored", "overlap") if bad(k, "_patch", w))
        L.append(f"| {k} | {cps(k)} | {len(books[k])} | {total[k]} | {st or 'ok'} |")
    other = Counter()
    for k in keys:
        if group(k) != "latin":
            other[group(k)] += total[k]
    L.extend(["", "Other bases, in the TSV only: " + ", ".join(f"{g} {n}" for g, n in other.most_common()) + ".", ""])
    Path("COMBO-COUNTS.md").write_text("\n".join(L), encoding="utf8")
    print("\n".join(L[4:18]))


if __name__ == "__main__":
    # the converter on known input
    for src, want in ((r"\'{e} \v{s} \'\i", "é š í"), (r"\textsubring{n}\'{\~a} x\\ 'a", "n̥ã́ x\n 'a"),
                      (r"\textipa{\s{n}@ \r*{l} \|[{t} E}", "n̩ə l̥ t̪ ɛ"), (r"\textschwa\ \d{o}\c c", "ə\\ ọç"),
                      (r"{\'{e}}t \vspace{a} \chapter{b}", "{é}t \\vspace{a} \\chapter{b}")):
        got = ud.normalize("NFC", untex(src, set()))
        assert got == ud.normalize("NFC", want), (src, got, want)
    main()
