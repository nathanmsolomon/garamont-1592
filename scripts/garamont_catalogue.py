"""specimen/catalogue.typ: every glyph of the sixteen Garamont 1592 fonts, where each came from, and what each font lacks.

Usage: python -I -X utf8 scripts/garamont_catalogue.py
then:  typst compile --ignore-system-fonts --font-path fonts/ttf specimen/catalogue.typ specimen/Garamont1592_catalogue.pdf

Reads the fonts and configs/provenance.json. Nothing is set in a fallback font: what a font lacks is listed, not drawn.
"""
import json, os
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROV = json.load(open(os.path.join(ROOT, "configs", "provenance.json"), encoding="utf-8"))
SIZES = [("Parangon", "Parangon", "par", 17.7), ("S. Augustin", "S.Augustin", "sa", 13.3), ("Cicero", "Cicero", "cic", 11.3), ("Garamond", "Garamond", "ga", 9.4)]
EXPECTED = list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzſæœ0123456789.,;:?!()&-’à")
COMP = {"longs": "ſ"}


def q(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def glyphs(t):
    """(glyph, text to set, features) for every glyph that can be typed."""
    cm = t.getBestCmap(); rev = {}
    for u, g in sorted(cm.items()):
        if u != 32 and not (0xFB00 <= u <= 0xFB06): rev.setdefault(g, chr(u))
    out = {g: (c, ()) for g, c in rev.items()}
    for f in t["GSUB"].table.FeatureList.FeatureRecord:
        for li in f.Feature.LookupListIndex:
            for st in t["GSUB"].table.LookupList.Lookup[li].SubTable:
                st = getattr(st, "ExtSubTable", st)
                for a, ls in getattr(st, "ligatures", {}).items():
                    for l in ls:
                        if l.LigGlyph not in out: out[l.LigGlyph] = ("".join(rev[x] for x in [a] + l.Component), ("liga", "dlig", "hlig"))
                if f.FeatureTag in ("swsh", "ss02"):
                    for a, b in getattr(st, "mapping", {}).items():
                        if a in rev: out.setdefault(b, (rev[a], (f.FeatureTag,)))
    for g in t.getGlyphOrder():                 # e and m with swash tails are set only at the end of a word
        if g.endswith(".swsh") and g not in out: out[g] = (g[0], ("swsh",))
    return out


def source(v):
    k, n, note = v
    n = f" · {n}" if n else ""
    return {"sheet": "sheets" + n, "book": "books" + n, "both": "mixed" + n, "plate": f"plate {note}", "pair": f"two {note}’s",
            "partner": f"from the {note}"}[k]


def main():
    o = ['#set page(paper: "a4", margin: (x: 15mm, y: 15mm), footer: context align(center, text(size: 8pt, fill: luma(110), counter(page).display())))',
         '#set text(font: "Libertinus Serif", size: 9pt)', '#let lab(t) = text(font: "Libertinus Serif", style: "normal", size: 6pt, fill: luma(90), t)',
         '#align(center)[#text(font: "Garamont 1592 Parangon", size: 28pt)[Garamont 1592] #v(1mm) #text(size: 10pt)[Catalogue of the fonts: every glyph, where it came from, and what each font lacks]]', '#v(4mm)',
         '#text(size: 8.5pt)[Romans by Claude Garamont, italics by Robert Granjon, from the Egenolff-Berner specimens of 1592 and 1622. Under each glyph is its source. '
         '*sheets · 37*: averaged from 37 impressions on the two specimens. *books · 82*: averaged from 82 impressions in books printed in the same type. '
         '*mixed · 97*: both together. *plate 73a*: a single casting from the surviving matrices, figure 73a in Vervliet’s _Conspectus_, thickened to the weight of the print. '
         '*from the roman* or *italic*: taken from the other font of the same body. The second row of each block is the Impression version, which has the same characters. Nothing is set in a fallback font.]', '#v(4mm)']
    for name, stem, key, body in SIZES:
        for style in ("Roman", "Italic"):
            t = TTFont(os.path.join(ROOT, "fonts", f"Garamont1592{stem}-{style}.otf")); P = PROV[f"{key}_{style.lower()}"]; cm = t.getBestCmap()
            G = glyphs(t); sty = "italic" if style == "Italic" else "normal"
            order = sorted(G, key=lambda g: (3 if g.endswith((".swsh", ".alt")) else 2 if len(G[g][0]) > 1 else 0 if G[g][0].isupper() else 1 if G[g][0].isalpha() else 1.4 if G[g][0].isdigit() else 1.6, G[g][0].replace("ſ", "sz").replace("æ", "az").replace("à", "ay").replace("œ", "oz")))
            miss = [c for c in EXPECTED if ord(c) not in cm]; hidden = [g for g in t.getGlyphOrder() if g not in G and g not in (".notdef", "space")]
            fam = [f"Garamont 1592 {name}", TTFont(os.path.join(ROOT, "fonts", f"Garamont1592{stem}Impression-{style}.otf"))["name"].getDebugName(1)]
            o.append(f'#heading(level: 2)[{name} {style.lower()}: {len(G) + len(hidden)} glyphs, body {body} pt] #v(2mm)')
            cells = []
            for g in order:
                s, ft = G[g]; F = "(" + "".join(f'"{x}", ' for x in ft) + ")"
                T = " #linebreak() ".join(f'#text(font: {q(f)}, style: "{sty}", size: 23pt, features: {F}, top-edge: "ascender", bottom-edge: "descender", {q(s)})' for f in fam)
                cells.append(f'box(width: 100%)[#align(center)[{T} #linebreak() #lab[{source(P["glyphs"][g])}]]]')
            o.append("#grid(columns: 11, row-gutter: 3mm, column-gutter: 1mm,\n  " + ",\n  ".join(cells) + ")")
            al = [f"{c} is set with the font’s {g}" for c, (_, _, g) in P["aliases"].items() if c in "JU"]
            notes = [" and ".join(al) + "." if al else "", ("Alternates in the file that need glyph access: " + ", ".join(hidden).replace("ampersand", "&") + ".") if hidden else ""]
            o.append(f'#v(2mm) #text(size: 8.5pt)[*Not in this font:* {" ".join(miss) or "nothing of the usual set"}. {" ".join(notes)}]\n#v(7mm)')
            print(name, style, len(G), "shown; missing", " ".join(miss), "; unreachable", hidden)
    open(os.path.join(ROOT, "specimen", "catalogue.typ"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")


main()
