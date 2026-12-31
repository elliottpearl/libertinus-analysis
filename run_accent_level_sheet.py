#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_level_sheet import PROPOSAL, write_level_sheet
from libertinus_analysis.accent_proposal import build
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# One height per accent in each style, drawn and combining (proposal of 2026-12-30)
# -> fonts/*-accentlevel.otf (about a minute; --sheet leaves them as they are), tex/accent_level_test_sheet.tex
# PDF: cd tex && xelatex accent_level_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "raised after them" in line or "violat" in line.lower()), sep="\n  ")
    write_level_sheet()
