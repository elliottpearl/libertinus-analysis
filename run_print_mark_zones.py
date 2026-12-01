#!/usr/bin/env python3

# run_print_mark_zones.py
#
# Writes two TikZ figures per style, from the patched fonts: all marks on o
# (tex/input/mark_zones_<style>.tex) and the capital alternates on O
# (tex/input/mark_zones_cap_<style>.tex). run_patch_font.py does this too.

from libertinus_analysis.mark_zones import write_mark_zone_figures

if __name__ == "__main__":
    write_mark_zone_figures()
