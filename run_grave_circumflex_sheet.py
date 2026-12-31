#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.grave_circumflex_sheet import PROPOSAL, write_grave_circumflex_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# The grave of semibold italic Ầ Ề Ồ ầ ề ồ
# -> fonts/*-gravecirc.otf (about a minute; --sheet leaves them as they are; only semibold italic differs from the patch),
# tex/grave_circumflex_test_sheet.tex; PDF: cd tex && xelatex grave_circumflex_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for log in build(PROPOSAL).values():
            print(*(line for line in log if "placed or" in line or "grave by" in line), sep="\n")
    write_grave_circumflex_sheet()
