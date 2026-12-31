#!/usr/bin/env python3

from libertinus_analysis.horn_caron_sheet import run
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# Widths, kerning and accents of ď ľ ť Ľ and the horned letters
# -> fonts/*-hornfix.otf, fonts/*-hornmore.otf, tex/horn_caron_test_sheet.tex
# PDF: cd tex && xelatex horn_caron_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    run()
