r"""Vet the Munich (MDZ) book harvests against the Berner sheet, letter by letter (Nov 17 2026).

Usage: python -I -X utf8 scripts/vet_mdz.py [harvest dirs ...]
       (no arguments: every finished work/book_harvest_mdz/mdz_*_<face> plus the controls)

A Munich book may feed the fonts only if it is printed in the SAME fount as the sheet face.
For each harvest dir (one book, one face) this builds a quick letter average from ALL its crops
and compares it with the sheet's own average (the clean templates the harvest used,
work/<face>_avg3 / _avg3c):
  - every crop is binarised (Otsu), placed on the template canvas (1/4 of the average's
    up-sampled canvas, i.e. the working frame) with its baseline on the template's baseline
    and its ink centroid on the canvas centre;
  - the average is the mean of the crops after one trimming pass (crops whose IoU with the
    first mean is under 0.45 are left out, as mis-cuts); ink = mean >= 0.5;
  - IoU with the sheet letter (best over shifts of +-3 px), and split-half agreement (odd crops
    against even crops) as the book's own noise floor.
Book verdict: median IoU over the core lowercase (a c e i m n o r s u, d h l p q b t) against
the sheet face, against the OTHER size of the same style (S. Augustin <-> Cicero) as the
neighbouring-size control, and the harvest's scale (implied scan ppi = frame / scale, with the
frame calibrated on the accepted Frankfurt books at 400 ppi).
Controls: the accepted Frankfurt harvests (work/book_harvest_v8/ufm_*), which are the same
type by earlier checks, set the bar.
This only ranks and shows: the review sheet is for eye checking, and nothing here touches bk6,
the reject lists or the fonts.
Outputs: work/vet_mdz/<dir>.json, work/vet_mdz/<dir>.png (sheet | book for every letter,
letters the fonts lack marked), work/vet_mdz/SUMMARY.md.
"""
import sys, os, glob, json, time
from collections import defaultdict
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "work", "vet_mdz")
TPL = {"cic_roman": "cic_roman_avg3", "cic_italic": "cic_italic_avg3c",
       "sa_roman": "sa_roman_avg3c", "sa_italic": "sa_italic_avg3c"}
OTHER = {"cic_roman": "sa_roman", "sa_roman": "cic_roman", "cic_italic": "sa_italic", "sa_italic": "cic_italic"}
CORE = list("aceimnorsudhlpqbt")
FONT = {"cic_roman": "Garamont1592Cicero-Roman.otf", "cic_italic": "Garamont1592Cicero-Italic.otf",
        "sa_roman": "Garamont1592S.Augustin-Roman.otf", "sa_italic": "Garamont1592S.Augustin-Italic.otf"}
WANT = "ABCDEFGHIKLMNOPQRSTVXYZabcdefghilmnopqrstuvxyzjJUWwk0123456789&;:?!()æœſ"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def face_of(d):
    for f in TPL:
        if d.endswith(f):
            return f
    return None


def load_sheet(face):
    d = os.path.join(ROOT, "work", TPL[face])
    g = json.load(open(os.path.join(d, "glyphs.json"), encoding="utf-8"))
    up = g["up"]; H, W = g["height"] // up, g["width"] // up; base = g["base_row"] / up
    S = {}
    for gid, v in g["glyphs"].items():
        im = cv2.imread(os.path.join(d, f"avg_{gid}.png"), -1)
        if im is None:
            continue
        a = cv2.resize(im.astype(np.float32) / 65535, (W, H), interpolation=cv2.INTER_AREA)
        S[v["ch"]] = center(a >= 0.5)
    return S, (H, W, base)


def transfer(mask, src_geo, dst_geo):
    """Put a mask from one face's canvas onto another's: same scale (both are in the working
    frame), baseline on baseline, ink centroid on the centre."""
    Hs, Ws, bs = src_geo; Hd, Wd, bd = dst_geo
    out = np.zeros((Hd, Wd), bool)
    dy = int(round(bd - bs))
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return out
    dx = int(round(Wd / 2 - xs.mean()))
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < Hd) & (nx >= 0) & (nx < Wd)
    out[ny[ok], nx[ok]] = True
    return out


def center(mask):
    """Shift a mask horizontally so its ink centroid is on the canvas centre (rows untouched)."""
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return mask
    dx = int(round(mask.shape[1] / 2 - xs.mean()))
    return np.roll(mask, dx, axis=1)


def iou(a, b, r=3):
    best = 0.0
    for dy in range(-2, 3):
        for dx in range(-r, r + 1):
            s = np.roll(np.roll(b, dy, 0), dx, 1)
            u = (a | s).sum()
            if u:
                best = max(best, (a & s).sum() / u)
    return float(best)


def font_lacks(face):
    try:
        from fontTools.ttLib import TTFont
        cm = TTFont(os.path.join(ROOT, "fonts", FONT[face])).getBestCmap()
        have = {chr(c) for c in cm}
        return {c for c in WANT if c not in have}
    except Exception:
        return set()


def place(crop_path, inst, geo):
    H, W, base = geo
    g = cv2.imread(crop_path, cv2.IMREAD_GRAYSCALE)
    if g is None or g.size == 0:
        return None
    _, bw = cv2.threshold(g, 0, 1, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    by = inst["baseline"] - inst["crop"][1]            # baseline row inside the crop
    top = int(round(base - by))
    canvas = np.zeros((H, W), np.uint8)
    h, w = bw.shape
    ys, xs = np.nonzero(bw)
    if not len(xs):
        return None
    left = int(round(W / 2 - xs.mean()))
    y0, x0 = max(0, top), max(0, left)
    y1, x1 = min(H, top + h), min(W, left + w)
    if y1 <= y0 or x1 <= x0:
        return None
    canvas[y0:y1, x0:x1] = bw[y0 - top:y1 - top, x0 - left:x1 - left]
    return canvas


def average(stack):
    m = stack.mean(0)
    keep = [k for k in range(len(stack)) if (lambda a, b: (a & b).sum() / max(1, (a | b).sum()))(stack[k] > 0, m >= 0.5) >= 0.45]
    if len(keep) >= max(2, len(stack) // 4):
        m = stack[keep].mean(0)
    return m, len(keep)


def vet(d, sheets, frame):
    face = face_of(d)
    name = os.path.basename(d)
    S, geo = sheets[face]
    So0, geo_o = sheets[OTHER[face]]
    So = {c: transfer(m, geo_o, geo) for c, m in So0.items()}
    by_ch = defaultdict(list)
    scales = []
    for f in glob.glob(os.path.join(d, "p*", "instances.json")):
        js = json.load(open(f, encoding="utf-8"))
        scales.append(js["scale"])
        for i in js["instances"]:
            by_ch[i["ch"]].append((os.path.join(os.path.dirname(f), i["dir"], i["file"]), i))
    res = {"dir": name, "face": face, "scale": float(np.median(scales)) if scales else None, "letters": {}}
    if res["scale"] and frame.get(face):
        res["implied_ppi"] = round(frame[face] / res["scale"])
    avgs = {}
    for ch, items in sorted(by_ch.items(), key=lambda kv: -len(kv[1])):
        n_all = len(items)
        if n_all > 600:  # cap: 110k crops of "e" need 20 GB; 600 is plenty for an average
            items = [items[k] for k in np.random.default_rng(0).choice(n_all, 600, replace=False)]
        st = [c for c in (place(p, i, geo) for p, i in items) if c is not None]
        if len(st) < 3:
            res["letters"][ch] = {"n": len(st)}
            continue
        st = np.stack(st).astype(np.float32)
        m, kept = average(st)
        mask = center(m >= 0.5)
        half = iou(center(st[0::2].mean(0) >= 0.5), center(st[1::2].mean(0) >= 0.5))
        r = {"n": n_all, "used": len(st), "kept": kept, "split_half": round(half, 3)}
        if ch in S:
            r["iou_sheet"] = round(iou(mask, S[ch]), 3)
        if ch in So:
            r["iou_other_size"] = round(iou(mask, So[ch]), 3)
        res["letters"][ch] = r
        avgs[ch] = m
        del st
    core = [res["letters"][c] for c in CORE if c in res["letters"] and "iou_sheet" in res["letters"][c]]
    res["core_iou_sheet"] = round(float(np.median([r["iou_sheet"] for r in core])), 3) if core else None
    res["core_iou_other_size"] = round(float(np.median([r["iou_other_size"] for r in core if "iou_other_size" in r])), 3) if core else None
    res["core_split_half"] = round(float(np.median([r["split_half"] for r in core])), 3) if core else None
    lacks = font_lacks(face)
    res["font_lacks_found"] = {c: res["letters"][c]["n"] for c in sorted(lacks) if c in res["letters"] and res["letters"][c]["n"] >= 3}
    json.dump(res, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sheet_png(name, avgs, S, lacks, geo, res)
    return res


def sheet_png(name, avgs, S, lacks, geo, res):
    H, W, base = geo
    cells = []
    order = [c for c in WANT if c in avgs] + sorted(c for c in avgs if c not in WANT)
    for ch in order:
        a = (255 - avgs[ch] * 255).astype(np.uint8)
        s = (255 - S[ch].astype(np.uint8) * 255) if ch in S else np.full((H, W), 235, np.uint8)
        pair = cv2.cvtColor(np.hstack([s, np.full((H, 4), 128, np.uint8), a]), cv2.COLOR_GRAY2BGR)
        r = res["letters"][ch]
        col = (0, 0, 220) if ch in lacks else (0, 0, 0)
        txt = f"{ch if ch.isascii() else '?'} n{r['n']} " + (f"{r['iou_sheet']:.2f}" if "iou_sheet" in r else "new")
        cv2.putText(pair, txt, (4, 18), 0, 0.55, col, 2 if ch in lacks else 1)
        cells.append(cv2.resize(pair, (pair.shape[1] // 2, pair.shape[0] // 2), interpolation=cv2.INTER_AREA))
    if not cells:
        return
    per = 8
    while len(cells) % per:
        cells.append(np.full_like(cells[0], 255))
    rows = [np.hstack(cells[k:k + per]) for k in range(0, len(cells), per)]
    cv2.imwrite(os.path.join(OUT, name + ".png"), np.vstack(rows))


def main():
    os.makedirs(OUT, exist_ok=True)
    dirs = [a for a in sys.argv[1:] if os.path.isdir(a)]
    ctl = sorted(glob.glob(os.path.join(ROOT, "work", "book_harvest_v8", "ufm_*")))
    ctl = [d for d in ctl if face_of(d)]
    if not dirs:
        mdz = os.path.join(ROOT, "source", "books", "mdz")
        dirs = [d for d in sorted(glob.glob(os.path.join(ROOT, "work", "book_harvest_mdz", "mdz_*")))
                if os.path.isdir(d) and face_of(d)
                and os.path.exists(os.path.join(mdz, os.path.basename(d)[4:].rsplit("_", 2)[0], "harvested"))]
    sheets = {f: load_sheet(f) for f in TPL}
    # frame = scan ppi x harvest scale, from the accepted Frankfurt books (400 ppi)
    frame = {}
    for d in ctl:
        sc = [json.load(open(f, encoding="utf-8"))["scale"] for f in glob.glob(os.path.join(d, "p*", "instances.json"))]
        if sc:
            frame.setdefault(face_of(d), []).append(400 * float(np.median(sc)))
    frame = {k: float(np.median(v)) for k, v in frame.items()}
    log("frames (ppi x scale):", {k: round(v) for k, v in frame.items()})
    results = []
    for d in ([] if "--no-ctl" in sys.argv else ctl) + dirs:
        if os.path.exists(os.path.join(OUT, os.path.basename(d) + ".json")) and "--redo" not in sys.argv:
            results.append(json.load(open(os.path.join(OUT, os.path.basename(d) + ".json"), encoding="utf-8")))
            log("kept", os.path.basename(d)); continue
        log("vetting", os.path.basename(d))
        results.append(vet(d, sheets, frame))
        r = results[-1]
        log(" ", r["dir"], "core vs sheet", r["core_iou_sheet"], "vs other size", r["core_iou_other_size"],
            "split-half", r["core_split_half"], "ppi", r.get("implied_ppi"), "lacks found", r["font_lacks_found"])
    L = ["# Munich (MDZ) harvests vetted against the Berner sheet", "",
         f"Made {time.strftime('%Y-%m-%d %H:%M')} by scripts/vet_mdz.py. Core = median IoU of the lowercase "
         f"{''.join(CORE)} (book average vs sheet average). Controls = accepted Frankfurt books (book_harvest_v8).", "",
         "| Harvest | Core vs sheet | vs other size | Split-half | Implied ppi | Letters the font lacks (impressions) |",
         "|---|---|---|---|---|---|"]
    for r in results:
        tag = " (control)" if r["dir"].startswith("ufm_") else ""
        L.append(f"| {r['dir']}{tag} | {r['core_iou_sheet']} | {r['core_iou_other_size']} | {r['core_split_half']} | "
                 f"{r.get('implied_ppi', '')} | {' '.join(f'{c} {n}' for c, n in r['font_lacks_found'].items())} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    log("wrote", os.path.join(OUT, "SUMMARY.md"))


if __name__ == "__main__":
    main()
