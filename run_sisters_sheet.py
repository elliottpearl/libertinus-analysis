#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.sisters_sheet import PROPOSAL, write_sisters_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# The second accent in one place on a, e and o, and nested Ắ ṧ by the other styles (proposal of 2026-12-30)
# -> fonts/*-sisters.otf (about a minute; --sheet leaves them as they are), tex/sisters_test_sheet.tex
# PDF: cd tex && xelatex sisters_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "beside, " in line), sep="\n  ")
    write_sisters_sheet()
