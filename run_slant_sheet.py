#!/usr/bin/env python3

from libertinus_analysis.slant_sheet import write_sheet

# After run_patch_font.py: the small capitals of semibold italic brought to the slant of the others, and the construction of capital Ŋ
# -> tex/slant_test_sheet.tex (no fonts); PDF: cd tex && xelatex slant_test_sheet.tex
write_sheet()
