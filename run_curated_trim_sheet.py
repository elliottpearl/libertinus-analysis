#!/usr/bin/env python3

import sys

from libertinus_analysis.curated_trim_sheet import build_fonts, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-31 and in the patch, kept as a record: do not run it again.
# Which of the curated anchors that the patch reproduces within about 10 units leave the data files
# (AUDIT.md, finding 6) -> fonts/*-curatedtrim.otf (--sheet leaves them as they are), tex/curated_trim_test_sheet.tex
# PDF: cd tex && xelatex curated_trim_test_sheet.tex (three runs, longtable)
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build_fonts()
    write_sheet()
