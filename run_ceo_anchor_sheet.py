#!/usr/bin/env python3

from libertinus_analysis.ceo_anchor_sheet import write_ceo_anchor_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-ceo{rec,flat}.otf and tex/ceo_anchor_test_sheet.tex;
# PDF: cd tex && xelatex ceo_anchor_test_sheet.tex
write_ceo_anchor_sheet()
