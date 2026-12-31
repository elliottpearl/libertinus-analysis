#!/usr/bin/env python3

from libertinus_analysis.hook_decisions_sheet import write_hook_decisions_sheet
from libertinus_analysis.record_script import stop_unless_again

# Decided, kept as a record: it stops unless --again is given.
# Before and now of the hook and tail decisions of 2026-12-28; writes tex/hook_decisions_sheet.tex.
# PDF: cd tex && xelatex hook_decisions_sheet.tex
stop_unless_again()
write_hook_decisions_sheet()
