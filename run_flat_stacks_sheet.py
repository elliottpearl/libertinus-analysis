#!/usr/bin/env python3

from libertinus_analysis.flat_stacks_sheet import write_sheet

# After run_patch_font.py: the second above mark on lowercase letters, ordinary (patch) vs flat, and the designer's double-accented letters
# vs composed ones -> fonts/*-flatstack.otf, tex/flat_stacks_test_sheet.tex
# PDF: cd tex && xelatex flat_stacks_test_sheet.tex
write_sheet()
