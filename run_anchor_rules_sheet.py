#!/usr/bin/env python3

import sys

from libertinus_analysis.anchor_rules_sheet import build_fonts, write_sheet

# Open: every rule for base anchors with its construction drawn, the remaining proposals, and a test on six other fonts
# -> fonts/*-anchorrules.otf (--sheet leaves them as they are), tex/anchor_rules_sheet.tex
# PDF: cd tex && xelatex anchor_rules_sheet.tex
if __name__ == "__main__":
    if "--sheet" not in sys.argv:
        build_fonts()
    write_sheet()
