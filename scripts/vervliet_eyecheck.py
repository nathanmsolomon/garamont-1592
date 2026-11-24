"""Eye-check sheet: for each alphabet, the letters its font lacks (plate, scaled and weighted), next to two
letters the font has (plate vs font), so shape and weight can be judged together."""
import sys, os, json, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vervliet_plates as V
from PIL import Image, ImageDraw
OUT = os.path.join(V.OUT, "eyecheck"); os.makedirs(OUT, exist_ok=True)
for f in sorted(os.listdir(V.OUT)):
    if not (f.startswith("v") and f.endswith(".json")):
        continue
    r = json.load(open(os.path.join(V.OUT, f), encoding="utf-8"))
    T, geo = V.load_template(r["face"]); H, W, b = geo
    F = V.font_masks(r["face"], T, geo)
    def tile(lab, src):
        if src == "plate":
            safe = "".join(f"{ord(c):04X}" for c in lab)
            im = cv2.imread(os.path.join(V.OUT, r["id"], safe + ".png"), 0)
        else:
            m = F.get(lab); im = None if m is None else (255 - V.center(m).astype(np.uint8) * 255)
        if im is None:
            im = np.full((H, W), 235, np.uint8)
        im = im[int(H * .12):int(H * .9), int(W * .2):int(W * .8)]
        pil = Image.fromarray(im).convert("RGB"); d = ImageDraw.Draw(pil)
        d.text((3, 2), f"{lab} {src}", fill=(200, 0, 0) if src == "plate" else (0, 0, 200))
        return np.array(pil)
    ctx = [c for c in ("n", "o", "H", "O") if c in r["letters"] and c in F][:2]
    cells = []
    for c in ctx:
        cells += [tile(c, "plate"), tile(c, "font")]
    cells += [tile(c, "plate") for c in r["font_lacks"]]
    per = 10
    rows = [np.hstack(cells[i:i + per] + [np.full_like(cells[0], 255)] * (per - len(cells[i:i + per]))) for i in range(0, len(cells), per)]
    cv2.imwrite(os.path.join(OUT, r["id"] + ".png"), np.vstack(rows)[:, :, ::-1])
    print(r["id"], len(r["font_lacks"]))
