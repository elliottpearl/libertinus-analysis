#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.second_marks_sheet import PROPOSAL, write_second_marks_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-31 and in the patch, kept as a record: do not run it again, nor build its PDF.
# The macron 18 higher and the capital diaeresis 16 lower as second marks in regular (proposal of 2026-12-31)
# -> fonts/*-secondmarks.otf (about a minute; --sheet leaves them as they are), tex/second_marks_test_sheet.tex
# PDF: cd tex && xelatex second_marks_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "as second marks" in line), sep="\n  ")
    write_second_marks_sheet()
