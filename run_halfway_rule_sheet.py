#!/usr/bin/env python3

from libertinus_analysis.halfway_rule_sheet import write_halfway_rule_sheet

# Reads the patched fonts (run after run_patch_font.py) and the comparison fonts (Brill in memory only);
# writes tex/halfway_rule_test_sheet.tex, no fonts. PDF: cd tex && xelatex halfway_rule_test_sheet.tex
write_halfway_rule_sheet()
