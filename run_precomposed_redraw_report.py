#!/usr/bin/env python3

# run_precomposed_redraw_report.py
#
# After run_patch_font.py: every precomposed Latin letter against where the
# patched anchors put the same accent on the same letter; those with nothing open
# designer -> patch, with how far each accent moved, by largest move; with
# the method, patterns, stacks, the letters that are fine as they are
# (data/precomposed_fine.py) and those not compared; last, in brief,
# the redrawing strategies that the other sections do not explain, released
# against patched -> tex/precomposed_redraw_sheet.tex (PDF: cd tex && xelatex
# precomposed_redraw_sheet.tex, three runs).
#
# --checked ẤẦ [--styles regular italic] [--note "tight on purpose"]: first records
# that the clearance between the side-by-side accents of these letters was checked
# by eye, at its present measurements (data/beside_checked.json). Default: all styles.

import argparse
import unicodedata

from libertinus_analysis.precomposed_redraw_report import STYLES, write_report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--checked", default="", metavar="LETTERS")
    parser.add_argument("--styles", nargs="+", choices=STYLES, default=STYLES)
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    checked = [c for c in unicodedata.normalize("NFC", args.checked) if not c.isspace()]
    write_report(checked, args.styles, args.note)
