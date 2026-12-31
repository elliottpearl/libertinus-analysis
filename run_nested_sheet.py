#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.nested_sheet import PROPOSAL, write_nested_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-31 and in the patch, kept as a record: do not run it again.
# Every nested pair of accents (Ắ Ằ Ẳ Ṧ and lowercase) in every style, with a proposal for five that stand out (2026-12-31)
# -> fonts/*-nested.otf (about a minute; --sheet leaves them as they are), tex/nested_test_sheet.tex
# PDF: cd tex && xelatex nested_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "beside, " in line and any(c in line for c in "ẮẰằṧ")), sep="\n  ")
    write_nested_sheet()
