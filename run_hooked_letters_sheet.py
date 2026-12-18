#!/usr/bin/env python3

from libertinus_analysis.hooked_letters_sheet import write_hooked_letters_sheet

# Reads the patched fonts (run after run_patch_font.py); writes tex/hooked_letters_test_sheet.tex, no fonts.
# PDF: cd tex && xelatex hooked_letters_test_sheet.tex
write_hooked_letters_sheet()
