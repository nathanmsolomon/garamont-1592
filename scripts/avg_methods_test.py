"""Compare ways of combining a letter's impressions into one outline (experiment, Dec 3 2026).

Usage: python -I avg_methods_test.py <stacks dir> <out.png>

Input: per-glyph .npz files written by average.py with CASLON_DUMP_STACK set (the
registered, congealed impressions the build's mean is made from).

Every method yields a density-like image; all are then finished the same way as
build.py's clean variant (blur 1.5, threshold matched to the real impressions' ink
area, hairline recovery, potrace), so every column has the same weight and only the
way the impressions are combined differs. A last column traces the best method with
corner-keeping potrace settings, to separate the averaging from the trace.
"""
import sys, os, glob, json
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import potrace  # noqa: E402
from build import recover_hairlines, _thr_for_area  # noqa: E402


def sdf(mask):
    m = mask.astype(np.uint8)
    inside = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    outside = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    return outside - inside           # negative inside the ink


def from_sdf(d, soft=2.0):
    return 1.0 / (1.0 + np.exp(np.clip(d / soft, -50, 50)))


def sdf_mean(stack, tots):
    acc = np.zeros(stack.shape[1:], np.float32)
    for s, t in zip(stack, tots):
        acc += sdf(s.astype(np.float32) > t)
    return from_sdf(acc / len(stack))


def ncc(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def sharpness(s, t):
    """Edge crispness: mean gradient across the impression's own edge, divided by its
    ink contrast (a smeared or under-inked print scores low)."""
    s = s.astype(np.float32)
    g = np.hypot(cv2.Sobel(s, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(s, cv2.CV_32F, 0, 1, ksize=3))
    m = s > t
    edge = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) != cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8))
    if not edge.any():
        return 0.0
    return float(g[edge].mean())


def methods(z, cur_png):
    st = z["stack"].astype(np.float32); un = z["unwarped"].astype(np.float32); tots = z["tots"]
    n = len(st)
    out = {}
    # the build's own averaged image (mean, with its few-impression vote and smoothing)
    out["current (mean)"] = cv2.imread(cur_png, -1).astype(np.float32) / 65535
    mean = np.clip(st.mean(0), 0, 1)
    out["median"] = np.clip(np.median(st, 0), 0, 1)
    out["shape average (SDF)"] = sdf_mean(st, tots)
    corr = np.array([ncc(s, mean) for s in st])
    best = int(np.argmax(corr))
    out["medoid (one real print)"] = np.clip(un[best] if len(un) == n else st[best], 0, 1)
    # best-k: rank by agreement with the consensus and by edge sharpness
    sh = np.array([sharpness(s, t) for s, t in zip(st, tots)])
    rank = np.argsort(np.argsort(-corr)) + np.argsort(np.argsort(-sh))
    k = max(3, min(n, int(round(0.15 * n)), 25)) if n >= 6 else n
    top = np.argsort(rank)[:k]
    out[f"best-k + SDF"] = sdf_mean(st[top], tots[top])
    return out, n, k


def finish(a, tgt, sharp_trace=False):
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.5)
    thr = _thr_for_area(a, tgt) if tgt else 0.5
    mask = recover_hairlines(a, a > thr, thr)
    n, lab, stt, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if n > 1:
        big = stt[1:, 4].max()
        mask = np.isin(lab, [i for i in range(1, n) if stt[i, 4] > max(150, 0.02 * big)])
    bm = potrace.Bitmap(~mask)
    if sharp_trace:
        path = bm.trace(turdsize=60, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                        alphamax=0.8, opticurve=True, opttolerance=0.15)
    else:
        path = bm.trace(turdsize=60, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                        alphamax=1.0, opticurve=True, opttolerance=0.3)
    return path


def bez(p0, c1, c2, p1, n=24):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * c1 + 3 * (1 - t) * t * t * c2 + (t ** 3) * p1


def raster(path, shape, scale):
    """Fill the traced outline (even-odd) at scale, anti-aliased by 4x supersampling."""
    ss = 4
    H, W = int(shape[0] * scale * ss), int(shape[1] * scale * ss)
    img = np.zeros((H, W), np.uint8)
    for curve in path:
        pts = [np.array([curve.start_point.x, curve.start_point.y])]
        for seg in curve.segments:
            e = np.array([seg.end_point.x, seg.end_point.y])
            if seg.is_corner:
                pts += [np.array([seg.c.x, seg.c.y]), e]
            else:
                pts += list(bez(pts[-1], np.array([seg.c1.x, seg.c1.y]), np.array([seg.c2.x, seg.c2.y]), e)[1:])
        poly = (np.array(pts) * scale * ss).round().astype(np.int32)
        m = np.zeros_like(img); cv2.fillPoly(m, [poly], 1)
        img ^= m
    img = cv2.resize(img.astype(np.float32), (W // ss, H // ss), interpolation=cv2.INTER_AREA)
    return 1 - img     # white paper, black ink


def crop_box(masks, pad=12):
    ys, xs = np.where(np.any(np.array(masks) < 0.5, 0))
    return max(0, ys.min() - pad), ys.max() + pad, max(0, xs.min() - pad), xs.max() + pad


def main():
    sdir, outp = sys.argv[1], sys.argv[2]
    files = sorted(glob.glob(os.path.join(sdir, "*.npz")))
    avgdir = os.path.join(os.path.dirname(sdir), "avg")
    gl = json.load(open(os.path.join(avgdir, "glyphs.json"), encoding="utf-8"))["glyphs"]
    files = [f for f in files if os.path.basename(f)[:-4] in gl]
    files.sort(key=lambda f: -gl[os.path.basename(f)[:-4]]["n"])     # most impressions first
    BIG = 0.5          # scale of the enlarged view (2400 ppi grid -> 1200 ppi on screen)
    SMALL = 0.0125     # roughly 11.9 pt at a 100 % screen (2400 ppi -> 30 ppi... see note)
    rows, text_rows, cols = [], {}, None
    report = []
    for f in files:
        gid = os.path.basename(f)[:-4]
        ch = gl.get(gid, {}).get("ch", gid)
        z = np.load(f)
        ms, n, k = methods(z, os.path.join(avgdir, f"avg_{gid}.png"))
        tgt = float(z["target_area"])
        imgs = {}
        for name, a in ms.items():
            imgs[name] = raster(finish(a, tgt), a.shape, BIG)
        imgs["best-k + SDF, sharper trace"] = raster(finish(ms["best-k + SDF"], tgt, True), a.shape, BIG)
        # the real print, as scanned (greyscale), for reference
        real = 1 - cv2.resize(ms["medoid (one real print)"], None, fx=BIG, fy=BIG, interpolation=cv2.INTER_AREA)
        imgs = {"one real impression (scan)": real, **imgs}
        cols = list(imgs)
        y0, y1, x0, x1 = crop_box(list(imgs.values())[1:])
        rows.append((ch, n, k, {c: im[y0:y1, x0:x1] for c, im in imgs.items()}))
        report.append(dict(ch=ch, n=n, best_k=k))
        print(ch, "n", n, "k", k, flush=True)
    # ---- compose the sheet ----
    try:
        font = ImageFont.truetype("arial.ttf", 22); fsm = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = fsm = ImageFont.load_default()
    cw = max(max(im.shape[1] for im in r[3].values()) for r in rows) + 20
    rh = [max(im.shape[0] for im in r[3].values()) + 10 for r in rows]
    LW, HEAD = 150, 70
    # small "text size" strip per method: every letter at reading size, side by side
    smallH = 110
    W = LW + cw * len(cols)
    H = HEAD + sum(rh) + 60 + 48 * len(cols) + 40
    sheet = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(sheet)
    for j, c in enumerate(cols):
        words = c.split(" "); line, lines = "", []
        for w_ in words:
            if len(line + " " + w_) > 18:
                lines.append(line); line = w_
            else:
                line = (line + " " + w_).strip()
        lines.append(line)
        for li, t in enumerate(lines):
            d.text((LW + j * cw + 10, 8 + li * 20), t, fill=0, font=fsm)
    y = HEAD
    for (ch, n, k, ims), h in zip(rows, rh):
        d.text((10, y + h // 2 - 30), ch, fill=0, font=ImageFont.truetype("times.ttf", 40) if os.path.exists(r"C:\Windows\Fonts\times.ttf") else font)
        d.text((10, y + h // 2 + 14), f"n={n}  k={k}", fill=90, font=fsm)
        for j, c in enumerate(cols):
            im = Image.fromarray((np.clip(ims[c], 0, 1) * 255).astype(np.uint8))
            sheet.paste(im, (LW + j * cw + 10, y + (h - im.size[1]) // 2))
        d.line([(0, y + h - 2), (W, y + h - 2)], fill=220)
        y += h
    # reading size: shrink each enlarged column image to ~ 1/12 (about 11-12 pt on screen)
    d.text((10, y + 15), "actual size if printed at 300 dpi", fill=0, font=fsm)
    y += 45
    for j, c in enumerate(cols):
        x = LW + 220
        d.text((LW - 120, y + 22), c, fill=60, font=fsm)
        for ch, n, k, ims in rows:
            im = ims[c]
            s_ = 1 / 4      # 1200 ppi view -> 300 dpi: actual printed size on a 300 dpi print
            sm = cv2.resize(im.astype(np.float32), (max(1, int(im.shape[1] * s_)), max(1, int(im.shape[0] * s_))), interpolation=cv2.INTER_AREA)
            pim = Image.fromarray((np.clip(sm, 0, 1) * 255).astype(np.uint8))
            sheet.paste(pim, (x, y + 30 - pim.size[1] // 2))
            x += pim.size[0] + 4
        y += 48
    sheet.save(outp)
    json.dump(report, open(outp[:-4] + ".json", "w"), indent=1)
    print("wrote", outp, sheet.size)


if __name__ == "__main__":
    main()
