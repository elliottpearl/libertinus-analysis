#!/usr/bin/env python3

import sys

from libertinus_analysis.q_below_sheet import build_fonts, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-31 and in the patch, kept as a record: do not run it again.
# Marks below q under the middle of the letter, as below p, instead of on its stem
# -> fonts/*-qbelow.otf (about a minute; --sheet leaves them as they are), tex/q_below_test_sheet.tex
# PDF: cd tex && xelatex q_below_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build_fonts()
    write_sheet()
