#!/usr/bin/env python3

from libertinus_analysis.source_fixes_sheet import write_sheet

# After run_patch_font.py: the left side of semibold italic's accented letters (stage 2b) and the errors of the SFD
# sources (stage 2), released fonts vs the patch -> tex/source_fixes_test_sheet.tex
# PDF: cd tex && xelatex source_fixes_test_sheet.tex
write_sheet()
