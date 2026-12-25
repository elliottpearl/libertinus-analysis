#!/usr/bin/env python3

from libertinus_analysis.odd_letters_sheet import write_sheet

# After run_patch_font.py: the letters rebuilt or moved in stage 2b, released vs patch -> tex/odd_letters_test_sheet.tex
# PDF: cd tex && xelatex odd_letters_test_sheet.tex
write_sheet()
