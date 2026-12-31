#!/usr/bin/env python3

from libertinus_analysis.dot_reconcile_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-29 and in the patch, kept as a record (run again, it would compare the patch with itself): one round dot in the italic styles, and precomposed and combining dots at the same place
# -> fonts/*-dotreconcile.otf, tex/dot_reconcile_test_sheet.tex; PDF: cd tex && xelatex dot_reconcile_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    write_sheet()
