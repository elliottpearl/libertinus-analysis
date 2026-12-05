#!/usr/bin/env python3

from libertinus_analysis.latin_anchors_report import write_latin_anchors_report

# Reads the patched fonts and data/anchor_provenance/: run after run_patch_font.py.
# Rewrites the GENERATED blocks of LATIN-ANCHORS.md (one per letter group); the rest of the file is hand-written.
write_latin_anchors_report()
