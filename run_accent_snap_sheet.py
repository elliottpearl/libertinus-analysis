#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_snap_sheet import build, write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 and in the patch, kept as a record: do not run it again.
# Macron heights, E above and the acute of ó
# -> fonts/*-accentsnap.otf (about a minute; --sheet leaves them as they are), tex/accent_snap_test_sheet.tex
# PDF: cd tex && xelatex accent_snap_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build()
    write_sheet()
