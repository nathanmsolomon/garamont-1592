"""By-eye review sheet for the letters a book harvest will supply to a face.

Usage: python -I review_book_v6.py <sheet avg dir> <out.png> <packed book dir> [--rare=3] [--chars=a,b]

Only letters the sheet lacks or shows <= rare times are drawn (average.py uses book
impressions for no others). Each row, for one letter:
  label (count) | sheet average (if any, red border) | median of the book impressions
  (blue border) | 20 impressions spread evenly from best to median fit | the 12 worst
  fits (grey band before them), each captioned with its index in the review list
Impressions are placed on the baseline and left ink edge, as average.py places them,
and scored by NCC against the median. A row's index list is written next to the PNG
(<out>.json: {ch: [src, ...]} in score order) so a doubtful impression can be named
and rejected by its src key.
"""
import sys, os, json, glob
import numpy as np, cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glyphnames import NAMES  # noqa: E402

H, W, BASE = 96, 84, 70     # tile and baseline row, in book-crop px


def tile(crop, inst):
    t = np.full((H, W), 255, np.uint8)
    oy = BASE - int(round(inst["baseline"] - inst["crop"][1]))
    ox = 14 - (inst["x0"] - inst["crop"][0])
    y0, x0 = max(0, oy), max(0, ox)
    y1, x1 = min(H, oy + crop.shape[0]), min(W, ox + crop.shape[1])
    if y1 > y0 and x1 > x0:
        t[y0:y1, x0:x1] = crop[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    return t


def ncc(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def border(t, col):
    c = cv2.cvtColor(t, cv2.COLOR_GRAY2BGR); cv2.rectangle(c, (0, 0), (W - 1, H - 1), col, 2); return c


def main():
    avg, outp, book = sys.argv[1:4]
    rare = int(next((a.split("=")[1] for a in sys.argv[4:] if a.startswith("--rare=")), 3))
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv[4:] if a.startswith("--chars=")), None)
    g = json.load(open(os.path.join(avg, "glyphs.json"), encoding="utf-8"))
    sheet = {v["ch"]: (gid, v["n"]) for gid, v in g["glyphs"].items()}
    per = {}
    for pj in sorted(glob.glob(os.path.join(book, "*", "instances.json"))):
        for i in json.load(open(pj, encoding="utf-8"))["instances"]:
            ch = i["ch"]
            if ch in sheet and sheet[ch][1] > rare:
                continue
            if not (ch in NAMES or (len(ch) == 1 and ch.isascii() and ch.isalnum())):
                continue
            per.setdefault(ch, []).append((os.path.dirname(pj), i))
    rng = np.random.default_rng(0)
    rows, index = [], {}
    for ch in sorted(per, key=lambda c: (-len(per[c]), c)):
        if only and ch not in only:
            continue
        items = per[ch]
        if len(items) > 300:
            items = [items[k] for k in sorted(rng.choice(len(items), 300, replace=False))]
        tiles = []
        for d, i in items:
            a = cv2.imread(os.path.join(d, i["file"]), 0)
            if a is not None:
                tiles.append((tile(a, i), i["src"]))
        if not tiles:
            continue
        st = np.array([255 - t for t, _ in tiles], np.float32)
        med = np.median(st, 0)
        sc = np.array([ncc(s, med) for s in st])
        order = np.argsort(-sc)
        index[ch] = [[tiles[k][1], round(float(sc[k]), 3)] for k in order]
        n = len(order)
        good = order[np.unique(np.linspace(0, max(0, n // 2), min(20, n)).astype(int))] if n > 32 else order[:max(0, n - 12)] if n > 12 else order
        bad = order[-12:] if n > 12 else []
        cells = []
        lab = np.full((H, 120), 255, np.uint8)
        cv2.putText(lab, f"{ch.encode('ascii', 'replace').decode()}", (4, 40), 0, 0.8, 0, 2)
        cv2.putText(lab, f"book {len(per[ch])}", (4, 66), 0, 0.45, 0, 1)
        cv2.putText(lab, f"sheet {sheet.get(ch, (0, 0))[1]}", (4, 86), 0, 0.45, 0, 1)
        cells.append(cv2.cvtColor(lab, cv2.COLOR_GRAY2BGR))
        if ch in sheet:
            a = cv2.imread(os.path.join(avg, f"avg_{sheet[ch][0]}.png"), -1).astype(np.float32) / 65535
            # the sheet average is at UP x scan px; book crops are at template px (= sheet scan px)
            a = cv2.resize(a, None, fx=1 / g["up"], fy=1 / g["up"], interpolation=cv2.INTER_AREA)
            t = np.full((H, W), 255, np.uint8)
            cols = np.where((a > 0.3).any(0))[0]; c0 = cols[0] if len(cols) else 0
            oy = BASE - int(round(g["base_row"] / g["up"]))     # base_row is in UP px
            ox = 14 - c0
            im = (255 - np.clip(a, 0, 1) * 255).astype(np.uint8)
            y0, x0 = max(0, oy), max(0, ox); y1, x1 = min(H, oy + im.shape[0]), min(W, ox + im.shape[1])
            if y1 > y0 and x1 > x0:
                t[y0:y1, x0:x1] = im[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            cells.append(border(t, (0, 0, 220)))
        else:
            cells.append(np.full((H, W, 3), 255, np.uint8))
        cells.append(border((255 - np.clip(med, 0, 255)).astype(np.uint8), (220, 0, 0)))
        rank = {int(k): r for r, k in enumerate(order)}
        for grp, shade in ((good, None), (bad, 200)):
            if shade is not None and len(bad):
                cells.append(np.full((H, 10, 3), shade, np.uint8))
            for k in grp:
                c = cv2.cvtColor(tiles[k][0], cv2.COLOR_GRAY2BGR)
                cv2.putText(c, str(rank[int(k)]), (2, H - 4), 0, 0.33, (0, 140, 0), 1)
                cells.append(c)
        rows.append(np.hstack(cells))
    if not rows:
        print("nothing to review"); return
    wmax = max(r.shape[1] for r in rows)
    sheet_img = np.vstack([np.hstack([r, np.full((H, wmax - r.shape[1], 3), 255, np.uint8)]) for r in rows])
    cv2.imwrite(outp, sheet_img)
    json.dump(index, open(os.path.splitext(outp)[0] + ".json", "w", encoding="utf-8"), ensure_ascii=False)
    print(outp, len(rows), "letters:", " ".join(f"{c}:{len(per[c])}" for c in sorted(per, key=lambda c: -len(per[c]))))


if __name__ == "__main__":
    main()
