#!/usr/bin/env python3

from libertinus_analysis.rounded_letter_rule_sheet import write_rounded_letter_rule_sheet

# Reads the patched fonts (run after run_patch_font.py) and the comparison fonts (Brill in memory only);
# writes tex/rounded_letter_rule_test_sheet.tex, no fonts. PDF: cd tex && xelatex rounded_letter_rule_test_sheet.tex
write_rounded_letter_rule_sheet()
