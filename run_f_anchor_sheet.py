#!/usr/bin/env python3

from libertinus_analysis.f_anchor_sheet import write_f_anchor_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-f{apex,counter,upright,dot}.otf, fonts/*-patch-fb{stem,counter,upright}.otf and tex/f_anchor_test_sheet.tex;
# PDF: cd tex && xelatex f_anchor_test_sheet.tex
write_f_anchor_sheet()
