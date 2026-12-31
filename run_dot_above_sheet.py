#!/usr/bin/env python3

from libertinus_analysis.dot_above_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-27 and in the patch, kept as a record (run again, it would compare the patch with itself): more clearance under the dot above, precomposed and combining
# -> fonts/*-dotabove.otf, fonts/*-dotabovelow.otf, tex/dot_above_test_sheet.tex; PDF: cd tex && xelatex dot_above_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    write_sheet()
