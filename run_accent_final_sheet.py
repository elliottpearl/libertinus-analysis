#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build, write_sheet
from libertinus_analysis.accent_final_sheet import PROPOSAL
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# The last letters with one accent per side, and four base anchors (proposal of 2026-12-30)
# -> fonts/*-accentfinal.otf (about a minute; --sheet leaves them as they are), tex/accent_final_test_sheet.tex
# PDF: cd tex && xelatex accent_final_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build(PROPOSAL)
    write_sheet(PROPOSAL)
