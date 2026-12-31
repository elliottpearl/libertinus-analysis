#!/usr/bin/env python3

from libertinus_analysis.bd_anchor_sheet import write_bd_anchor_sheet
from libertinus_analysis.record_script import stop_unless_again

# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-bdmid.otf, fonts/*-patch-bdext.otf and tex/bd_anchor_test_sheet.tex;
# PDF: cd tex && xelatex bd_anchor_test_sheet.tex
stop_unless_again()
write_bd_anchor_sheet()
