#!/usr/bin/env python3

from libertinus_analysis.cap_accent_offset_sheet import write_sheet

# A record, approved 2026-12-29 and in the patch: do not run it again, nor build its PDF (it would compare the patch with itself).
# One offset per capital acute, grave, double acute, double grave -> fonts/*-capoffset.otf, tex/cap_accent_offset_test_sheet.tex
write_sheet()
