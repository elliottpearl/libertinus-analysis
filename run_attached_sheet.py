#!/usr/bin/env python3

from libertinus_analysis.attached_sheet import build, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# After run_patch_font.py: patch and before. Writes fonts/*-attachedbefore.otf (seconds) and
# tex/attached_test_sheet.tex; PDF: cd tex && xelatex attached_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    build()
    write_sheet()
