#!/usr/bin/env python3

import sys

from libertinus_analysis.accent_proposal import build
from libertinus_analysis.first_accent_sheet import PROPOSAL, TALL, write_first_accent_sheet
from libertinus_analysis.font_patching_accents import _contour_bounds
from libertinus_analysis.kerning_sheet import patched
from libertinus_analysis.precomposed_redraw_report import STYLES
from libertinus_analysis.second_marks_sheet import Marks
from libertinus_analysis.record_script import stop_unless_again

# Approved 2026-12-31 and in the patch, kept as a record: do not run it again, nor build its PDF.
# The first accent of Ẫ Ễ Ỗ Ẵ, and of semibold italic Ẳ Ṥ, as high as it is alone (proposal of 2026-12-31)
# -> fonts/*-firstaccent.otf (about a minute; --sheet leaves them as they are), tex/first_accent_test_sheet.tex
# PDF: cd tex && xelatex first_accent_test_sheet.tex
if __name__ == "__main__":
    stop_unless_again()
    if "--sheet" not in sys.argv:
        for style, log in build(PROPOSAL).items():
            print(style, *(line for line in log if "beside, first" in line or "beside, dot: Ṥ" in line), sep="\n  ")
    tops = {s: [round(_contour_bounds(Marks(patched(s), s, c).high)[3]) for c in TALL] for s in STYLES}
    write_first_accent_sheet({s: (min(t), max(t)) for s, t in tops.items()})
