#!/usr/bin/env python3

from libertinus_analysis.kerning_sheet import write_sheet

# After run_patch_font.py: the kerning of stage 9e vs the released fonts and STIX Two, four styles -> tex/kerning_test_sheet.tex
# PDF: cd tex && xelatex kerning_test_sheet.tex
write_sheet()
