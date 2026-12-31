#!/usr/bin/env python3

from libertinus_analysis.round_rule_sheet import write_round_rule_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-round{,ca,cand,ext,extin,extmean}.otf and tex/round_rule_test_sheet.tex;
# PDF: cd tex && xelatex round_rule_test_sheet.tex
stop_unless_again()
write_round_rule_sheet()
