"""Before/after proof of the v6 book merge, one face per image.

Usage: python -I proof_v6.py <old.otf> <new.otf> <pitch_px> <out.png> <sheet instances_dir>... [--text=<sample>]

One row per glyph that is new or whose outline changed: label | up to 3 sheet
impressions (grey; none = the sheet never shows it) | current font (black) | v6 font
(blue). Under the rows, a sample text set in both fonts by their advance widths.
"""
import sys, os, json
import cv2, numpy as np
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proof import PolyPen  # noqa: E402
from glyphnames import NAMES  # noqa: E402

H, W, BASE = 120, 100, 86


def glyph_img(font, name, s):
    gs = font.getGlyphSet(); t = np.zeros((H, W), np.uint8)
    if name not in gs:
        return t
    pp = PolyPen(gs); gs[name].draw(pp)
    if not pp.polys:
        return t
    SS = 4; m = np.zeros((H * SS, W * SS), np.uint8)
    xs = np.concatenate([np.array(p)[:, 0] for p in pp.polys]); x0 = xs.min()
    for p in pp.polys:
        q = np.array([[((x - x0) * s + 10) * SS, (BASE - y * s) * SS] for x, y in p], np.int32)
        u = np.zeros_like(m); cv2.fillPoly(u, [q], 255); m ^= u
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)


def outline_sig(font, name):
    gs = font.getGlyphSet(); pp = PolyPen(gs); gs[name].draw(pp)
    return tuple(round(v) for p in pp.polys for xy in p for v in xy)


def set_line(font, text, s, color):
    cmap = font.getBestCmap(); hm = font["hmtx"]; gs = font.getGlyphSet()
    names, i = [], 0
    while i < len(text):
        for L in (3, 2, 1):
            seg = text[i:i + L]
            nm = NAMES.get(seg) if len(seg) > 1 else (cmap.get(ord(seg)) if seg != " " else "space")
            if nm and (nm in gs or nm == "space"):
                names.append(nm); i += L; break
        else:
            names.append(None); i += 1
    width = int(sum((hm[n][0] if n and n in hm.metrics else 300) * s for n in names)) + 40
    img = np.full((H, width, 3), 255, np.uint8); x = 20.0
    for n in names:
        adv = hm[n][0] if n and n in hm.metrics else 300
        if n and n != "space":
            pp = PolyPen(gs); gs[n].draw(pp); SS = 4
            m = np.zeros((H * SS, width * SS), np.uint8)
            for p in pp.polys:
                q = np.array([[(x + px * s) * SS, (BASE - py * s) * SS] for px, py in p], np.int32)
                u = np.zeros_like(m); cv2.fillPoly(u, [q], 255); m ^= u
            a = cv2.resize(m, (width, H), interpolation=cv2.INTER_AREA) / 255.0
            for c in range(3):
                img[:, :, c] = (img[:, :, c] * (1 - a) + color[c] * a).astype(np.uint8)
        elif n is None:
            cv2.rectangle(img, (int(x) + 4, BASE - 40), (int(x + adv * s) - 4, BASE), (0, 0, 230), 1)
        x += adv * s
    return img


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--text=")]
    text = next((a[7:] for a in sys.argv[1:] if a.startswith("--text=")), None)
    oldp, newp, pitch, outp, dirs = args[0], args[1], float(args[2]), args[3], args[4:]
    old, new = TTFont(oldp), TTFont(newp); s = pitch / 1000
    inv = {v: k for k, v in NAMES.items()}
    cmap = {v: chr(k) for k, v in new.getBestCmap().items()}
    sheet = {}
    for d in dirs:
        meta = json.load(open(os.path.join(d, "instances.json"), encoding="utf-8"))
        for i in meta["instances"]:
            if len(sheet.setdefault(i["ch"], [])) < 3:
                a = cv2.imread(os.path.join(d, i["file"]), 0)
                t = np.full((H, W), 255, np.uint8)
                oy = BASE - int(round(i["baseline"] - i["crop"][1])); ox = 10 - (i["x0"] - i["crop"][0])
                y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(H, oy + a.shape[0]), min(W, ox + a.shape[1])
                if y1 > y0 and x1 > x0:
                    t[y0:y1, x0:x1] = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
                sheet[i["ch"]].append(t)
    ogs = old.getGlyphSet(); rows = []
    for name in new.getGlyphOrder():
        if name in (".notdef", "space") or name.endswith(".imp") or "." in name and name.split(".")[-1].isdigit():
            continue
        ch = cmap.get(name) or inv.get(name) or name
        isnew = name not in ogs
        if not isnew:
            # a re-run re-traces every outline: only show shapes that really moved
            a_, b_ = glyph_img(old, name, s) > 127, glyph_img(new, name, s) > 127
            if (a_ & b_).sum() / max(1, (a_ | b_).sum()) > 0.95:
                continue
        lab = np.full((H, 110, 3), 255, np.uint8)
        cv2.putText(lab, ch.encode("ascii", "replace").decode() if len(ch) <= 3 else name[:9], (4, 50), 0, 0.8, 0, 2)
        cv2.putText(lab, "NEW" if isnew else "changed", (4, 84), 0, 0.5, (0, 0, 200) if isnew else (0, 120, 0), 1)
        cells = [lab]
        sh = sheet.get(ch, [])
        for k in range(3):
            t = sh[k] if k < len(sh) else np.full((H, W), 255, np.uint8)
            cells.append(cv2.cvtColor(t, cv2.COLOR_GRAY2BGR))
        cells.append(np.full((H, 8, 3), 210, np.uint8))
        o = glyph_img(old, name, s) if not isnew else np.zeros((H, W), np.uint8)
        cells.append(cv2.cvtColor(255 - o, cv2.COLOR_GRAY2BGR))
        n = glyph_img(new, name, s) / 255.0
        b = np.full((H, W, 3), 255, np.uint8)
        for c, v in enumerate((200, 60, 0)):
            b[:, :, c] = (255 * (1 - n) + v * n).astype(np.uint8)
        cells.append(b)
        rows.append(np.hstack(cells))
    out = [np.vstack(rows)] if rows else []
    if text:
        for part in text.split("|"):
            for f, col in ((old, (0, 0, 0)), (new, (200, 60, 0))):
                out.append(set_line(f, part.strip(), s, col))
    wmax = max(r.shape[1] for r in out)
    img = np.vstack([np.hstack([r, np.full((r.shape[0], wmax - r.shape[1], 3), 255, np.uint8)]) for r in out])
    cv2.imwrite(outp, img)
    print(outp, len(rows), "glyphs new or changed")


if __name__ == "__main__":
    main()
