#!/usr/bin/env python3

from libertinus_analysis.bd_anchor_sheet import write_bd_anchor_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-bdmid.otf, fonts/*-patch-bdext.otf and tex/bd_anchor_test_sheet.tex;
# PDF: cd tex && xelatex bd_anchor_test_sheet.tex
write_bd_anchor_sheet()
