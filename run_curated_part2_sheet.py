#!/usr/bin/env python3

import sys

from libertinus_analysis.curated_part2_sheet import build_fonts, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Parts A and B approved 2027-01-01 and in the patch, kept as a record: do not run it again.
# Before and after for the curated anchors that part 1 (curated_check_test_sheet.pdf) left
# -> fonts/*-curatedpart2.otf (--sheet leaves them as they are), tex/curated_part2_test_sheet.tex
# PDF: cd tex && xelatex curated_part2_test_sheet.tex (twice, longtable)
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build_fonts()
    write_sheet()
