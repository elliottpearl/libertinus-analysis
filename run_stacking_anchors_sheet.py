#!/usr/bin/env python3

from libertinus_analysis.stacking_anchors_sheet import write_sheet

# After run_patch_font.py: a second above mark on precomposed letters (stage 9a) -> fonts/*-stackbase.otf (the rule before its change of axis), tex/stacking_anchors_sheet.tex
# PDF: cd tex && xelatex stacking_anchors_sheet.tex
write_sheet()
