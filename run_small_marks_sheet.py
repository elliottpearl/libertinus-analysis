#!/usr/bin/env python3

from libertinus_analysis.small_marks_sheet import build, write_sheet

# After run_patch_font.py: patch and before. Writes fonts/*-smallmarks.otf (seconds) and
# tex/small_marks_test_sheet.tex; PDF: cd tex && xelatex small_marks_test_sheet.tex
if __name__ == "__main__":
    build()
    write_sheet()
