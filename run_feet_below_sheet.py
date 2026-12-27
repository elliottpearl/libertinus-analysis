#!/usr/bin/env python3

from libertinus_analysis.feet_below_sheet import write_sheet

# After run_patch_font.py: marks below the letters that stand on two feet (R K A H X N h k n), in four styles; proposes N in the italics
# -> fonts/*-feetbelow.otf, tex/feet_below_test_sheet.tex; PDF: cd tex && xelatex feet_below_test_sheet.tex
write_sheet()
