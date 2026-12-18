#!/usr/bin/env python3

# run_precomposed_redraw_report.py
#
# After run_patch_font.py: precomposed Latin letters against where the patched
# anchors put the same accent on the same letter, by largest delta, with the
# method, patterns, stacks and the letters not compared ->
# tex/precomposed_redraw_sheet.tex (PDF: cd tex && xelatex
# precomposed_redraw_sheet.tex, three runs).

from libertinus_analysis.precomposed_redraw_report import write_report

if __name__ == "__main__":
    write_report()
