#!/usr/bin/env python3

from libertinus_analysis.y_loop_sheet import write_sheet

# After run_patch_font.py: ỿ (U+1EFF) in italic, semibold and semibold italic: outlines with control points, anchors, marks, text
# (approved 2026-12-26, in the patch; after changing an outline: write_approved(), then run_patch_font.py)
# -> tex/y_loop_test_sheet.tex; PDF: cd tex && xelatex y_loop_test_sheet.tex
write_sheet()
