"""specimen/specimen.typ: the 1592 sheet's own text, line for line, in the font of each fount.

Usage: python -I -X utf8 scripts/garamont_specimen.py
then:  typst compile --ignore-system-fonts --font-path fonts/ttf specimen/specimen.typ specimen/Garamont1592_specimen.pdf
"""
import os, re
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = [("Parangon", "Parangon", "parangon", 17.7), ("S. Augustin", "S.Augustin", "saugustin", 13.3), ("Cicero", "Cicero", "cicero", 11.3), ("Garamond", "Garamond", "garamond", 9.4)]
WHO = {"roman": "Garamont", "italic": "Granjon"}


def typ(line):
    """One line of a transcription as Typst: swash sorts through the swsh feature, other sorts as plain letters."""
    out = []
    for part in re.split(r"(\{[^}]*\})", line):
        m = re.fullmatch(r"\{(.+?)(\.sw|\.alt)?\}", part)
        s = m.group(1) if m else part
        if s: out.append(f'#text(features: ("swsh",))[#"{s}"]' if m and m.group(2) == ".sw" else f'#"{s}"')
    return "".join(out)


def main():
    o = ['#set page(paper: "a4", margin: (x: 18mm, y: 16mm), footer: context align(center, text(font: "Libertinus Serif", size: 8pt, fill: luma(110), counter(page).display())))',
         '#set par(justify: false, spacing: 0pt)', '#let lab(t) = text(font: "Libertinus Serif", style: "normal", size: 8pt, fill: rgb("#8a2b1d"), t)',
         '#align(center)[#text(font: "Garamont 1592 Parangon", size: 32pt)[Garamont 1592] #v(2mm) #text(font: "Garamont 1592 Cicero", style: "italic", size: 13pt)[Romans of Claude Garamont, italics of Robert Granjon]]',
         '#v(3mm)', '#text(font: "Libertinus Serif", size: 8.5pt)[Each font sets the text of its own block on Conrad Berner’s sheet of 1592, with its line breaks (from Isaiah 53 to 55, as the founder set it); torn passages, and lines with a letter the font lacks, are left out. First at the measured body, the size it printed at, then enlarged, with the Impression version below. Nothing is set in a fallback font.]', '#v(6mm)']
    for name, stem, key, body in SIZES:
        for st in ("roman", "italic"):
            L = [l for l in open(os.path.join(ROOT, "transcriptions", f"{key}_{st}_1592.txt"), encoding="utf-8").read().splitlines() if l.strip()]
            imp = TTFont(os.path.join(ROOT, "fonts", f"Garamont1592{stem}Impression-{st.title()}.otf"))["name"].getDebugName(1)
            has = TTFont(os.path.join(ROOT, "fonts", f"Garamont1592{stem}-{st.title()}.otf")).getBestCmap()
            lack = {c for l in L for c in re.sub(r"[{}]|\.sw|\.alt", "", l) if ord(c) not in has}
            if lack: print(name, st, "lacks", lack, "- those lines are left out")
            L = [l for l in L if not any(c in l for c in lack)]
            def block(fam, size, ls):
                return (f'#block(breakable: false)[#set text(font: "{fam}", style: "{"italic" if st == "italic" else "normal"}", size: {size}pt, hyphenate: false, features: ("liga", "hlig", "dlig"), top-edge: "ascender", bottom-edge: "descender")\n#set par(leading: 0pt)\n'
                        + " #linebreak()\n".join(typ(l) for l in ls) + "]")
            big = max(20, round(body * 1.35, 1)); few, n = [], 0
            for w in " ".join(L[1:] + L[:1]).split():       # about two lines
                if (n + len(w)) * big * 0.43 > 950: break
                few.append(w); n += len(w) + 1
            few = [" ".join(few)]
            o.append(f'#lab[{name} {st} · {WHO[st]} · body {body} pt] #v(1.5mm)'); o.append(block(f"Garamont 1592 {name}", body, L)); o.append("#v(3mm)")
            o.append(f"#block(breakable: false)[#lab[{big} pt] #v(1mm) " + block(f"Garamont 1592 {name}", big, few) + "\n#v(1.5mm) #lab[Impression] #v(1mm) " + block(imp, big, few) + "]\n#v(7mm)")
    open(os.path.join(ROOT, "specimen", "specimen.typ"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")


main()
