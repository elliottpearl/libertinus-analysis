#!/usr/bin/env python3

from libertinus_analysis.anchor_grid_sheet import write_sheet

# After run_patch_font.py: A-Z in pairs aligned at their anchors, above and below, in four styles
# -> tex/anchor_grid_test_sheet.tex (no fonts); PDF: cd tex && xelatex anchor_grid_test_sheet.tex
write_sheet()
