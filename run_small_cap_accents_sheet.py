#!/usr/bin/env python3

from libertinus_analysis.small_cap_accents_sheet import write_sheet

# After run_patch_font.py: the accented small capitals that were missing (stage 9g), beside the designer's own,
# in four styles -> tex/small_cap_accents_test_sheet.tex
# PDF: cd tex && xelatex small_cap_accents_test_sheet.tex
print(write_sheet())
