#!/usr/bin/env python3

import sys

from libertinus_analysis.ring_height_sheet import PROPOSAL, write_ring_height_sheet
from libertinus_analysis.accent_proposal import build
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# The height of the ring above (proposal of 2026-12-30)
# -> fonts/*-ringheight.otf (about a minute; --sheet leaves them as they are), tex/ring_height_test_sheet.tex
# PDF: cd tex && xelatex ring_height_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "placed or" in line))
    write_ring_height_sheet()
