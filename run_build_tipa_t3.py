"""
Writes data/tipa_t3.py: TIPA's T3 encoding, code -> TIPA command -> Unicode, keyed by the
character mutool reports for each TIPA glyph (run_pdf_combo_sheet.py decodes TIPA text with it).

    .venv/bin/python run_build_tipa_t3.py

Reads tipa's t3enc.def and tipa10.pfb and xunicode.sty from the TeX installation (kpsewhich).
"""
import re
import subprocess
from fontTools.t1Lib import T1Font
from fontTools.agl import toUnicode


def kpse(name):
    return subprocess.run(["kpsewhich", name], capture_output=True, text=True, check=True).stdout.strip()


T3, XU, PFB = kpse("t3enc.def"), kpse("xunicode.sty"), kpse("tipa10.pfb")
OUT = "data/tipa_t3.py"
code_cs = {}
for m in re.finditer(r"^\\DeclareText(Symbol|Accent)\{?\\(\w+)\}?\{T3\}\{(\d+)\}", open(T3).read(), re.M):
    code_cs.setdefault(int(m.group(3)), (m.group(2), m.group(1)))
cs_uni = {}
for m in re.finditer(r"^\\DeclareUTFcharacter\[\\UTFencname\]\{x([0-9A-Fa-f]+)\}\{\\(\w+)\}", open(XU).read(), re.M):
    cs_uni.setdefault(m.group(2), chr(int(m.group(1), 16)))
f = T1Font(PFB); f.parse(); enc = f.font["Encoding"]
# xunicode's choices that are not the IPA character TIPA draws
OVERRIDE = {"textgamma": "\u0263",    # TIPA G is the IPA gamma ɣ; xunicode maps it to capital Ɣ U+0194
            "textupsilon": "\u028A",  # TIPA U is the IPA upsilon ʊ; xunicode: capital Ʊ U+01B1
            "textrptr": "\u02C3",     # TIPA's right pointer is spacing, as its left (U+02C2); xunicode: combining U+0350
            "j": "\u0237",            # dotless j (code 26); its placeholder name has no standard Unicode
            }
rows, miss = [], []
for code in range(256):
    name = enc[code]
    if name == ".notdef":
        continue
    pdfchar = toUnicode(name)
    cs, kind = code_cs.get(code, (None, None))
    if cs:
        uni = OVERRIDE.get(cs, cs_uni.get(cs))
        if uni is None:
            miss.append((code, cs))
    else:
        # positions T3 leaves as in ASCII (lowercase letters, some punctuation)
        uni = chr(code) if 33 <= code < 127 and chr(code).isalpha() and chr(code).islower() else None
    rows.append((pdfchar, code, cs, kind, uni))
out = ['"""',
       "TIPA's T3 encoding, for reading TIPA text out of a PDF (run_pdf_combo_sheet.py).",
       "",
       "TIPA's Type 1 fonts (tipa8 ... tipa17, tipabx, tipasl, tipass, tipatt) carry a placeholder",
       "built-in encoding with Cork (T1) glyph names, and the PDFs have no ToUnicode for them, so",
       "mutool reports each TIPA glyph as the character of that placeholder name (':' for the length",
       "mark, '@' for schwa, '\"' for the primary stress). T3 = {mutool char: (T3 code, TIPA command,",
       "Unicode or None)}. Generated 2026-12-18 from tipa's t3enc.def (code -> command), xunicode.sty",
       "(command -> Unicode) and tipa10.pfb (code -> placeholder glyph name -> mutool char); lowercase",
       "a-z, which T3 leaves as in ASCII, map to themselves. None: no Unicode character (accents and",
       "TIPA-only symbols). Corrected from xunicode: G = ɣ (not Ɣ), U = ʊ (not Ʊ), the right pointer",
       "= ˃ (spacing, not U+0350). Left out: code 32 (\\textceltpal), which mutool reports as a",
       "space. Regenerate with run_build_tipa_t3.py.",
       '"""', "", "T3 = {"]
for pdfchar, code, cs, kind, uni in rows:
    if (cs is None and uni is None) or pdfchar in ("", " "):
        continue   # '' (no Unicode for the placeholder name); ' ' (code 32, \\textceltpal): indistinguishable from a space
    csname = ("\\" + cs) if cs else None
    out.append(f"    {pdfchar!r}: ({code}, {csname!r}, {uni!r}),"
               + (f"  # {kind.lower()}" if kind == "Accent" else ""))
out.append("}")
open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(rows), "codes;", sum(1 for r in rows if r[4]), "with Unicode; no Unicode:", miss)
print("duplicate mutool chars:", [c for c in set(r[0] for r in rows) if sum(1 for r in rows if r[0] == c) > 1])
