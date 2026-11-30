"""
Where the patch reads the original Libertinus fonts from.

    "sfd"   (the default) built in memory from fonts/LibertinusSerif-*.sfd and
            data/fea/libertinus with Libertinus's own build script
            (data/libertinus_build/build.py, unmodified, v7.051), hinted with
            psautohint as the release was (font_hinting.py), and given the
            release's metadata
    "otf"   the released 7.051 OTFs in fonts/

The two give the same outlines, metrics, anchors, kerning, GSUB and hint stems
(see run_check_sfd_build.py). The built font is never written to fonts/; only
the patched font is saved, under its own name.

Set the source with the environment variable LIBERTINUS_SOURCE, or
set_source() before the first font is opened. "sfd" needs the packages of the
"sfd" extra in pyproject.toml.
"""

import importlib.util
import os
import tempfile
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import cffsubr
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program

from .font_context import FONTS
from .font_hinting import hint_file

STYLES = ("regular", "italic", "semibold", "semibold_italic")
BUILD_SCRIPT = Path("data/libertinus_build/build.py")
FEATURES = Path("data/fea/libertinus/gsub.fea")

_source = os.environ.get("LIBERTINUS_SOURCE", "sfd")

# What Fontship sets after build.py, as in the 7.051 release.
RELEASE = "7.051"
RELEASE_NAMES = {
    0: "Copyright © 2012-2024 The Libertinus Project Authors.",
    5: f"Version {RELEASE};RELEASE",
    13: ("This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is "
         "available with a FAQ at: https://openfontlicense.org"),
    14: "https://openfontlicense.org",
}


def set_source(source):
    global _source
    if source not in ("otf", "sfd"):
        raise ValueError(f"unknown font source: {source}")
    _source = source


def get_source():
    return _source


def open_original(font_key):
    """A fresh TTFont of an original style; any other key of FONTS is read from its file."""
    if _source not in ("otf", "sfd"):
        raise ValueError(f"LIBERTINUS_SOURCE must be otf or sfd, not {_source}")
    if font_key in STYLES and _source == "sfd":
        return TTFont(BytesIO(_built_bytes(font_key)))
    return TTFont(FONTS[font_key]["path"])


@lru_cache(maxsize=None)
def _built_bytes(font_key):
    spec = importlib.util.spec_from_file_location("libertinus_build", BUILD_SCRIPT)
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)

    sfd = FONTS[font_key]["path"].with_suffix(".sfd")
    with tempfile.TemporaryDirectory() as tmp:
        built, hinted = Path(tmp) / "built.otf", Path(tmp) / "hinted.otf"
        build.Font(str(sfd), str(FEATURES)).generate(str(built))
        hint_file(built, hinted)
        font = cffsubr.subroutinize(TTFont(hinted, lazy=False), keep_glyph_names=True)  # as the release
        _set_release_metadata(font)
        out = BytesIO()
        font.save(out)
    return out.getvalue()


def _set_release_metadata(font):
    font["head"].fontRevision = float(RELEASE)
    for name_id, text in RELEASE_NAMES.items():
        for record in font["name"].names:
            if record.nameID == name_id:
                record.string = text
    top = font["CFF "].cff.topDictIndex[0]
    top.Copyright = RELEASE_NAMES[0].replace("©", "Copyright")
    if top.rawDict.get("Notice") == "":
        del top.rawDict["Notice"]
        top.__dict__.pop("Notice", None)

    gasp = newTable("gasp")
    gasp.version, gasp.gaspRange = 1, {0xFFFF: 15}
    font["gasp"] = gasp
    prep = newTable("prep")
    prep.program = Program()
    prep.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    font["prep"] = prep
