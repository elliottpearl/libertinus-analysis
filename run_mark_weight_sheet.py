#!/usr/bin/env python3

from libertinus_analysis.mark_weight_sheet import build, write_sheet

# Decided 2026-12-28 (stage 3b). After run_patch_font.py. Builds fonts/*-lightmarks.otf, the patch without
# the change (40 s), then writes tex/mark_weight_test_sheet.tex; PDF: cd tex && xelatex mark_weight_test_sheet.tex
if __name__ == "__main__":
    build()
    write_sheet()
