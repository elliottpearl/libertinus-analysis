#!/usr/bin/env python3

from libertinus_analysis.small_cap_d_sheet import write_sheet

# After run_patch_font.py: the left serifs of semibold italic small-cap D, released and patched
# -> tex/small_cap_d_test_sheet.tex; PDF: cd tex && xelatex small_cap_d_test_sheet.tex
write_sheet()
