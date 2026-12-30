#!/usr/bin/env python3

from libertinus_analysis.italic_above_sheet import write_a_sheet

# A record, approved 2026-12-29 and in the patch: do not run it again, nor build its PDF (it would compare the patch with itself).
# Italic a (both italic styles) and italic N above -> fonts/*-italica.otf, tex/italic_a_test_sheet.tex
write_a_sheet()
