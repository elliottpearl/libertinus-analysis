#!/usr/bin/env python3

from libertinus_analysis.accent_shift_sheet import write_sheet

# After run_patch_font.py: accents of precomposed letters moved sideways to the patched anchors (proposal)
# -> fonts/*-accentshift.otf, tex/accent_shift_test_sheet.tex; PDF: cd tex && xelatex accent_shift_test_sheet.tex
write_sheet()
