#!/usr/bin/env python3

from libertinus_analysis.round_capitals_sheet import write_round_capitals_sheet

# Reads the patched and original fonts (run after run_patch_font.py) and the comparison fonts (Brill in memory
# only); writes tex/round_capitals_test_sheet.tex, no fonts. PDF: cd tex && xelatex round_capitals_test_sheet.tex
write_round_capitals_sheet()
