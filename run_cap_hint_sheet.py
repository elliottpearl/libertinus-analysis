#!/usr/bin/env python3

from libertinus_analysis.cap_hint_sheet import write_sheet

# After run_patch_font.py: the hints of P and R, released fonts against the patch
# -> tex/cap_hint_test_sheet.tex; PDF: cd tex && xelatex cap_hint_test_sheet.tex
write_sheet()
