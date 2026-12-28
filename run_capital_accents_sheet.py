#!/usr/bin/env python3

from libertinus_analysis.capital_accents_sheet import build, write_sheet

# Decided 2026-12-28 (stage 3c). After run_patch_font.py. Builds fonts/*-lightcaps.otf, the patch without
# the change (40 s), then writes tex/capital_accents_test_sheet.tex; PDF: cd tex && xelatex capital_accents_test_sheet.tex
if __name__ == "__main__":
    build()
    write_sheet()
