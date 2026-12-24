#!/usr/bin/env python3

from libertinus_analysis.corner_sheet import write_corner_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes tex/corner_test_sheet.tex; PDF: cd tex && xelatex corner_test_sheet.tex (twice, longtable)
write_corner_sheet()
