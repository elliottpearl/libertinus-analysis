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

Building a style takes about 10 s, most of it hinting, and the patch of one style reads up to
four, so each built font is kept in .cache/source_fonts/ (gitignored). Its file name has a hash
of everything the build reads: the SFD, the feature files, the build script, this module and
font_hinting.py, and the versions of the tools. A change to any of them builds the font again.
LIBERTINUS_CACHE=off neither reads nor writes the cache; deleting the folder is safe.

Set the source with the environment variable LIBERTINUS_SOURCE, or
set_source() before the first font is opened. "sfd" needs the packages of the
"sfd" extra in pyproject.toml.
"""

import datetime
import hashlib
import importlib.metadata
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
from .font_hinting import PSAUTOHINT, hint_file

STYLES = ("regular", "italic", "semibold", "semibold_italic")
BUILD_SCRIPT = Path("data/libertinus_build/build.py")
FEATURES = Path("data/fea/libertinus/gsub.fea")

CACHE = Path(__file__).resolve().parents[2] / ".cache" / "source_fonts"
BUILD_PACKAGES = ("fonttools", "cffsubr", "ufo2ft", "ufoLib2", "sfdLib", "pcpp")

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


def _cache_path(font_key):
    """The cached font's path, named by a hash of all that its build reads."""
    digest = hashlib.sha256()
    here = Path(__file__).resolve().parent
    files = [FONTS[font_key]["path"].with_suffix(".sfd"), BUILD_SCRIPT, *sorted(FEATURES.parent.glob("*.fea")),
             here / "font_source.py", here / "font_hinting.py"]
    for path in files:
        data = Path(path).read_bytes()
        digest.update(f"{Path(path).name} {len(data)}\n".encode() + data)
    versions = [f"{name} {importlib.metadata.version(name)}" for name in BUILD_PACKAGES]
    hinter = sorted(p.name for p in PSAUTOHINT.parents[1].glob("lib/python*/site-packages/*.dist-info"))
    digest.update(repr((versions, hinter, datetime.date.today().year)).encode())  # build.py writes the year
    return CACHE / f"{font_key}-{digest.hexdigest()[:20]}.otf"


@lru_cache(maxsize=None)
def _built_bytes(font_key):
    if os.environ.get("LIBERTINUS_CACHE") == "off":
        return _build(font_key)
    path = _cache_path(font_key)
    if path.exists():
        return path.read_bytes()
    data = _build(font_key)
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=CACHE, suffix=".tmp", delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, path)  # whole or not at all, if two processes build it at once
    for old in CACHE.glob(f"{font_key}-*.otf"):
        if old != path and old.name[len(font_key) + 1:-4].isalnum():
            old.unlink(missing_ok=True)
    return data


def prepare_source(font_key):
    """Build a style into the cache if it is not there."""
    if _source == "sfd":
        _built_bytes(font_key)


def _build(font_key):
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
