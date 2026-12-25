#!/usr/bin/env python3

from libertinus_analysis.tilde_stacks_sheet import write_sheet

# After run_patch_font.py and run_count_combos.py: a tone mark over a tilde on letters without a precomposed tilde form (ɔ̃́),
# by the mark-to-mark rule (stage 9d) -> tex/tilde_stacks_test_sheet.tex
# PDF: cd tex && xelatex tilde_stacks_test_sheet.tex
write_sheet()
