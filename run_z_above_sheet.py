#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build, write_sheet
from libertinus_analysis.z_above_sheet import PROPOSAL
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# The accents of ź ž ẑ at the anchor above z (proposal of 2026-12-30)
# -> fonts/*-zabove.otf (about a minute; --sheet leaves them as they are), tex/z_above_test_sheet.tex
# PDF: cd tex && xelatex z_above_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build(PROPOSAL)
    write_sheet(PROPOSAL)
