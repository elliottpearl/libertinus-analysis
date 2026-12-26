#!/usr/bin/env python3

from libertinus_analysis.j_f_spacing_sheet import write_sheet

# After run_patch_font.py: semibold italic, the space after j and after f before a e o, released vs patch (approved 2026-12-26)
# -> tex/j_f_spacing_test_sheet.tex; PDF: cd tex && xelatex j_f_spacing_test_sheet.tex
write_sheet()
