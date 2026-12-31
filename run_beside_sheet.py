#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.beside_sheet import PROPOSAL, write_beside_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# The second accent beside the first: dot of Ṥ ṥ, small acute and grave of the semibold capitals, Ố ố Ể Ầ (proposal of 2026-12-30)
# -> fonts/*-beside.otf (about a minute; --sheet leaves them as they are), tex/beside_test_sheet.tex
# PDF: cd tex && xelatex beside_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "beside, " in line), sep="\n  ")
    write_beside_sheet()
