"""Before/after proof for the v6 book merge: current font vs candidate, per face.

Usage: python -I proof_v6_grid.py <old.otf> <new.otf> <out.png> [--title=..] [--doubt=I,longs_t,..]

Top: every glyph either font has (by glyph name, so ligatures show), in two rows
(current / candidate); a glyph the candidate adds is boxed green, one it loses is
boxed grey, a doubtful one (--doubt, glyph names) is boxed red. Below: the same Latin
text set in both fonts with setline.py's own layout (ligatures + advance widths).
"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proof import PolyPen  # noqa: E402
from setline import render  # noqa: E402

EM = 64
TEXT = ["Quod ſi effectum ſufficit, & ſtudium officij pacem quærit,",
        "Hieronymus Zacharias Xenophon Kalendis, huic vix iuſto zelo",
        "ACTA PRIMA. Beatus vir qui non abiit in conſilio impiorum,",
        "Diffunditur gratia in labijs tuis: propterea benedixit te Deus.",
        "Gloria, Iuſtitia, Fortitudo, Nobilitas, Res publica, Vrbs."]


def glyph(f, name, em=EM, SS=4):
    gs, hm = f.getGlyphSet(), f["hmtx"]
    s = em / 1000 * SS; w = int((max(hm[name][0], 400) + 500) * s); h = int(1.5 * em * SS)
    m = np.zeros((h, w), np.uint8); base = 1.05 * em * SS
    pp = PolyPen(gs); gs[name].draw(pp)
    for p in pp.polys:
        q = np.array([[250 * s + px * s, base - py * s] for px, py in p], np.int32)
        t = np.zeros_like(m); cv2.fillPoly(t, [q], 255); m ^= t
    return Image.fromarray(255 - cv2.resize(m, (w // SS, h // SS), interpolation=cv2.INTER_AREA))


def main():
    old, new, out = sys.argv[1:4]
    title = next((a.split("=", 1)[1] for a in sys.argv[4:] if a.startswith("--title=")), "")
    doubt = set(next((a.split("=", 1)[1].split(",") for a in sys.argv[4:] if a.startswith("--doubt=")), []))
    fo, fn = TTFont(old), TTFont(new)
    go = [g for g in fo.getGlyphOrder() if g not in (".notdef", "space")]
    gn = [g for g in fn.getGlyphOrder() if g not in (".notdef", "space")]
    names = gn + [g for g in go if g not in gn]
    lab = ImageFont.truetype("arial.ttf", 15)
    cell, per = 104, 24
    nrow = -(-len(names) // per)
    tiles = []
    for r in range(nrow):
        part = names[r * per:(r + 1) * per]
        row = Image.new("RGB", (110 + per * cell, 2 * cell + 26), "white"); d = ImageDraw.Draw(row)
        d.text((8, cell // 2), "current", font=lab, fill="black"); d.text((8, cell + cell // 2), "v6", font=lab, fill="black")
        for k, nm in enumerate(part):
            x = 110 + k * cell
            for j, (f, have) in enumerate(((fo, go), (fn, gn))):
                y = j * cell
                if nm in have:
                    g = glyph(f, nm); g.thumbnail((cell - 8, cell - 8)); row.paste(g, (x + 4, y + 4))
                col = None
                if j == 1 and nm in gn and nm not in go: col = (0, 160, 0)
                if j == 1 and nm in go and nm not in gn: col = (150, 150, 150)
                if j == 1 and nm in doubt: col = (220, 0, 0)
                if col: d.rectangle([x + 1, y + 1, x + cell - 2, y + cell - 2], outline=col, width=4)
            d.text((x + 4, 2 * cell + 4), nm[:13], font=lab, fill=(90, 90, 90))
        tiles.append(row)
    blocks = []
    for nm, p in (("current", old), ("v6 candidate", new)):
        im = Image.fromarray(render(p, EM, TEXT)).convert("RGB")
        hd = Image.new("RGB", (im.width, 30), "white"); ImageDraw.Draw(hd).text((8, 6), nm, font=ImageFont.truetype("arial.ttf", 20), fill=(30, 30, 140))
        blocks += [hd, im]
    W = max(t.width for t in tiles + blocks)
    hdr = Image.new("RGB", (W, 50), "white")
    ImageDraw.Draw(hdr).text((10, 10), title + "   (green = added, red = doubtful, grey = lost)", font=ImageFont.truetype("arial.ttf", 26), fill=(30, 30, 140))
    parts = [hdr] + tiles + blocks
    img = Image.new("RGB", (W, sum(t.height for t in parts)), "white"); y = 0
    for t in parts:
        img.paste(t, (0, y)); y += t.height
    img.save(out)
    add = [g for g in gn if g not in go]; lost = [g for g in go if g not in gn]
    print(out, f"current {len(go)} glyphs, v6 {len(gn)}; added {' '.join(add) or '-'}; lost {' '.join(lost) or '-'}")


if __name__ == "__main__":
    main()
