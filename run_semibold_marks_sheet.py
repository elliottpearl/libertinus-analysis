#!/usr/bin/env python3

from libertinus_analysis.semibold_marks_sheet import build, write_sheet

# Decided 2026-12-24 (stage 3b); tex/semibold_marks_test_sheet.pdf is the record. Builds fonts/*-markdraft{112,121}.otf (about a minute), then
# writes tex/semibold_marks_test_sheet.tex; PDF: cd tex && xelatex semibold_marks_test_sheet.tex
if __name__ == "__main__":
    build()
    write_sheet()
