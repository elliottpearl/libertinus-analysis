"""
Test sheet (2026-12-24): the small capitals, the released fonts against the patch (kerning,
stage 9f, font_patching_smallcaps.py; widths of D and E, stage 2b; the bowl of P, stage 2) and
STIX Two, in four styles. The words are glosses
and terms set in small capitals in LangSci books.
"""

import statistics
from pathlib import Path

from .flat_stacks_sheet import tex
from .kerning_sheet import COMPARISON, STYLES, original, patched, words
from .font_patching_smallcaps import SmallGaps

PAIRS = "f. p. t. v. y. t, k- d- p- lt ta to vo ko at au Pa Fa Fo Ta To Tw Va Vo Vw Ya Yw Ly".split()
STIX = [f"STIXTwoText-{x}.ttf" for x in ("Regular", "Italic", "SemiBold", "SemiBoldItalic")]


def _family(command, name, files):
    keys = ("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont")
    return rf"\newfontfamily{command}[Path=../fonts/, RawFeature=+smcp, " + ", ".join(f"{k}={Path(f).name}" for k, f in zip(keys, files)) + f"]{{{name}}}"


def numbers():
    head = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}l" + "r" * len(PAIRS) + "@{}}",
            " & " + " & ".join(rf"{{\Patch {tex(p)}}}" for p in PAIRS) + r" \\\hline"]
    out = []
    for s in STYLES:
        fonts = [SmallGaps(f"fonts/{f}") for f in COMPARISON[s]]
        now, new = ([SmallGaps(f(s)).kern(p) for p in PAIRS] for f in (original, patched))
        others = [round(statistics.median(f.kern(p) for f in fonts)) for p in PAIRS]
        for label, row in (("released", now), ("patch", new), ("others, median", others)):
            cells = [rf"\textcolor{{red!75!black}}{{{v}}}" if label == "patch" and v != n else str(v) for v, n in zip(row, now)]
            out.append(rf"{s.replace('_', ' ')}, {label} & " + " & ".join(c.replace("-", "−") for c in cells) + r" \\" + (r"[3pt]" if label.startswith("others") else ""))
    return "\n".join([*head, *out, r"\end{tabular}}\par"])


def write_sheet():
    three = (("released", r"\Orig"), ("patch", r"\Patch"), ("STIX Two", r"\Stix"))
    two = three[:2]
    semibolds, light = ("semibold", "semibold_italic"), ("regular", "italic")
    page, note = r"\newpage", lambda t: t + r"\par\medskip"
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    Path("tex/small_caps_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        _family(r"\Orig", "ScOrig", [original(s) for s in STYLES]),
        _family(r"\Patch", "ScPatch", [patched(s) for s in STYLES]),
        _family(r"\Stix", "ScStix", STIX),
        r"\begin{document}",
        r"\section*{1. Before a full stop or comma}",
        note(r"Glosses such as {\Orig 3sg.poss} put a full stop after a small capital in most books, and regular and italic kern none of them; the semibold styles kern only D O Q V W Y. "
             r"Patch: F −40, P −55, T −45, U −30, V W −55, Y −45, near the middle of the comparison fonts."),
        words("def.acc top.sg dat.pl pfv.pst sup.f det, imp, adv.", 25, three),
        page,
        r"\section*{2. D of semibold italic}",
        note(r"It is 551 wide, as in italic, though its drawing is bolder, and stands 12 from its left edge where the other letters stand about 36: it touches the next letter or hyphen. "
             r"Patch: 608 wide, moved 38 to the right, with the left serifs of P; Ð Ď Đ too."),
        words("ded ind-dat add-def cond dist indf mid.dd", 28, three, ("semibold_italic",)),
        r"\section*{3. Semibold styles: small capitals with the lowercase letters' kerning}",
        note(r"The small capitals share classes with other letters, so L T, L Y and T A have no kern, and a capital T V W Y is drawn over T V W X Y as over lowercase letters. "
             r"Patch: L before T V W Y −35, T A −30, A before C O −15, V W Y before C O −20, K X before C O −25, a hyphen after T V W Y −20; T V W before T V W X Y 0."),
        words("alt ult only stat neut-acc voc Two Type Vy", 28, three, semibolds),
        page,
        r"\section*{4. A capital before small capitals}",
        note(r"Released values: Y A −120 in regular and italic, where they almost touch; F A and L V 0; in italic P A and T A 0. "
             r"Patch: V A −90, W A −85, Y A −65, P A −75 (regular keeps −90), T A −55, F A −60, F O −25, L V −30."),
        words("Yaqui Vata Wari Pama Tamil Fang Focus Lviv", 26, three),
        page,
        r"\section*{5. Accented small capitals, and Q J}",
        note(r"18 accented small capitals in regular and italic (13 in the semibold styles), Ö Ć Č Ţ among them, are not kerned as the plain letter; accented capitals before small ones partly. Patch: the plain letter's values. "
             r"The tail of Q ran into J; 30 apart now. The lookup of regular and italic now also ignores separate marks."),
        words("vöv tāt aťa kčk töt Ťap Vàta qj Qj", 28, two),
        page,
        r"\section*{6. The bowl of P, semibold styles}",
        note(r"The designer drew the upper right of the bowl in two curves, which left a shoulder. Patch: one curve, taken from the small capital R of the same style."),
        "\n".join(rf"{{\footnotesize {label}}}\enspace{{{f}\bfseries\fontsize{{110}}{{118}}\selectfont pr\itshape\enspace pr}}\quad" for label, f in two) + r"\par\medskip",
        words("imp pst.ptcp appl", 34, two, semibolds),
        page,
        r"\section*{7. The space after E, semibold styles}",
        note(r"About 20 more than after the other small capitals, going by the comparison fonts and by regular. Patch: 20 less; Æ and Œ the same space at the right as E."),
        words("def neg gen rel dem æon œuvre prer", 28, three, semibolds),
        page,
        r"\section*{Values (thousandths of the type size)}",
        note(r"Red: changed by the patch. Others: median of Gentium Plus, Noto Serif, STIX Two, Junicode, Pagella and Brill (measured only)."),
        numbers(),
        r"\section*{Not changed}",
        r"The designer's other values: A before T V W Y −50, T V W Y before A −50 to −70, and so on, which are near the other fonts. "
        r"In regular the designer spread D O P Q by 20 before a hyphen; the patch removes this there, and keeps it in italic, where the letters lean toward the hyphen.\par",
        r"189 accented letters had no small capital in the released fonts (ĉ ė ģ ĩ ǎ ǐ ǫ ŵ ạ ḍ ṭ ẽ …) and stayed lowercase in small-cap text: {\Orig pǎst dǫg eẽt}. Added since, see small\_cap\_accents\_test\_sheet.pdf.\par",
        r"\end{document}", ""]), encoding="utf-8")
