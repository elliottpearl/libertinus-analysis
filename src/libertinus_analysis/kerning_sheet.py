"""
Test sheet (2026-12-24): kerning, the released fonts against the patch (stage 9e,
font_patching_kerning.py) and STIX Two (whose accented and IPA letters are kerned), in four
styles.
"""

import statistics
from pathlib import Path

import uharfbuzz as hb

from .flat_stacks_sheet import SWITCH, tex
STYLES = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold", "semibold_italic": "SemiboldItalic"}
DIRECTION = "AVOWED DVORAK QVC OWL LOW NATIVE HTML"
MISSING = "Tone Type Yoruba Vowel Wave AVANT P.T. LTV"
PLAIN = ["Taa languages of Tanzania: Wolof, Yoruba, Twi, Ewe; Table 7, Volta–Niger (cf. Welmers), West Africa."]
ALTAR = "ALTAI FULLY HALLWAY P.F. F.P., NP, VP."
ACCENTS = "Tür Töne Wörter Vögel Wälder Köln Tà Tō Tě Yé Vě ÃV"
IPA = "Tɔ Tə Vɛ Wɔ Kɔ Yə ɣ, ɣ. ʋ. Ɔ́V Ɔ̃T ɛ̃v ɔ́v ŋV̄A"
TIGHT = "[ʃa] [aʃ] (ʃ) [ʒ] [ɲa] [ɟa] [ɖa] [ɳ] (f) (for) fNIRS fMRI"
PAIRS = "OV DV HT TH IV VI HH We Wo Wa LT LV LY P. F. AV To Tö Tü Wö Vä Tɔ Vɛ Q)".split()
COMPARISON = {
    "regular": ["GentiumPlus-Regular.ttf", "NotoSerif-Regular.ttf", "STIXTwoText-Regular.ttf", "JunicodeTwoBeta-Regular.otf", "texgyrepagella-regular.otf", "Brill-Roman.ttf"],
    "italic": ["GentiumPlus-Italic.ttf", "NotoSerif-Italic.ttf", "STIXTwoText-Italic.ttf", "JunicodeTwoBeta-Italic.otf", "texgyrepagella-italic.otf", "Brill-Italic.ttf"],
    "semibold": ["GentiumPlus-Bold.ttf", "NotoSerif-Bold.ttf", "STIXTwoText-Bold.ttf", "JunicodeTwoBeta-Bold.otf", "texgyrepagella-bold.otf", "Brill-Bold.ttf"],
    "semibold_italic": ["GentiumPlus-BoldItalic.ttf", "NotoSerif-BoldItalic.ttf", "STIXTwoText-BoldItalic.ttf", "JunicodeTwoBeta-BoldItalic.otf", "texgyrepagella-bolditalic.otf", "Brill-BoldItalic.ttf"],
}


def original(style):
    return f"fonts/LibertinusSerif-{STYLES[style]}.otf"


def patched(style):
    return f"fonts/LibertinusSerif-{STYLES[style]}-patch.otf"


def kerns(path):
    face = hb.Face(hb.Blob.from_file_path(path))
    font = hb.Font(face)

    def advance(text, on):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(font, b, {"kern": on, "liga": False})
        return sum(p.x_advance for p in b.glyph_positions)

    return [round((advance(p, True) - advance(p, False)) * 1000 / face.upem) for p in PAIRS]


def words(text, size=23, fonts=(("released", r"\Orig"), ("patch", ""), ("STIX Two", r"\Stix")), styles=tuple(STYLES), gap="0.5em"):
    out = [r"\begin{tabular}{@{}>{\footnotesize}p{3.6cm} l@{}}"]
    for s in styles:
        for k, (label, family) in enumerate(fonts):
            body = rf"\hspace{{{gap}}}".join(tex(w) for w in text.split())
            out.append(rf"{s.replace('_', ' ')}, {label} & {{{family}\fontsize{{{size}}}{{{size * 1.2:.0f}}}\selectfont{SWITCH[s]} {body}}} \\[{7 if k == len(fonts) - 1 else 0}pt]")
    return "\n".join([*out, r"\end{tabular}\par"])


def numbers():
    out = [r"{\footnotesize\setlength{\tabcolsep}{3.6pt}\begin{tabular}{@{}l" + "r" * len(PAIRS) + "@{}}", " & " + " & ".join(map(tex, PAIRS)) + r" \\\hline"]
    for s in STYLES:
        others = zip(*(kerns(f"fonts/{f}") for f in COMPARISON[s]))
        rows = [("released", kerns(original(s))), ("patch", kerns(patched(s))), ("others, median", [round(statistics.median(v)) for v in others])]
        now = rows[0][1]
        for label, values in rows:
            cells = [rf"\textcolor{{red!75!black}}{{{v}}}" if label == "patch" and v != n else str(v) for v, n in zip(values, now)]
            out.append(rf"{s.replace('_', ' ')}, {label} & " + " & ".join(c.replace("-", "−") for c in cells) + r" \\" + (r"[3pt]" if label.startswith("others") else ""))
    return "\n".join([*out, r"\end{tabular}}\par"])


def family(command, name, files):
    keys = ("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont")
    return rf"\newfontfamily{command}[Path=../fonts/, " + ", ".join(f"{k}={Path(f).name}" for k, f in zip(keys, files)) + f"]{{{name}}}"


def write_sheet():
    page = r"\newpage"
    note = lambda t: t + r"\par\medskip"
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    two = (("released", r"\Orig"), ("patch", ""))
    semibolds = ("semibold", "semibold_italic")
    Path("tex/kerning_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        family(r"\Orig", "Released", [original(s) for s in STYLES]),
        family(r"\Stix", "Stix", [f"STIXTwoText-{x}.ttf" for x in ("Regular", "Italic", "SemiBold", "SemiBoldItalic")]),
        r"\begin{document}",
        r"\section*{In the patch: 1. O D Q before V W}",
        note(r"Released: 37 apart in regular and italic, −24 in semibold, 0 in semibold italic. Patch: −24. None of the comparison fonts (Gentium, Noto, STIX, Junicode, Pagella, Brill) spreads O V."),
        words(DIRECTION, 25),
        page,
        r"\section*{In the patch: 2. Semibold italic takes semibold's kerning}",
        note(r"Released: 246 pairs of its own; one, Q before a closing parenthesis, was −399."),
        words(MISSING, 28, styles=semibolds),
        words("(FAQ) (Q) AXE ABSURD KNOW UNIT", 28, two, ("semibold_italic",)),
        r"\medskip" + "\n".join(rf"{{\footnotesize {l}}}\par{{{f}\fontsize{{17}}{{22}}\selectfont{SWITCH['semibold_italic']} {PLAIN[0]}\par}}" for l, f in two),
        page,
        r"\section*{In the patch: 3. L before T V W Y; P F before a full stop or comma}",
        note("Near the middle of the comparison fonts."),
        words(ALTAR, 29),
        page,
        r"\section*{In the patch: 4. Accented letters kerned like the plain letter}",
        note(r"Less where the accent would come within 30 of the other letter."),
        words(ACCENTS, 23, gap="0.42em"),
        page,
        r"\section*{In the patch: 5. IPA letters, and letters with a separate mark}",
        note(r"ɔ ə ɛ ʋ ɣ ɵ ɸ ɑ ʌ Ɔ kerned like o e e v y o o a v O, and kerning across marks (Ɔ́V), except a double acute or double grave on a lowercase letter and the marks at the right of a letter (p̚V), which would run into the next letter. The released fonts also place some marks badly here; see the spacing only."),
        words(IPA, 29, two, gap="0.42em"),
        page,
        r"\section*{In the patch: 6. Letters that ran into brackets}",
        note(r"At least 30 apart."),
        words(TIGHT, 25, gap="0.4em"),
        page,
        r"\section*{In the patch: 7. V W before e o a in the semibold styles}",
        note(r"V −75, and −60 before a; W, now 20 narrower, −65 and −50 (semibold had −49 and −44, semibold italic nothing), which leaves about the space of regular and italic."),
        words("We Wolof Wave West Vowel Verb Vai Wörter", 30, styles=semibolds),
        page,
        r"\section*{Kept: H I N apart from T U V W Y}",
        note(r"37 before T, 24 before U V W Y; now in semibold italic too. The designer did not spread the reverse order in regular and italic (T H, V I, U N), nor M in semibold (H M); both corrected, see spacing\_test\_sheet.pdf."),
        words("HTML INVITE NYU | THIN TIN VIN UNIT | HINDI IMMINENT", 21, (("patch", ""),)),
        r"\section*{Values (thousandths of the type size)}",
        note(r"Red: changed by the patch. Others: median of Gentium Plus, Noto Serif, STIX Two, Junicode, Pagella and Brill (measured only)."),
        numbers(),
        r"\end{document}", ""]), encoding="utf-8")
