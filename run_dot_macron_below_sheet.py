#!/usr/bin/env python3

from libertinus_analysis.dot_macron_below_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-27 with the dot at -70 and in the patch, kept as a record (run again, it would compare the patch with itself): the dot and the macron below at one height in every style, precomposed and combining
# -> fonts/*-belowmarks.otf, fonts/*-belowmarkshigh.otf, tex/dot_macron_below_test_sheet.tex; PDF: cd tex && xelatex dot_macron_below_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    write_sheet()
