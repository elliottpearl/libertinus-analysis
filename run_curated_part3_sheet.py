#!/usr/bin/env python3

import sys

from libertinus_analysis.curated_part3_sheet import build_fonts, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Section 1 approved 2027-01-01 (not D above) and in the patch, kept as a record: do not run it again.
# The 74 base anchors still curated (part C of curated_part2_test_sheet.pdf): reasons, rules, comparison fonts, use
# -> fonts/*-curatedpart3.otf and .cache/curatedpart3.json (--sheet leaves both as they are, --fonts only the second), tex/curated_part3_test_sheet.tex
# PDF: cd tex && xelatex curated_part3_test_sheet.tex (twice, longtable)
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build_fonts(without="--fonts" not in sys.argv)
    write_sheet()
