#!/usr/bin/env python3

from libertinus_analysis.capital_stacks_sheet import write_sheet

# After run_patch_font.py: two above marks on capitals and ascenders (flat, the patch), and the designer's precomposed letters
# whose accents are not the flat drawings vs composed ones and Gentium Plus -> tex/capital_stacks_test_sheet.tex
# PDF: cd tex && xelatex capital_stacks_test_sheet.tex
write_sheet()
