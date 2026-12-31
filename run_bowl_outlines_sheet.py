#!/usr/bin/env python3

from libertinus_analysis.bowl_outlines_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# After run_patch_font.py: the counters of P and R in the semibold styles, enlarged, with control points
# -> tex/bowl_outlines_sheet.tex; PDF: cd tex && xelatex bowl_outlines_sheet.tex
stop_unless_again()
write_sheet()
