"""Enlarged side-by-side of the letters the book threshold changes: control (3), R10, R20, then up to 5 real
sheet impressions of the letter (the 1592/1622 Berner sheets). Out: proofs/rich_test/cic_roman_letters.png"""
import os, sys, json, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "work", "glyphfix_dec03"))
from proof import draw_run  # noqa: E402

T = os.path.join(ROOT, "work", "_rich_test")
fonts = [(lbl, TTFont(os.path.join(T, d, "fonts", "Garamont1592Cicero-Roman.otf"))) for lbl, d in
         (("rule 3 (now)", "R3"), ("books <= 10", "R10"), ("books <= 20", "R20"))]
LET = list("Nhv&æfàlpbdsſ")
H = 150
inst = {}
for d in ("work/cic_roman_al_p0", "work/cic_roman_al_p1"):
    for i in json.load(open(os.path.join(ROOT, d, "instances.json"), encoding="utf-8"))["instances"]:
        inst.setdefault(i["ch"], []).append(os.path.join(ROOT, d, i["file"]))
cm = fonts[0][1].getBestCmap()
rows = []
fnt = ImageFont.truetype("arial.ttf", 22)
for ch in LET:
    g = cm.get(ord(ch))
    cells = [draw_run(f, [g], h=H).convert("L") for _, f in fonts]
    ims = []
    for p in inst.get(ch, [])[:5]:
        a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if a is None:
            continue
        a = a.astype(np.float32); a = a / a.max() if a.max() > 0 else a
        if a.mean() > 0.5:
            a = 1 - a
        im = Image.fromarray((255 - a * 255).clip(0, 255).astype(np.uint8))
        s = H / im.height; ims.append(im.resize((max(1, int(im.width * s)), H)))
    row = cells + [Image.new("L", (20, H), 255)] + ims
    w = 60 + sum(c.width + 12 for c in row)
    R = Image.new("L", (w, H + 10), 255); ImageDraw.Draw(R).text((8, H // 2 - 12), ch, fill=0, font=fnt)
    x = 60
    for c in row:
        R.paste(c, (x, 5)); x += c.width + 12
    rows.append(R)
W = max(r.width for r in rows)
head = Image.new("L", (W, 40), 255)
ImageDraw.Draw(head).text((60, 8), "rule 3 (now)  |  books help <= 10  |  books help <= 20   ||   real sheet impressions (1592/1622)", fill=0, font=fnt)
out = Image.new("L", (W, 40 + sum(r.height for r in rows)), 255); out.paste(head, (0, 0))
y = 40
for r in rows:
    out.paste(r, (0, y)); y += r.height
p = os.path.join(ROOT, "proofs", "rich_test", "cic_roman_letters.png"); out.save(p); print(p)
