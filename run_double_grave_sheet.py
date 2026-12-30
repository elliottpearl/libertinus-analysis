#!/usr/bin/env python3

from libertinus_analysis.double_grave_sheet import write_sheet

# A record, approved 2026-12-29 and in the patch: do not run it again, nor build its PDF (it would compare the patch with itself).
# The ordinary double grave and double acute with their feet evenly about the anchor -> fonts/*-doublegrave.otf, *-doublegrave27.otf, tex/double_grave_test_sheet.tex
write_sheet()
