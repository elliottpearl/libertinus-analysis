#!/usr/bin/env python3

import sys

from libertinus_analysis.nested_k_caron_sheet import build, write_nested_k_caron_sheet
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-30 (ordinary caron) and in the patch as cv01, kept as a record: do not run it again. An alternate ǩ (U+01E9) with its caron beside the ascender
# -> fonts/*-knested.otf, fonts/*-knestedflat.otf (--sheet leaves them as they are),
# tex/nested_k_caron_test_sheet.tex; PDF: cd tex && xelatex nested_k_caron_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        build()
    write_nested_k_caron_sheet()
