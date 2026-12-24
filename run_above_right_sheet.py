#!/usr/bin/env python3

from libertinus_analysis.above_right_sheet import write_above_right_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes tex/above_right_test_sheet.tex; PDF: cd tex && xelatex above_right_test_sheet.tex
write_above_right_sheet()
