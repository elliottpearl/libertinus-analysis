#!/usr/bin/env python3

from libertinus_analysis.hook_above_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-27 and in the patch, kept as a record (run again, it would compare the patch with itself):
# the hook above of semibold italic's precomposed capitals at the height of the other styles
# -> fonts/*-hookabove.otf, fonts/*-hookabovelow.otf, tex/hook_above_test_sheet.tex; PDF: cd tex && xelatex hook_above_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    write_sheet()
