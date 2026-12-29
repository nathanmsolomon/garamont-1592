r"""Letters from Vervliet's Conspectus plates, scored against our faces (Nov 24 2026).

Source: the 600 dpi scans of H. D. L. Vervliet, French Renaissance Printing Types: A Conspectus, 2010 (plates reproduced at actual size).
Specs: configs/vervliet_plates.json (one entry per alphabet; boxes in the coordinates of a 1100-px-wide copy).

For each alphabet:
  1. crop the region at full resolution, binarise (Otsu), drop specks;
  2. split it into text rows (horizontal projection; thin bands such as accents are merged into the nearest row);
  3. split each wanted row into letters: connected components, grouped by their x-range ABOVE the baseline
     (so a Q's tail under the R does not join them), dots and accents joined to the letter below;
  4. label the letters from the known printed order (no OCR); a row whose count does not match is skipped and logged;
  5. scale onto the face's template canvas (work/<face template>): the scale is FITTED per alphabet from the
     letters it shares with the template (ink height), and reported; actual size at 600 dpi gives ~1.0;
  6. weight: dilate/erode the plate letters by the integer k (-2..6 px) that maximises the median IoU on the
     shared letters (matrix castings print thinner than 16th-century impressions); reported;
  7. IoU of every letter with the sheet template (where it has the letter) and with the current font's glyph.
Identification: the median IoU over shared letters ranks alternative cuttings of one face.
Outputs: work/vervliet/<id>/<label>.png (scaled, weighted masks), <id>.json, <id>_seg.png (segmentation check),
<id>_review.png (template | font | plate for every letter), work/vervliet/SUMMARY.md.
Nothing here touches bk6, the configs or the fonts.
"""
import os, sys, json, time
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.environ.get("VERVLIET_SCANS", os.path.join(ROOT, "..", "French Renaissance Printing"))   # own scans of the plates; not in the repository
OUT = os.path.join(ROOT, "work", "vervliet")
SPEC = os.path.join(ROOT, "configs", "vervliet_plates.json")
TPL = {"cic_roman": "cic_roman_avg3", "cic_italic": "cic_italic_avg3c", "sa_roman": "sa_roman_avg3c",
       "sa_italic": "sa_italic_avg3c", "ga_roman": "ga_roman_avg3", "ga_italic": "ga_italic_avg3",
       "par_roman": "par_roman_avg3", "par_italic": "par_italic_avg3"}
FONT = {"cic_roman": "Cicero-Roman", "cic_italic": "Cicero-Italic", "sa_roman": "S.Augustin-Roman",
        "sa_italic": "S.Augustin-Italic", "ga_roman": "Garamond-Roman", "ga_italic": "Garamond-Italic",
        "par_roman": "Parangon-Roman", "par_italic": "Parangon-Italic"}
SMALLF = 1100.0
BASELINE_SET = set("abcdehiklmnorstuvwxzABCDEFGHIKLMNOPRSTVXYZ120568")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------- templates and font ----------
def load_template(face):
    d = os.path.join(ROOT, "work", TPL[face])
    g = json.load(open(os.path.join(d, "glyphs.json"), encoding="utf-8"))
    up = g["up"]; H, W = g["height"] // up, g["width"] // up; base = g["base_row"] / up
    T = {}
    for gid, v in g["glyphs"].items():
        im = cv2.imread(os.path.join(d, f"avg_{gid}.png"), -1)
        if im is None or len(v["ch"]) != 1:
            continue
        a = cv2.resize(im.astype(np.float32) / 65535, (W, H), interpolation=cv2.INTER_AREA)
        T[v["ch"]] = a >= 0.5
    return T, (H, W, base)


def ink_h(m):
    ys = np.nonzero(m.any(1))[0]
    return (ys[-1] - ys[0] + 1) if len(ys) else 0


def center(m):
    ys, xs = np.nonzero(m)
    if not len(xs):
        return m
    return np.roll(m, int(round(m.shape[1] / 2 - xs.mean())), axis=1)


def iou(a, b, r=3):
    best = 0.0
    for dy in range(-2, 3):
        for dx in range(-r, r + 1):
            s = np.roll(np.roll(b, dy, 0), dx, 1)
            u = (a | s).sum()
            if u:
                best = max(best, (a & s).sum() / u)
    return float(best)


def font_masks(face, T, geo):
    """Render the current font's glyphs onto the template canvas, scaled so the font's lowercase
    ink heights match the template's (median over shared letters)."""
    H, W, base = geo
    path = os.path.join(ROOT, "fonts", f"Garamont1592{FONT[face]}.otf")
    if not os.path.exists(path):
        return {}
    from fontTools.ttLib import TTFont
    cmap = TTFont(path).getBestCmap()
    have = [chr(c) for c in cmap if chr(c).strip()]
    def render(ch, size):
        f = ImageFont.truetype(path, size)
        im = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
        d.text((W // 2, H), ch, font=f, fill=255, anchor="ls")
        a = np.array(im) > 127
        return a, H  # baseline row in the render
    size = 200
    ratios = []
    for ch in "aceimnorsudhlpqbt":
        if ch in T and ch in have:
            a, _ = render(ch, size)
            if ink_h(a):
                ratios.append(ink_h(T[ch]) / ink_h(a))
    if not ratios:
        return {}
    size = max(8, int(round(size * float(np.median(ratios)))))
    F = {}
    for ch in have:
        a, b0 = render(ch, size)
        ys, xs = np.nonzero(a)
        if not len(xs):
            continue
        out = np.zeros((H, W), bool)
        ny = ys - b0 + int(round(base)); nx = xs - int(xs.mean()) + W // 2
        ok = (ny >= 0) & (ny < H) & (nx >= 0) & (nx < W)
        out[ny[ok], nx[ok]] = True
        F[ch] = out
    return F


# ---------- segmentation ----------
def load_region(file, box):
    im = cv2.imread(os.path.join(SRC, file), cv2.IMREAD_GRAYSCALE)
    f = im.shape[1] / SMALLF
    x0, y0, x1, y1 = [int(round(v * f)) for v in box]
    g = im[y0:y1, x0:x1]
    _, bw = cv2.threshold(cv2.GaussianBlur(g, (3, 3), 0), 0, 1, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 25
    return g, keep[lab]


def segment(mask):
    """Text rows of a region: row cores from the ink projection (valleys under 4% of the peak are gaps,
    so touching descenders do not join rows; thin bands such as accent rows join the nearest row), then
    every connected component goes to the row nearest its centre. Returns (labels, comps, rows)."""
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    prof = np.convolve(mask.sum(1).astype(float), np.ones(3) / 3, "same")
    on = prof > 0.04 * prof.max()
    runs, y = [], 0
    while y < len(on):
        if on[y]:
            s0 = y
            while y < len(on) and on[y]:
                y += 1
            runs.append([s0, y])
        y += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 3:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    changed = True
    while changed and len(merged) > 1:
        changed = False
        med = 0.75 * float(max(b - a for a, b in merged))   # thin = under 30% of the tallest row
        for i, (a, b) in enumerate(merged):
            if b - a < 0.4 * med:
                gu = a - merged[i - 1][1] if i > 0 else 1e9
                gd = merged[i + 1][0] - b if i + 1 < len(merged) else 1e9
                j = i - 1 if gu < gd else i + 1
                lo, hi = min(i, j), max(i, j)
                merged[lo] = [merged[lo][0], merged[hi][1]]
                del merged[hi]
                changed = True
                break
    comps = []
    for k in range(1, n):
        x, y0, w, h, ar = st[k]
        cy = y0 + h / 2
        d = [0 if a <= cy <= b else min(abs(cy - a), abs(cy - b)) for a, b in merged]
        comps.append(dict(k=k, x0=x, x1=x + w, y0=y0, y1=y0 + h, area=ar, row=int(np.argmin(d)) if d else 0))
    return lab, comps, merged


def _join(a, b):
    a["m"] += b["m"]; a["ux0"] = min(a["ux0"], b["ux0"]); a["ux1"] = max(a["ux1"], b["ux1"])


def split_row(lab, comps, ntok=None):
    """Letters of one text row from its components. Returns (letters, baseline)."""
    if not comps:
        return [], None
    med_area = float(np.median([c["area"] for c in comps]))
    # the scans are slightly rotated: the baseline is a line y = b0 + b1*x, fitted robustly to the
    # bottoms of the bigger pieces (descenders drop out as outliers)
    pts = np.array([((c["x0"] + c["x1"]) / 2, c["y1"]) for c in comps if c["area"] > 0.2 * med_area], float)
    hh = float(np.median([c["y1"] - c["y0"] for c in comps if c["area"] > 0.2 * med_area]))
    tol = max(3.0, 0.07 * hh)
    best = (-1, 0.0, 0.0, float(np.median(pts[:, 1])))       # (inliers, -mean y, b1, b0)
    for i in range(len(pts)):            # RANSAC over point pairs: most bottoms on one line wins; on a tie the
        for j in range(i + 1, len(pts)):  # higher line (descenders hang below the baseline)
            dx = pts[j, 0] - pts[i, 0]
            if abs(dx) < 1:
                continue
            s1 = (pts[j, 1] - pts[i, 1]) / dx
            if abs(s1) > 0.06:
                continue
            s0 = pts[i, 1] - s1 * pts[i, 0]
            inl = np.abs(pts[:, 1] - (s0 + s1 * pts[:, 0])) < tol
            key = (int(inl.sum()), -float(pts[inl, 1].mean()))
            if key > best[:2]:
                best = (key[0], key[1], s1, s0)
    b1, b0 = best[2], best[3]
    inl = np.abs(pts[:, 1] - (b0 + b1 * pts[:, 0])) < tol
    if inl.sum() >= 3 and np.ptp(pts[inl, 0]) > 0:
        b1, b0 = (float(v) for v in np.polyfit(pts[inl, 0], pts[inl, 1], 1))
    xm = float(np.mean(pts[:, 0]))
    base = b0 + b1 * xm                  # mean baseline (for zones); per letter: b0 + b1 * x
    # x-range inside the core zone (the lower part of the x-height band): tails, descenders, ascender
    # hooks (italic f, long s) and overhanging swashes are ignored, so they do not join neighbours
    hts = [base - c["y0"] for c in comps if c["area"] > 0.2 * med_area and base - c["y0"] > 0]
    h30 = float(np.percentile(hts, 30)) if hts else 10.0
    z0, z1 = int(base - 0.6 * h30), int(base - 0.12 * h30)
    for c in comps:
        y0_, y1_ = max(c["y0"], z0), min(c["y1"], z1)
        sub = lab[y0_:y1_, c["x0"]:c["x1"]] == c["k"] if y1_ > y0_ else np.zeros((0, 0), bool)
        cols = np.nonzero(sub.any(0))[0] if sub.size else []
        if len(cols):
            c["ux0"], c["ux1"] = c["x0"] + cols[0], c["x0"] + cols[-1] + 1
        else:
            c["ux0"], c["ux1"] = c["x0"], c["x1"]
    comps = sorted(comps, key=lambda c: (c["ux0"] + c["ux1"]) / 2)
    big = [c for c in comps if c["area"] >= 0.12 * med_area]
    small = [c for c in comps if c["area"] < 0.12 * med_area]
    clusters = []
    for c in big:
        if clusters:
            p = clusters[-1]
            ov = min(p["ux1"], c["ux1"]) - max(p["ux0"], c["ux0"])
            if ov > 0.3 * min(p["ux1"] - p["ux0"], c["ux1"] - c["ux0"]):
                _join(p, dict(m=[c], ux0=c["ux0"], ux1=c["ux1"]))
                continue
        clusters.append(dict(m=[c], ux0=c["ux0"], ux1=c["ux1"]))
    nbig = len(clusters)
    for c in small:                      # dots, accents: join the letter they sit over (italic dots lean right)
        cx = (c["x0"] + c["x1"]) / 2
        hit = [p for p in clusters[:nbig]
               if p["ux0"] - 0.15 * (p["ux1"] - p["ux0"]) - 2 <= cx <= p["ux1"] + 0.5 * (p["ux1"] - p["ux0"]) + 2
               and c["y1"] <= base - 0.3 * (base - min(q["y0"] for q in p["m"]))]
        if hit:
            p = min(hit, key=lambda p: abs((p["ux0"] + p["ux1"]) / 2 - cx)); p["m"].append(c)
        else:
            clusters.append(dict(m=[c], ux0=c["x0"], ux1=c["x1"]))
    clusters.sort(key=lambda p: (p["ux0"] + p["ux1"]) / 2)
    i = 0                                # stacked small pieces (';' ':' '!' '?') become one letter
    while i < len(clusters) - 1:
        a, b = clusters[i], clusters[i + 1]
        sa = sum(c["area"] for c in a["m"]) < 0.5 * med_area; sb = sum(c["area"] for c in b["m"]) < 0.5 * med_area
        tol = 0.35 * min(a["ux1"] - a["ux0"], b["ux1"] - b["ux0"]) + 1
        if min(a["ux1"], b["ux1"]) - max(a["ux0"], b["ux0"]) > -tol and (sa or sb) and (sa and sb or abs(
                (min(c["y0"] for c in a["m"]) + max(c["y1"] for c in a["m"])) - (min(c["y0"] for c in b["m"]) + max(c["y1"] for c in b["m"]))) > 4):
            _join(a, b); del clusters[i + 1]
        else:
            i += 1
    if ntok:                             # too many: drop specks, then join the closest pair
        while len(clusters) > ntok:
            areas = [sum(c["area"] for c in p["m"]) for p in clusters]
            j = int(np.argmin(areas))
            if areas[j] < 0.08 * np.median(areas):
                del clusters[j]; continue
            gaps = [clusters[i + 1]["ux0"] - clusters[i]["ux1"] for i in range(len(clusters) - 1)]
            j = int(np.argmin(gaps)); _join(clusters[j], clusters[j + 1]); del clusters[j + 1]
    out = []
    for p in clusters:
        ks = [c["k"] for c in p["m"]]
        x0 = min(c["x0"] for c in p["m"]); x1 = max(c["x1"] for c in p["m"])
        y0 = min(c["y0"] for c in p["m"]); y1 = max(c["y1"] for c in p["m"])
        out.append(dict(mask=np.isin(lab[y0:y1, x0:x1], ks), x0=x0, x1=x1, y0=y0, y1=y1, base=b0 + b1 * (x0 + x1) / 2))
    return out, base


def place(g, base_in, scale, geo, k=0):
    """Scale a glyph mask and put it on the template canvas (baseline on base_row, centroid centred)."""
    H, W, base = geo
    h, w = g["mask"].shape
    sm = cv2.resize(g["mask"].astype(np.float32), (max(1, int(round(w * scale))), max(1, int(round(h * scale)))),
                    interpolation=cv2.INTER_AREA) >= 0.5
    if k:
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * abs(k) + 1, 2 * abs(k) + 1))
        pad = np.pad(sm.astype(np.uint8), abs(k) + 1)
        sm = (cv2.dilate(pad, ker) if k > 0 else cv2.erode(pad, ker)).astype(bool)
        off = abs(k) + 1
    else:
        off = 0
    top = int(round(base - (base_in - g["y0"]) * scale)) - off
    ys, xs = np.nonzero(sm)
    out = np.zeros((H, W), bool)
    if not len(xs):
        return out
    ny = ys + top; nx = xs - int(round(xs.mean())) + W // 2
    ok = (ny >= 0) & (ny < H) & (nx >= 0) & (nx < W)
    out[ny[ok], nx[ok]] = True
    return out


# Dec 11 2026: the sheet templates of the italics are traced UPRIGHT (build.py leans them by the config slant), but the
# plates show the letters as printed, sloped. Comparing the two unsheared gave every italic plate 0.42-0.65 and left
# the italic cuttings "unsettled". Italic plate letters are now sheared upright about their baseline for the sheet
# comparison (the font, rendered sloped, is still compared with the sloped letter).
def _slant(face):
    for p_ in (os.path.join(ROOT, "configs", "v6", face + ".json"), os.path.join(ROOT, "configs", face + ".json")):
        if os.path.exists(p_):
            return float(json.load(open(p_, encoding="utf-8")).get("slant", 0))
    return 0.0


def _upright(mask, base_local, slant):
    t = np.tan(np.radians(slant)); h, w = mask.shape
    padl = int(np.ceil(t * max(base_local, 0))) + 2; padr = int(np.ceil(t * max(h - base_local, 0))) + 2
    p = np.pad(mask.astype(np.float32), ((0, 0), (padl, padr)))
    M = np.float32([[1, -t, t * base_local], [0, 1, 0]])
    return cv2.warpAffine(p, M, (p.shape[1], h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) >= 0.5


# ---------- main ----------
def run_alphabet(a, T, geo, F):
    gray, mask = load_region(a["file"], a["box"])
    lab, comps, B = segment(mask)
    seg = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    rows = a["rows"]
    res = {"id": a["id"], "face": a["face"], "kind": a["kind"], "note": a.get("note", ""), "rows_found": len(B),
           "rows_spec": len(rows), "problems": [], "letters": {}}
    glyphs = []                                   # (label, glyph, baseline)
    if len(B) != len(rows):
        res["problems"].append(f"found {len(B)} text rows, spec has {len(rows)}")
    for ri, ((y0, y1), r) in enumerate(zip(B, rows)):
        cv2.rectangle(seg, (0, y0), (seg.shape[1] - 1, y1), (200, 200, 0), 1)
        if r is None:
            continue
        toks = r["seq"].split() if " " in r["seq"] else list(r["seq"])
        gs, base = split_row(lab, [c for c in comps if c["row"] == ri], None if r.get("prefix") else len(toks))
        if r.get("prefix"):
            gs = gs[:len(toks)]
        if len(gs) != len(toks):
            res["problems"].append(f"row '{r['seq'][:20]}...': {len(gs)} letters found, {len(toks)} expected")
            for n_, gg in enumerate(gs):
                cv2.rectangle(seg, (gg["x0"], gg["y0"]), (gg["x1"], gg["y1"]), (0, 0, 255), 2)
                cv2.putText(seg, str(n_), (gg["x0"], max(12, gg["y0"] - 3)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            continue
        cv2.line(seg, (0, int(base)), (seg.shape[1] - 1, int(base)), (0, 160, 0), 1)
        for t, gg in zip(toks, gs):
            if "+" in t:
                cv2.rectangle(seg, (gg["x0"], gg["y0"]), (gg["x1"], gg["y1"]), (0, 140, 255), 1)
                continue
            cv2.rectangle(seg, (gg["x0"], gg["y0"]), (gg["x1"], gg["y1"]), (255, 0, 0), 1)
            cv2.putText(seg, t if t.isascii() else "~", (gg["x0"], max(12, gg["y0"] - 3)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            glyphs.append((t, gg, gg["base"]))
    cv2.imwrite(os.path.join(OUT, f"{a['id']}_seg.png"), seg)
    if not glyphs:
        return res, {}
    sl = _slant(a["face"]) if os.environ.get("VERVLIET_DESLANT", "1") != "0" else 0.0
    slanted = {}
    if sl:
        res["deslant_deg"] = sl
        for t, g, b in glyphs:
            slanted[id(g)] = dict(g)
            g["mask"] = _upright(g["mask"], b - g["y0"], sl)
    # scale: template ink height / plate ink height over shared letters
    ratios = [ink_h(T[t]) / max(1, ink_h(g["mask"])) for t, g, b in glyphs if t in T and len(t) == 1 and t.isalpha()]
    if not ratios:   # no shared letter: fall back to the font
        ratios = [ink_h(F[t]) / max(1, ink_h(g["mask"])) for t, g, b in glyphs if t in F and t.isalpha()]
    scale = float(np.median(ratios)) if ratios else 1.0
    res["scale"] = round(scale, 3); res["n_scale_letters"] = len(ratios)
    # weight
    shared = [(t, g, b) for t, g, b in glyphs if t in T]
    best_k, best = 0, -1
    for k in range(-2, 7):
        v = [iou(center(place(g, b, scale, geo, k)), center(T[t])) for t, g, b in shared]
        m = float(np.median(v)) if v else 0
        res.setdefault("weight_scan", {})[k] = round(m, 3)
        if m > best:
            best, best_k = m, k
    res["weight_k"] = best_k
    M = {}
    os.makedirs(os.path.join(OUT, a["id"]), exist_ok=True)
    for t, g, b in glyphs:
        raw = center(place(g, b, scale, geo, 0)); wt = center(place(g, b, scale, geo, best_k))
        lab = t if t not in M else t + ".2"
        M[lab] = wt
        r = {"x": int(g["x0"]), "y": int(g["y0"])}
        if t in T:
            r["iou_sheet_raw"] = round(iou(raw, center(T[t])), 3); r["iou_sheet"] = round(iou(wt, center(T[t])), 3)
        if t in F:
            gf = slanted.get(id(g), g)
            r["iou_font"] = round(iou(center(place(gf, b, scale, geo, best_k)), center(F[t])), 3)
        res["letters"][lab] = r
        safe = "".join(f"{ord(c):04X}" for c in lab)
        cv2.imwrite(os.path.join(OUT, a["id"], f"{safe}.png"), (255 - wt.astype(np.uint8) * 255))
    v = [r["iou_sheet"] for r in res["letters"].values() if "iou_sheet" in r]
    res["median_iou_sheet"] = round(float(np.median(v)), 3) if v else None; res["n_shared_sheet"] = len(v)
    v = [r["iou_font"] for r in res["letters"].values() if "iou_font" in r]
    res["median_iou_font"] = round(float(np.median(v)), 3) if v else None; res["n_shared_font"] = len(v)
    res["font_lacks"] = sorted(t for t in res["letters"] if t[0] not in F and not t.endswith(".2"))
    return res, M


def review_png(res, M, T, F, geo):
    H, W, base = geo
    cells = []
    for lab, m in M.items():
        t = lab.split(".")[0]
        def tile(x):
            return (255 - x.astype(np.uint8) * 255) if x is not None else np.full((H, W), 235, np.uint8)
        trip = np.hstack([tile(T.get(t)), np.full((H, 3), 128, np.uint8), tile(F.get(t)),
                          np.full((H, 3), 128, np.uint8), tile(m)])
        trip = cv2.cvtColor(trip, cv2.COLOR_GRAY2BGR)
        r = res["letters"][lab]
        txt = f"{lab} s{r.get('iou_sheet', '-')} f{r.get('iou_font', '-')}"
        col = (0, 0, 220) if lab in res["font_lacks"] else (0, 0, 0)
        im = Image.fromarray(trip[:, :, ::-1]); d = ImageDraw.Draw(im)
        d.text((4, 2), txt, fill=col[::-1]); trip = np.array(im)[:, :, ::-1]
        cells.append(cv2.resize(trip, (trip.shape[1] // 2, trip.shape[0] // 2), interpolation=cv2.INTER_AREA))
    if not cells:
        return
    per = 6
    rows = [np.hstack(cells[i:i + per] + [np.full_like(cells[0], 255)] * (per - len(cells[i:i + per])))
            for i in range(0, len(cells), per)]
    cv2.imwrite(os.path.join(OUT, f"{res['id']}_review.png"), np.vstack(rows))


def main():
    os.makedirs(OUT, exist_ok=True)
    spec = json.load(open(SPEC, encoding="utf-8"))
    only = set(sys.argv[1:])
    cache = {}
    allres = []
    for a in spec["alphabets"]:
        if only and a["id"] not in only:
            continue
        face = a["face"]
        if face not in cache:
            T, geo = load_template(face)
            cache[face] = (T, geo, font_masks(face, T, geo))
        T, geo, F = cache[face]
        log("alphabet", a["id"], face)
        res, M = run_alphabet(a, T, geo, F)
        review_png(res, M, T, F, geo)
        json.dump(res, open(os.path.join(OUT, f"{a['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log("  ", {k: res.get(k) for k in ("scale", "weight_k", "median_iou_sheet", "n_shared_sheet", "median_iou_font",
                                           "n_shared_font")}, "letters", len(res["letters"]), "problems", res["problems"])
        allres.append(res)
    if only:
        return
    L = ["# Vervliet plate letters scored against our faces", "",
         f"Made {time.strftime('%Y-%m-%d %H:%M')} by scripts/vervliet_plates.py. Scale = fitted plate-to-template factor "
         "(actual size at 600 dpi ~ 1.0). k = weight correction in px (dilation) that best matches the sheet. "
         "IoU: median over letters shared with the sheet template / with the current font.", "",
         "| Alphabet | Face | Kind | Letters | Scale | k | IoU sheet (n) | IoU font (n) | Letters the font lacks | Problems |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in allres:
        L.append(f"| {r['id']} | {r['face']} | {r['kind']} | {len(r['letters'])} | {r.get('scale')} | {r.get('weight_k')} | "
                 f"{r.get('median_iou_sheet')} ({r.get('n_shared_sheet', 0)}) | {r.get('median_iou_font')} ({r.get('n_shared_font', 0)}) | "
                 f"{' '.join(r.get('font_lacks', []))} | {'; '.join(r['problems'])} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    log("wrote", os.path.join(OUT, "SUMMARY.md"))


if __name__ == "__main__":
    main()
