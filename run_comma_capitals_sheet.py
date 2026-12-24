#!/usr/bin/env python3

from libertinus_analysis.comma_capitals_sheet import write_comma_capitals_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes tex/comma_capitals_test_sheet.tex; PDF: cd tex && xelatex comma_capitals_test_sheet.tex
write_comma_capitals_sheet()
