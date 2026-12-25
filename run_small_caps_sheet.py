#!/usr/bin/env python3

from libertinus_analysis.small_caps_sheet import write_sheet

# After run_patch_font.py: the small capitals (kerning, widths of D and E, the bowl of P), released fonts vs the
# patch and STIX Two -> tex/small_caps_test_sheet.tex
# PDF: cd tex && xelatex small_caps_test_sheet.tex
write_sheet()
