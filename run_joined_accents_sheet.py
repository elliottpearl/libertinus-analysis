#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.joined_accents_sheet import PROPOSAL, write_joined_accents_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# Italic Ấ ấ Ẳ and semibold italic ế with their joined accents separated
# -> fonts/*-joined.otf (about a minute; --sheet leaves them as they are; only the italics differ from the patch),
# tex/joined_accents_test_sheet.tex; PDF: cd tex && xelatex joined_accents_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for log in build(PROPOSAL).values():
            print(*(line for line in log if "placed or" in line or "joined accents" in line), sep="\n")
    write_joined_accents_sheet()
