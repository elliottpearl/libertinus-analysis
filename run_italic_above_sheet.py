#!/usr/bin/env python3

from libertinus_analysis.italic_above_sheet import write_sheet
from libertinus_analysis.record_script import stop_unless_again

# A record, approved 2026-12-29 except a, and in the patch: do not run it again, nor build its PDF (it would compare the patch with itself).
# Semibold italic Ő Ű Ȅ Ȍ Ȑ Ȕ; italic a U Y V and semibold italic Y V above; italic's capital circumflex, breve, inverted breve, caron -> fonts/*-italicabove.otf, tex/italic_above_test_sheet.tex
stop_unless_again()
write_sheet()
