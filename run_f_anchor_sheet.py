#!/usr/bin/env python3

from libertinus_analysis.f_anchor_sheet import write_f_anchor_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-f{apex,counter,upright,dot}.otf, fonts/*-patch-fb{stem,counter,upright}.otf and tex/f_anchor_test_sheet.tex;
# PDF: cd tex && xelatex f_anchor_test_sheet.tex
stop_unless_again()
write_f_anchor_sheet()
