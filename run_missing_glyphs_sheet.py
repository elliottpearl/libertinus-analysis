#!/usr/bin/env python3

import sys

from libertinus_analysis.missing_glyphs import build_drafts, write_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-draft.otf and tex/missing_glyphs_test_sheet.tex;
# PDF: cd tex && xelatex missing_glyphs_test_sheet.tex
# --accept Ɍ ⱻ: replace the approved outlines of these letters, which are otherwise kept
# where the recipe now gives another one.
args = sys.argv[1:]
if args and (args[0] != "--accept" or len(args) == 1):
    sys.exit("usage: run_missing_glyphs_sheet.py [--accept LETTER ...]")
notes, checks, status = build_drafts(accept=set("".join(args[1:])))
print(write_sheet(notes, checks, status))
