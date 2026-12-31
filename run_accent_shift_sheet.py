#!/usr/bin/env python3

from libertinus_analysis.accent_shift_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# After run_patch_font.py: accents of precomposed letters moved sideways to the patched anchors (proposal)
# -> fonts/*-accentshift.otf, tex/accent_shift_test_sheet.tex; PDF: cd tex && xelatex accent_shift_test_sheet.tex
stop_unless_again()
write_sheet()
