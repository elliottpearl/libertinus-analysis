#!/usr/bin/env python3

from libertinus_analysis.spacing_sheet import write_sheet

# After run_patch_font.py: capitals spread, more kerned pairs, and the widths of W and of semibold italic's accented
# letters, released fonts vs the patch -> tex/spacing_test_sheet.tex
# PDF: cd tex && xelatex spacing_test_sheet.tex
write_sheet()
