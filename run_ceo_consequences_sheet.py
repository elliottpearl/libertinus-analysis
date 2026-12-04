#!/usr/bin/env python3

from libertinus_analysis.ceo_consequences_sheet import write_ceo_consequences_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-ceoall.otf and tex/ceo_consequences_test_sheet.tex;
# PDF: cd tex && xelatex ceo_consequences_test_sheet.tex
write_ceo_consequences_sheet()
