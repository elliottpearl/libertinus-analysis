#!/usr/bin/env python3

from libertinus_analysis.bowl_outlines_sheet import write_sheet

# After run_patch_font.py: the counters of P and R in the semibold styles, enlarged, with control points
# -> tex/bowl_outlines_sheet.tex; PDF: cd tex && xelatex bowl_outlines_sheet.tex
write_sheet()
