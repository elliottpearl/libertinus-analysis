#!/usr/bin/env python3

from libertinus_analysis.hook_clearance_sheet import write_hook_clearance_sheet

# Reads the patched fonts (run after run_patch_font.py); writes tex/hook_clearance_test_sheet.tex, no fonts.
# PDF: cd tex && xelatex hook_clearance_test_sheet.tex
write_hook_clearance_sheet()
