#!/usr/bin/env python3

from libertinus_analysis.gj_kerning_sheet import write_sheet

# After run_patch_font.py: g before j, and other pairs with g or j that collided (all approved 2026-12-26, in the patch), released vs patch
# -> tex/gj_kerning_test_sheet.tex; PDF: cd tex && xelatex gj_kerning_test_sheet.tex
write_sheet()
