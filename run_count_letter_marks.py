#!/usr/bin/env python3
"""
How often LangSci's books put a mark above or below each letter, whether the combination is one Unicode character
(á) or has to be composed (ɛ́). run_count_combos.py lists only the composed ones; its reading of the TeX sources is reused
here, with its limits (the style of the text is not known).

    .venv/bin/python run_count_letter_marks.py        (from the repo root; about 20 s)

Writes data/letter_mark_counts.tsv: letter, code point, side, mark ("*": any mark of the side, "**": any for which Unicode
has no precomposed letter, so that the font's anchor places it), books, occurrences, a sample and its source. Side "letter":
books that have the letter at all (not for ASCII letters, since lines in plain ASCII are not read). Articles are left out.
"""

import re
import unicodedata as ud
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import run_count_combos as combos

OUT = "data/letter_mark_counts.tsv"
SIDES = {230: "above", 220: "below"}      # canonical combining class; cedilla, ogonek, overlays and tie bars have others
LETTER = re.compile(rf"([^\W\d_])({combos.MARKS}*)")


def scan(text, counts, sample):
    text = ud.normalize("NFD", text.replace("\u034f", ""))
    for m in LETTER.finditer(text):
        keys = [] if m[1].isascii() else [(m[1], "letter", "")]
        seen = set()
        for mark in m[2]:
            side = SIDES.get(ud.combining(mark))
            if side and side not in seen:       # the first mark of each side: the one on the letter's own anchor
                seen.add(side)
                keys += [(m[1], side, mark), (m[1], side, "*")]
                if len(ud.normalize("NFC", m[1] + mark)) > 1:
                    keys.append((m[1], side, "**"))
        for key in keys:
            counts[key] += 1
            if key not in sample:
                left = re.search(rf"{combos.WORDCH}*$", text[max(0, m.start() - 25):m.start()])[0]
                right = re.match(rf"{combos.WORDCH}*", text[m.end():m.end() + 25])[0]
                sample[key] = ud.normalize("NFC", left + m[0] + right)


def read(job):
    combos.scan = scan
    return combos.read_source(job)


def main():
    total, books, sample = Counter(), defaultdict(set), {}
    jobs = [job for job in combos.jobs() if not job[0].startswith("glossa")]
    with ProcessPoolExecutor(combos.WORKERS) as pool:
        for name, counts, found in pool.map(read, jobs):
            for key, n in counts.items():
                total[key] += n
                books[key].add(name)
                sample.setdefault(key, (found[key], name))
    with open(OUT, "w", encoding="utf-8") as f:
        print("letter", "codepoint", "side", "mark", "books", "n", "sample", "source", sep="\t", file=f)
        for key in sorted(total, key=lambda k: (k[0], k[1], -len(books[k]), -total[k], k[2])):
            char, side, mark = key
            label = mark if mark in ("", "*", "**") else f"{ord(mark):04X}"
            print(char, f"{ord(char):04X}", side, label, len(books[key]), total[key], *sample[key], sep="\t", file=f)
    print(f"{len(jobs)} books; wrote {OUT}")


if __name__ == "__main__":
    main()
