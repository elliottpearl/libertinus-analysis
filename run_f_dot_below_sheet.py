#!/usr/bin/env python3

from libertinus_analysis.f_dot_below_sheet import write_f_dot_below_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# Reads the patched fonts: run after run_patch_font.py.
# Writes fonts/*-patch-fdcounter.otf, fonts/*-patch-fdhalf.otf and tex/f_dot_below_test_sheet.tex;
# PDF: cd tex && xelatex f_dot_below_test_sheet.tex
stop_unless_again()
write_f_dot_below_sheet()
