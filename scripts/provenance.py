"""configs/provenance.json: where every glyph of every clean font comes from. The catalogue and fonts/COVERAGE.md print it.

Usage: python -I -X utf8 scripts/provenance.py      (needs the averages in work/, which are not in the repository)

Each entry is [source, count, note]. Sources:
  sheet   averaged from the Berner sheets          book    averaged from books in the same type
  both    sheets and books together                plate   one casting from the surviving matrices (Vervliet's figure)
  alias   the character shares another letter's sort   pair    two V's or v's
  partner taken from the other font of the same body
"""
import json, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from glyphnames import glyph_name

FACES = {"cic": "Cicero", "ga": "Garamond", "sa": "S.Augustin", "par": "Parangon"}
PLATE = {"cic_roman": "73a", "sa_roman": "97b", "ga_roman": "45a", "par_roman": "128b",
         "cic_italic": "270a", "sa_italic": "282a", "ga_italic": "250a", "par_italic": "298b"}
load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))


def main():
    repairs, swash, out = load("configs/repairs.json"), load("work/swash_dec15/swash_report.json"), {}
    for size, stem in FACES.items():
        fonts = {s: TTFont(os.path.join(ROOT, "fonts", f"Garamont1592{stem}-{s.title()}.otf")) for s in ("roman", "italic")}
        rec = {s: {} for s in fonts}
        for s, t in fonts.items():
            gs = t.getGlyphSet()
            for g in t.getGlyphOrder():
                p = DecomposingRecordingPen(gs); gs[g].draw(p); rec[s][g] = p.value
        for s, t in fonts.items():
            face = f"{size}_{s}"; cm = t.getBestCmap(); order = t.getGlyphOrder(); e = {}
            for v in load(f"work/{face}_avgV/glyphs.json")["glyphs"].values():
                g = glyph_name(v["ch"])[0]
                if g not in order: continue
                sh, bk = any("_al_p" in c for c in v["copies"]), any("_al_p" not in c for c in v["copies"])
                e[g] = ["plate", 1, PLATE[face]] if v.get("plate") else ["both" if sh and bk else "sheet" if sh else "book", v["n"], ""]
            for ch in swash.get(face, {}).get("added", {}):
                g = glyph_name(ch)[0]
                if g in order and g not in e: e[g] = ["plate", 1, PLATE[face]]
            for g, r in repairs[face].items():
                e[g] = ["plate", 1, PLATE[face]] if r["from"] == "plate" else [e[g][0], r.get("copies"), "chosen copies"]
            other = "italic" if s == "roman" else "roman"
            for u, g in cm.items():
                if g in e or u == 32: continue
                og = fonts[other].getBestCmap().get(u)
                e[g] = ["pair", 2, "V" if chr(u) == "W" else "v"] if chr(u) in "Ww" else \
                       ["partner", 1, other] if og and rec[other][og] == rec[s][g] else ["?", 0, ""]
            for g in order:                      # swash sorts of plate 298b; two glyphs whose copy was edited after borrowing
                if g.endswith(".swsh") and g not in e: e[g] = ["book", 13, ""] if (face, g) == ("sa_italic", "N.swsh") else ["plate", 1, PLATE[face]]
            if e.get("quoteright", ["?"])[0] == "?" and face == "sa_roman": e["quoteright"] = ["partner", 1, "italic"]
            chars = {}
            for u, g in sorted(cm.items()):
                if u != 32 and (own := glyph_name(chr(u))[0]) != g and chr(u) in "JU'": chars[chr(u)] = ["alias", 0, g]
            left = [g for g in order if g not in e and g not in (".notdef", "space")]
            bad = [g for g, v in e.items() if v[0] == "?"]
            print(face, len(e), "glyphs;", "unexplained:", bad + left)
            out[face] = {"glyphs": {g: e[g] for g in order if g in e}, "aliases": chars}
    lines = ["{"]
    for i, (f, v) in enumerate(out.items()):
        lines.append(f' "{f}": {{"aliases": {json.dumps(v["aliases"])},\n  "glyphs": {{')
        gl = [f'   {json.dumps(g)}: {json.dumps(x)}' for g, x in v["glyphs"].items()]
        lines.append(",\n".join(gl) + "}}" + ("," if i < len(out) - 1 else ""))
    open(os.path.join(ROOT, "configs", "provenance.json"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n}\n")


if __name__ == "__main__":
    main()
