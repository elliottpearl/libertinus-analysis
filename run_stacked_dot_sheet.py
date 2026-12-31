#!/usr/bin/env python3

from libertinus_analysis.stacked_dot_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-27 and in the patch, kept as a record (run again, it would compare the patch with itself): the dot beside a second accent (size, Ṥ Ṧ ṥ ṧ), ǡ ȱ stacked as the font stacks Ǡ Ȱ, and a survey
# of the other lowercase letters with two accents above
# -> fonts/*-stackdot{100,90,85}.otf, tex/stacked_dot_test_sheet.tex; PDF: cd tex && xelatex stacked_dot_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    write_sheet()
