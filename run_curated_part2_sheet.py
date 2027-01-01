#!/usr/bin/env python3

import sys

from libertinus_analysis.curated_part2_sheet import build_fonts, write_sheet

# Open: before and after for the curated anchors that part 1 (curated_check_test_sheet.pdf) left
# -> fonts/*-curatedpart2.otf (--sheet leaves them as they are), tex/curated_part2_test_sheet.tex
# PDF: cd tex && xelatex curated_part2_test_sheet.tex (twice, longtable)
if __name__ == "__main__":
    if "--sheet" not in sys.argv:
        build_fonts()
    write_sheet()
