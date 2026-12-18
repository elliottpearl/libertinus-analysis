# Precomposed letters with two accents on one side whose stack is the designer's
# own composition, which anchoring cannot reconstruct (the second accent beside
# or overlapping the first, the Vietnamese manner, or an accent moved to make
# room). Chosen by eye on tex/precomposed_redraw_sheet.pdf (2026-12-18).
# run_precomposed_redraw_report.py lists them apart from the redraw ranking, as it
# does every stacked letter, and flags the other stacks that look like these.

DESIGNER_STACKS = {
    0x1E64,  # Ṥ S acute dot above
    0x1E66,  # Ṧ S caron dot above
    0x1E67,  # ṧ s caron dot above
    0x1EBF,  # ế e circumflex acute
    0x1EC1,  # ề e circumflex grave
    0x1EC3,  # ể e circumflex hook above
    0x1ED1,  # ố o circumflex acute
    0x1EAF,  # ắ a breve acute
    0x1EB1,  # ằ a breve grave
    0x1EB3,  # ẳ a breve hook above
    0x1EB4,  # Ẵ A breve tilde
    0x1E14,  # Ḕ E macron grave
    0x022C,  # Ȭ O tilde macron
    0x1E4C,  # Ṍ O tilde acute
    0x1E4E,  # Ṏ O tilde diaeresis
}
