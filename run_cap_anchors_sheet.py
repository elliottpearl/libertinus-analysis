#!/usr/bin/env python3

from libertinus_analysis.cap_anchors_sheet import write_above_sheet, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# After run_patch_font.py. PDF: cd tex && xelatex cap_anchors_test_sheet.tex; xelatex cap_above_test_sheet.tex
# V W P F below, P A above, before and as decided -> fonts/*-capbefore.otf, fonts/*-capmiddle.otf, tex/cap_anchors_test_sheet.tex
stop_unless_again()
write_sheet()
# W F above and their precomposed letters, before and as decided (reads fonts/*-capbefore.otf) -> tex/cap_above_test_sheet.tex
write_above_sheet()
