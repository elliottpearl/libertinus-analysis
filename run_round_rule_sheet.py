#!/usr/bin/env python3

from libertinus_analysis.round_rule_sheet import write_round_rule_sheet

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-round.otf, *-patch-roundca.otf, *-patch-roundcand.otf and tex/round_rule_test_sheet.tex;
# PDF: cd tex && xelatex round_rule_test_sheet.tex
write_round_rule_sheet()
