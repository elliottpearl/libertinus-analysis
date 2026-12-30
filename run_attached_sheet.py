#!/usr/bin/env python3

from libertinus_analysis.attached_sheet import build, write_sheet

# After run_patch_font.py: patch and before. Writes fonts/*-attachedbefore.otf (seconds) and
# tex/attached_test_sheet.tex; PDF: cd tex && xelatex attached_test_sheet.tex
if __name__ == "__main__":
    build()
    write_sheet()
