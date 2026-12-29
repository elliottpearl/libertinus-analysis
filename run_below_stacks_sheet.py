#!/usr/bin/env python3

from libertinus_analysis.below_stacks_sheet import write_sheet

# After run_patch_font.py: two marks below a letter (stages 9a and 9d), released fonts and the patch against
# Gentium Plus and Noto Serif -> tex/below_stacks_test_sheet.tex
# PDF: cd tex && xelatex below_stacks_test_sheet.tex
write_sheet()
