#!/usr/bin/env python3

from libertinus_analysis.capital_ring_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-27 and in the patch, kept as a record (run again, it would compare the patch with itself):
# the ring of Ů raised off the capline, Ÿ Ẅ with the capital diaeresis
# -> fonts/*-capring.otf, tex/capital_ring_test_sheet.tex; PDF: cd tex && xelatex capital_ring_test_sheet.tex
stop_unless_again()
write_sheet()
