"""
Notes from reading the PDFs scanned by run_pdf_combo_sheet.py in context,
keyed by the report's stem (the PDF's file stem, or
the parts' common prefix for a book in several PDFs).
Pages are the book's pagination, as the report cites them (part:page for a
book in several PDFs).

notes:   {(style, base + marks): note}, appended to that combo's row.
special: [(caption, page, [(label, [(char, PDF font name), ...]), ...])],
         reproductions of problems the patch does not cover.
checked: LaTeX paragraph on combos checked in context that are not font problems.
"""

R, I = "LibertinusSerif-Regular", "LibertinusSerif-Italic"
STACK = ("A second above mark on a precomposed letter that already has one. Italic ö and ä have no above "
         "anchor in either font (stage 9 inherits an above anchor only for letters without an above mark), "
         "so the grave is not anchored and lands on the diaeresis; regular ä has a stacking anchor, and so "
         "does italic ā (ā́ in volume 614 is anchored). Not covered by the patch.")


def chars(s, font):
    return [(c, font) for c in s]


PDF_NOTES = {
    "proofreading-614": {
        "notes": {
            ("italic", "t\u0302"):
                "probably a typo for ṱ (U+032D below, the unaspirated diacritic): the only t̂ in the book, "
                "in \\emph{t̂-awe-∅-wa} `sbjv-be-3sg.m:S-pst'; part~1 has the same verb as \\emph{p̂ṱ-awe} and "
                "\\emph{*bṱ-awe}",
            ("italic", "č̠̭"):
                "probably a typo for /č̭/: the only U+0320 in the book; the same list on p.~1:93 "
                "has /č̭/ [ʧ], and the unaspirated diacritic is U+032D (/k̭/, /ṱ/)",
        },
        "special": [
            ("Tie bar U+0361 (double inverted breve) is not in the mark-to-base lookup of either font: "
             "it is placed by its drawn outline, so its position depends on the first letter's advance.", "1:111",
             [("as printed", chars("∼t͡ʃ", R)),
              ("t͡s", chars("t͡s", R)),
              ("p.~1:111, ɟøzæt͡ʃːi", chars("ɟøzæt͡ʃːi", R)),
              ("k͡p, d͡ʒ", chars("k͡p d͡ʒ", R))]),
            ("A mark cited on its own after a space (“marked in the transcription by the diacritic ̭”). "
             "In the PDF the mark sits in the space, much as in the NBSP row, so this is not a visible problem; "
             "but U+0020 has no anchors in either font, and only an anchored base guarantees the placement: "
             "the patch gives NBSP x-height anchors for floating marks (U+25CC dotted circle is the other usual base).", "1:93",
             [("space + mark", chars("diacritic ̭):", R)),
              ("NBSP + mark", chars("diacritic  ̭):", R)),
              ("◌ + mark", chars("diacritic ◌̭):", R))]),
        ],
        "checked": (
            r"p.~1:143, example (16), \emph{*̆ḷə ḡawwāyā} `inside': an encoding typo. The PDF has a stray U+0306 "
            r"after the asterisk (the starred-form marker); the word begins with ḷ, which should not also carry "
            r"a breve. In print the breve falls on the asterisk and is nearly invisible, but it is in the text. "
            r"p.~1:65, (10), \emph{zīyāy, zīyā}: mutool reports the U+0304 of ī in the subset of "
            r"LibertinusSerif-Regular after an italic i, but the zero-width mark's own outline lands over the "
            r"i and hides its dot, so it looks right; the bold letters are deliberate. Not a font issue. "
            r"p.~2:708, (77b), \emph{lā́̀} `cop' (italic, listed under Other combos): ā with both an acute and a "
            r"grave, the only such stack in the book; (76b) on the same page has \emph{lā̀} `cop', so the acute is "
            r"probably stray. The patch stacks both marks on the macron, so it prints as typed."),
    },
    "proofreading-613": {
        "mismatch": ("In semibold the PDF has the acute and grave on ɛ ɔ about 30 units higher than 7.051 "
                     "(y offset −37 against −68), within a unit of where the patch puts them (−38); the macron on n is 20 units lower."),
        "special": [
            (STACK, "289",
             [("as printed", chars("p-\u00f6\u0300y-n-\u014b", I)),
              ("regular", chars("p-\u00f6\u0300y-n-\u014b", R))]),
            ("Tie bar U+0361 is not in the mark-to-base lookup of either font; it is placed by its drawn "
             "outline (as in volume 614).", "28",
             [("as printed", chars("ed\u0361\u0292a", I)),
              ("regular", chars("ed\u0361\u0292a", R))]),
            ("Combining overline U+0305 is not in the mark-to-base lookup either (it is drawn to join up "
             "across letters); it sits where its outline is drawn, which here is over the m.", "285",
             [("as printed", chars("na-tm\u0305anmat", I))]),
        ],
        "checked": (
            r"Encoding typos, not font problems. p.~85, (b), a starred example: \emph{ŋwàʼnyə̀ ̀ piŋ} has a second "
            r"grave after a space, which prints as a loose grave after ə̀. p.~87, \emph{pe ́ exclude such DPs}: a space "
            r"between e and U+0301, which prints as a loose acute; \emph{pé} is meant (as on the next line)."),
    },
    "proofreading-633": {
        "mismatch": ("In semibold the PDF has the dot above on u (Sȯu̇th) 31 units higher than 7.051 puts it."),
        "special": [
            (STACK + " Here in italic \\emph{die Jä̀gerey}, against the regular ä̀ after it.", "255",
             [("as printed", chars("J\u00e4\u0300gerey", I)),
              ("regular ä̀", chars("\u00e4\u0300", R))]),
        ],
        "checked": (
            r"p.~223, Table~7, \emph{Sȯu̇th}: italic S and th, with ȯ (precomposed U+022F) and u + U+0307 in "
            r"upright semibold (Buchanan's digraph diacritics, set bold on purpose). In the PDF the two dots "
            r"are level: the PDF's dot on u is 31 units above where 7.051 puts it (see above), and the patch "
            r"raises it 37, so the patched font also sets them level. Not a problem in the PDF. "
            r"Encoding: y with a breve is the Cyrillic letter ў (U+045E), one glyph (\texttt{uni045E}), in "
            r"Table~7 on p.~223 (the key, and \emph{Pŏlўſ ўʹllable}), p.~226, \emph{aijĕnsў}, and p.~227, "
            r"\emph{pī-ĭtў}, beside the Latin ŏ ĕ ĭ: it has the Cyrillic letter's breve, and the text has a "
            r"Cyrillic letter in English words. Latin y + U+0306 cannot compose to ў (U+045E decomposes to "
            r"Cyrillic у + U+0306) and has no precomposed form, so write y + U+0306, placed by y's above anchor "
            r"(no CGJ needed); the original semibold y has no above anchor, the patch gives it one."),
    },
    "proofreading-624": {
        "checked": (
            r"Not in the table: 70 acutes stacked on a circumflex letter, ế (38×), î́ (23×), û́ (9×), e.g.\ "
            r"p.~9, \emph{-ế, -î́, -û́} (italic), p.~59, \emph{hur-lû́ş-e=we}, p.~12, \emph{ker-û́}. "
            r"The PDF has the letter, then U+0301 with a gap before it (mutool reads a space there, so the scan "
            r"takes them for marks after a space). The acute is placed by TeX, not by the font's anchors: its "
            r"offset is the same on every letter of a kind (raised 190--201 units) and matches no HarfBuzz "
            r"placement, so the patch does not change them. They print as an acute stacked over the "
            r"circumflex: ê î û are letters of the Hawar alphabet and the acute marks stress, as on é á ó. "
            r"Typed as Unicode, HarfBuzz would turn ê + U+0301 into ế (U+1EBF), which Libertinus draws in the "
            r"Vietnamese form, the acute beside the circumflex, while î́ û́ would stack "
            r"(open decision in ANCHOR-MODEL-HISTORY.md, ``Acute on a circumflex letter'')."),
    },
    "proofreading-610": {
        "checked": (
            r"Not in the table: 31 graves after u in \emph{tū̀} (21× italic, e.g.\ p.~38, \emph{tū̀} `leaf'; "
            r"10× regular, e.g.\ p.~165, \emph{berue tū̀ toyije}). The PDF has u, a hyphen raised 429 units to "
            r"serve as a macron, then U+0300 at the macron's right end: a mid-falling contour tone built by "
            r"hand (U+1DC6 COMBINING MACRON-GRAVE is the single mark for it), placed by TeX, not by the font, "
            r"so the patch does not change it."),
    },
    "proofreading-641": {
        "checked": (
            r"Not in the table: p.~26, the table of diacritics cites U+0311 (inverted breve) alone, with no "
            r"base, in its Diacritic column; it sits where its outline is drawn, which here looks right. The "
            r"next row cites the acute as the spacing ´ (U+00B4). An anchored base (NBSP or U+25CC dotted "
            r"circle) would guarantee the placement, as in volume 614. "
            r"TIPA (see ``IPA set in TIPA''): the 17 characters are ordinary Unicode characters that Libertinus has "
            r"in all four styles; the source sets them through \texttt{tipa}, which loads its own font. "
            r"The book mixes the two: on p.~27, l.~2, \emph{zaːvis} has Libertinus's ː (U+02D0, 59 in the book) "
            r"and \emph{igr-aː-mo} TIPA's, upright in italic text. Typing U+02D0, U+02C8 and U+0259 in those "
            r"17 places (or dropping \texttt{tipa}) would set them in Libertinus and give the PDF the right text."),
    },
}
