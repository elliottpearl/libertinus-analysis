#!/usr/bin/env python3

import sys

from libertinus_analysis.curated_check_sheet import build_fonts, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Part 1 approved 2026-12-31 (except 13) and in the patch, kept as a record: do not run it again.
# Curated anchors that disagree between styles or with a later rule, with proposals, and a verdict on every other one
# -> fonts/*-curatedcheck.otf (--sheet leaves them as they are), tex/curated_check_test_sheet.tex
# PDF: cd tex && xelatex curated_check_test_sheet.tex (twice, longtable)
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build_fonts()
    write_sheet()
