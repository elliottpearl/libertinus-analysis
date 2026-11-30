"""
Auto-hinting with psautohint, the tool the Libertinus 7.051 release was hinted with.

The SFDs hold only the font-wide hint values (alignment zones, standard stems);
the stem hints of each glyph are worked out at build time. psautohint 2.4.0
gives the release's stems exactly. Its successor, AFDKO's otfautohint, gives
others. Hints do not change outlines, metrics or anchors.

psautohint is an old tool with an old fontTools, so it lives in its own
environment, .venv-psautohint (README-VENV.md).
"""

import subprocess
import tempfile
from pathlib import Path

import cffsubr
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

PSAUTOHINT = Path(__file__).resolve().parents[2] / ".venv-psautohint" / "bin" / "psautohint"
HINT_OPERATORS = {"hstem", "vstem", "hstemhm", "vstemhm", "hintmask"}


def hint_file(source, target, glyphs=None):
    """Hint an OTF: every glyph, or only those named (the others keep their hints)."""
    if not PSAUTOHINT.exists():
        raise FileNotFoundError(f"{PSAUTOHINT} not found; create .venv-psautohint (README-VENV.md)")
    command = [str(PSAUTOHINT), "-o", str(target), str(source)]
    if glyphs is not None:
        command[1:1] = ["-g", ",".join(glyphs)]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode or not Path(target).exists():
        raise RuntimeError(f"psautohint failed on {source}:\n{done.stderr[-2000:]}")


def unhinted_glyphs(path):
    """Names of the glyphs of an OTF file with an outline and no stem hints."""
    font = TTFont(path)
    font["CFF "].cff.desubroutinize()  # a subroutine cannot be read alone: hints before it set its mask lengths
    glyphset = font.getGlyphSet()
    strings = font["CFF "].cff.topDictIndex[0].CharStrings
    found = []
    for glyph in font.getGlyphOrder():
        pen = DecomposingRecordingPen(glyphset)
        glyphset[glyph].draw(pen)
        strings[glyph].decompile()
        if pen.value and not HINT_OPERATORS.intersection(t for t in strings[glyph].program if isinstance(t, str)):
            found.append(glyph)
    return found


def hint_new_glyphs(font):
    """A copy of `font` with hints on the glyphs that have none, and their names."""
    with tempfile.TemporaryDirectory() as tmp:
        plain, hinted = Path(tmp) / "plain.otf", Path(tmp) / "hinted.otf"
        font.save(plain)
        glyphs = unhinted_glyphs(plain)
        if glyphs:
            hint_file(plain, hinted, glyphs)
        # psautohint writes the CFF table without subroutines; put them back, as in the release.
        result = cffsubr.subroutinize(TTFont(hinted if glyphs else plain, lazy=False), keep_glyph_names=True)
        result.ensureDecompiled()
        return result, glyphs
