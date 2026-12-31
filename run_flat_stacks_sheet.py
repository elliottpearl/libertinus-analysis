#!/usr/bin/env python3

from libertinus_analysis.flat_stacks_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# After run_patch_font.py: the second above mark on lowercase letters, ordinary (patch) vs flat, and the designer's double-accented letters
# vs composed ones -> fonts/*-flatstack.otf, tex/flat_stacks_test_sheet.tex
# PDF: cd tex && xelatex flat_stacks_test_sheet.tex
stop_unless_again()
write_sheet()
