r"""Provisional letters from Vervliet's Conspectus plates, added to the romans (Nov 24 2026, user's go-ahead:
"yes" to single plate impressions, romans first, marked provisional).

Each letter a face lacks is taken from ONE impression on a plate that matched the face (VERVLIET.md):
  cic_roman  <- 73a (Pica Roman B, matrix proof; IoU with the sheet 0.807)
  sa_roman   <- 97b (English-sized Roman B, matrix proof; 0.789)
  ga_roman   <- 45a (Long Primer Roman C, matrix proof; 0.791)
The plate is re-segmented exactly as vervliet_plates.py does it; the letter's grey levels (not the Otsu mask) are
turned into ink density, scaled by the alphabet's fitted scale onto the face's averaged canvas (at its "up"
resolution), baseline on base_row. The face's averages are copied to work/<face>_avgV and the letters added to
glyphs.json ("plate": source, "provisional": true, n = 1) and metrics.json.

Spacing: one impression in a row of type measures nothing reliable, so the sidebearings are BORROWED from the same
letter in another Garamont roman (scaled by the ratio of line pitches = body sizes): cic_roman_avgS, sa_roman_avgS,
ga_roman_avg3, par_roman_avg3, in that order. '(' mirrors ')'. Figures with no reference take the face's (or a
reference's) '2' advance with the ink centred. '!' and ':' fall back to ';'.

Fonts (clean + Impression) are built into fonts/_v6_candidate; fonts/ is not touched.
Usage: python -I -X utf8 scripts/add_plate_letters.py [face ...]
"""
import os, sys, json, shutil, subprocess
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vervliet_plates as VP  # noqa: E402

PY = [sys.executable, "-I", "-X", "utf8"]
FACES = {
    # face: (plate id, result json of the current font, config, letters to add)
    "cic_roman": ("v073a_cic_roman", "work/cic_roman_result_v6.json", "configs/v6/cic_roman.json", "!(01345689:E’"),
    "sa_roman": ("v097b_sa_roman", "work/sa_roman_result_v6.json", "configs/v6/sa_roman.json", "!(01345689KYZk"),
    "ga_roman": ("v045a_ga_roman", "work/ga_roman_result.json", "configs/ga_roman.json",
                 "!(0123456789:;?ABCDFGHKLMNOPQRSTVXYZjklyz)’"),  # no -: plate 45's dashes sit on the baseline (rules?)
}
# Dec 11 2026 (user: "Yes, add them"): the Parangon plates DO have matrix alphabets (128b, 298b; the Nov 25 note
# was wrong), and the Garamond italic gets its plate 250a. Italic plate letters are sheared upright by the face's
# slant first (the sheet averages are traced upright and build.py leans them), and borrow italic spacing.
# The Parangon italic plate has no plain T: its swash T is used (user: "the swash T looks good"); ) is a turned ( as before.
FACES.update({
    "par_roman": ("v128b_par_roman", "work/par_roman_result.json", "configs/par_roman.json",
                  "BCFGHKLMNPQRTVXYZjkxyz0123456789;:?!()’"),
    "par_italic": ("v298b_par_italic", "work/par_italic_result.json", "configs/par_italic.json",
                   "ABCDFGHIKLNOPRSTVXYZkwxyz0123456789;:?!()’"),
    "ga_italic": ("v250a_ga_italic", "work/ga_italic_result.json", "configs/ga_italic.json",
                  "ABCDEFGHIKLMNPRSTVXYZfhkxyz:!?()-"),
})
# Dec 11 2026: rescored with the plates deslanted, the italic cuttings separate: Cicero italic = Granjon Pica Italic
# A (270a, 1548; ties with B 272a, both well above C 274a and the Garamont control 268a); S. Augustin italic = Granjon
# English Italic C 'couché' (282a, 1563; wins 18-1 and 21-1 letter by letter). Figures for Cicero italic exist only
# on 274a, the losing cutting, so they are not taken.
FACES.update({
    "cic_italic": ("v270a_cic_italic", "work/cic_italic_result_v6.json", "configs/v6/cic_italic.json", "!(:KY)"),   # w: its counters close up when thickened to the face weight (a blot); not taken
    "sa_italic": ("v282a_sa_italic", "work/sa_italic_result_v6.json", "configs/v6/sa_italic.json",
                  "BCDEFGHJKLOPRSTXYZkz0123456789()’"),   # its sloped : and ! split in two on the plate: not taken
})
REFS_IT = [("work/cic_italic_avgS", "work/cic_italic_result_v6.json"), ("work/sa_italic_avgS", "work/sa_italic_result_v6.json"),
           ("work/ga_italic_avg3", "work/ga_italic_result.json"), ("work/par_italic_avg3", "work/par_italic_result.json")]
OUT_DIR = os.environ.get("PLATE_OUT", "fonts/_v6_candidate")
REPLACE = {"ga_roman": "Ix", "sa_roman": ":X", "ga_italic": "Ov"}   # Garamond italic O (a blotted P) and v (broken fragment), Dec 11; Garamond I (broken fragment), x (a mis-cut "ɔu"); S. Augustin colon ("n" fragment), X (stands high, wrong design)
REFS = [("work/cic_roman_avgS", "work/cic_roman_result_v6.json"), ("work/sa_roman_avgS", "work/sa_roman_result_v6.json"),
        ("work/ga_roman_avg3", "work/ga_roman_result.json"), ("work/par_roman_avg3", "work/par_roman_result.json")]


def P(p):
    return os.path.join(ROOT, p)


def jl(p):
    return json.load(open(P(p), encoding="utf-8"))


PUNCT_ROWS = set()


def upright(patch, base_local, slant):
    """Undo an italic's slant about its baseline row: a point h px above the baseline moves left by h*tan(slant)."""
    t = np.tan(np.radians(slant)); h, w = patch.shape
    padl = int(np.ceil(t * max(base_local, 0))) + 2; padr = int(np.ceil(t * max(h - base_local, 0))) + 2
    p = np.pad(patch, ((0, 0), (padl, padr)))
    # dst(x, y) = src(x + t*(base - y), y)
    M = np.float32([[1, -t, t * base_local], [0, 1, 0]])
    q = cv2.warpAffine(p, M, (p.shape[1], h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    cols = np.nonzero((q > 0.02).any(0))[0]
    return q[:, cols[0]:cols[-1] + 1] if len(cols) else q


def plate_letters(pid, slant=0.0):
    """{label: (density patch at plate resolution, y of its top, baseline y)} for one alphabet."""
    spec = {a["id"]: a for a in jl("configs/vervliet_plates.json")["alphabets"]}[pid]
    gray, mask = VP.load_region(spec["file"], spec["box"])
    lab, comps, B = VP.segment(mask)
    paper = float(np.median(gray[~mask])); ink = float(np.percentile(gray[mask], 5))
    dens = np.clip((paper - gray.astype(np.float32)) / max(1.0, paper - ink), 0, 1)
    out = {}
    for ri, ((y0, y1), r) in enumerate(zip(B, spec["rows"])):
        if r is None:
            continue
        toks = r["seq"].split() if " " in r["seq"] else list(r["seq"])
        gs, base = VP.split_row(lab, [c for c in comps if c["row"] == ri], None if r.get("prefix") else len(toks))
        if r.get("prefix"):
            gs = gs[:len(toks)]
        if len(gs) != len(toks):
            continue
        if all(not t.isalnum() for t in toks):
            # punctuation row: its baseline is where the full stop, colon, ! and ? stand (their dots sit on it)
            dots = [g["y1"] for t, g in zip(toks, gs) if t in ".:!?"]
            if len(dots) >= 2:
                for g in gs:
                    g["base"] = float(np.median(dots))
                PUNCT_ROWS.add(ri)
        for t, g in zip(toks, gs):
            if "+" in t or t in out:
                continue
            keep = cv2.dilate(g["mask"].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            patch = dens[g["y0"]:g["y1"], g["x0"]:g["x1"]] * keep
            if slant:
                patch = upright(patch, g["base"] - g["y0"], slant)
            out[t] = (patch, g["y0"], g["base"], ri)
    return out


def borrowed(ch, pitch, own, skip_own=False, refs=None):
    """(lsb, rsb) in this face's scan px, from the same letter in a reference face, scaled by body size."""
    def look(c):
        for d, rj in ([] if skip_own and c == ch else [(None, None)]) + (refs or REFS):
            m = own if d is None else jl(f"{d}/metrics.json")["glyphs"]
            f = 1.0 if d is None else pitch / jl(rj)["pitch_px"]
            if c in m:
                return m[c]["lsb"] * f, m[c]["rsb"] * f, m[c]["adv"] * f, d or "own"
        return None
    if ch in "()":
        # even on both sides: the sheet-measured Cicero ) is lopsided (-9 / 178 units), its space taken up by the
        # word space that follows it in the specimen text (Nov 25 2026)
        r = look(")") if ch == "(" or ")" not in own else None
        r = r or look("(")
        m_ = (r[0] + r[1]) / 2 if r else None
        return (m_, m_, f"even, mean of the reference's sidebearings ({r[3]})") if r else None
    r = look(ch)
    if r:
        return r[0], r[1], r[3]
    if ch in "!:":
        r = look(";")
        return (r[0], r[1], f"like ; ({r[3]})") if r else None
    if ch == "’":
        r = look(",")
        return (r[0], r[1], f"like , ({r[3]})") if r else None
    return None


def main():
    only = set(sys.argv[1:])
    report = {}
    for face, (pid, rj, cfg, chars) in FACES.items():
        if only and face not in only:
            continue
        res, C = jl(rj), jl(cfg)
        src = P(res["templates"]); dst = P(f"work/{face}_avgV")
        shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst, ignore=shutil.ignore_patterns("checks"))
        G = json.load(open(f"{dst}/glyphs.json", encoding="utf-8")); M = json.load(open(f"{dst}/metrics.json", encoding="utf-8"))
        up, base_row, Hc, Wc = G["up"], G["base_row"], G["height"], G["width"]
        pr = jl(f"work/vervliet/{pid}.json"); scale = pr["scale"] * up
        slant = C.get("slant", 0); refs = REFS_IT + REFS if slant else REFS   # italic first; roman for letters no italic has (K Y w ; : ! ( ))
        PUNCT_ROWS.clear(); L = plate_letters(pid, slant)
        if ")" in chars and ")" not in L and "(" in L:
            # the plates show ( but no ): the printer turned a ( sort upside down (Nov 25 2026)
            d_, y0_, b_, ri_ = L["("]
            L[")"] = (np.ascontiguousarray(np.rot90(d_, 2)), y0_, b_, ri_)
        pitch = res["pitch_px"]
        def placed(ch):
            d, y0, b, _ = L[ch]
            big = cv2.resize(d, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC).clip(0, 1)
            can = np.zeros((Hc, Wc), np.float32)
            top = int(round(base_row - (b - y0) * scale)); left = Wc // 3
            h, w = big.shape
            if top < 0 or top + h > Hc or left + w > Wc:
                return None
            can[top:top + h, left:left + w] = big
            return can
        # weight: a matrix proof carries less ink than the 1592 impressions. Over the letters the plate and the
        # face share, the ratio of the face's ink area (its trace target) to the plate letter's; the added
        # letters are thickened (grey-level dilation, i.e. ink spread) until their area is that much larger
        tgt = {v["ch"]: v["target_area"] for v in G["glyphs"].values() if v.get("target_area")}
        rats = []
        for ch in L:
            if ch in tgt and len(ch) == 1 and ch.isalpha() and ch not in REPLACE.get(face, ""):
                c_ = placed(ch)
                if c_ is not None and (c_ > 0.5).sum():
                    rats.append(tgt[ch] / float((c_ > 0.5).sum()))
        R = float(np.median(rats)) if len(rats) >= 5 else 1.0
        print(face, f"weight: face/plate ink area {R:.3f} over {len(rats)} shared letters")
        # height: a row of few, small marks (the punctuation) gives a poor baseline fit, so each row is moved
        # by the median offset (ink centre, vertically) of the characters it shares with the face's own glyphs
        def yc(m):
            ys = np.nonzero(m.any(1))[0]
            return (ys[0] + ys[-1]) / 2 if len(ys) else None
        gid_of = {v["ch"]: k for k, v in G["glyphs"].items()}
        offs = {}
        for ch, (_, _, _, ri) in L.items():
            if ch in gid_of and ch in tgt and ch not in REPLACE.get(face, ""):
                c_ = placed(ch); im = cv2.imread(f"{dst}/avg_{gid_of[ch]}.png", -1)
                if c_ is None or im is None:
                    continue
                a_, b_ = yc(im.astype(np.float32) / 65535 > 0.5), yc(c_ > 0.5)
                if a_ is not None and b_ is not None:
                    offs.setdefault(ri, []).append(a_ - b_)
        DY = {ri: int(round(np.median(v))) for ri, v in offs.items() if len(v) >= 3 and ri not in PUNCT_ROWS}
        print(face, "row height corrections (up px):", {ri: (DY[ri], len(offs[ri])) for ri in DY}, "punctuation rows", sorted(PUNCT_ROWS))
        rep = REPLACE.get(face, "")
        for ch in rep:          # drop the broken sheet glyph (image, entry and its measured spacing)
            for k in [k for k, v in G["glyphs"].items() if v["ch"] == ch]:
                del G["glyphs"][k]
                for pre in ("avg", "inst", "std"):
                    if os.path.exists(f"{dst}/{pre}_{k}.png"):
                        os.remove(f"{dst}/{pre}_{k}.png")
            M["glyphs"].pop(ch, None)
        added = {}
        for ch in chars + rep:
            if ch not in L:
                print(face, ch, "not on the plate"); continue
            if any(v["ch"] == ch for v in G["glyphs"].values()):
                print(face, ch, "already in the font"); continue
            can = placed(ch)
            if can is None:
                print(face, ch, "does not fit the canvas"); continue
            dy = DY.get(L[ch][3], 0)
            if dy:
                can = np.roll(can, dy, axis=0)
            a0 = (can > 0.5).sum(); r_ = 0
            while R > 1 and (can > 0.5).sum() < R * a0 and r_ < 8 * up:
                r_ += 1
                can2 = cv2.dilate(np.roll(placed(ch), dy, axis=0), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1, 2 * r_ + 1)))
                if abs((can2 > 0.5).sum() - R * a0) > abs((can > 0.5).sum() - R * a0):
                    break
                can = can2
            ink = can > 0.5
            cols = np.nonzero(ink.any(0))[0]
            inkw = (cols[-1] - cols[0] + 1) / up
            sb = borrowed(ch, pitch, M["glyphs"], skip_own=ch in rep, refs=refs)
            if ch == "X":   # symmetric: spaced like V (the borrowed Cicero X's measured spacing is lopsided, 24 vs 9 px)
                v_ = borrowed("V", pitch, M["glyphs"], refs=refs)
                if v_:
                    sb = (v_[0], v_[1], "like V (" + v_[2] + ")")
            if ch == "j" and "i" in M["glyphs"]:
                mi = M["glyphs"]["i"]
                sb = (mi["lsb"] - max(0.0, inkw - mi["inkw"]), mi["rsb"], "like this face's i, the hook kerning left")
            if sb is None and ch.isdigit():
                two = M["glyphs"].get("2")
                if two:
                    adv, how = two["adv"], "figure: ink centred on this face's '2' advance"
                else:
                    for d, rj_ in refs:
                        m2 = jl(f"{d}/metrics.json")["glyphs"]
                        if "2" in m2:
                            adv = m2["2"]["adv"] * pitch / jl(rj_)["pitch_px"]
                            how = f"figure: ink centred on the '2' advance of {d}, scaled"
                            break
                    else:
                        adv, how = 1.25 * inkw, "figure: 1.25 x ink width"
                sb = ((adv - inkw) / 2, (adv - inkw) / 2, how)
            # Dec 11 2026: some references measured garbage for rare letters (Cicero italic k/z: sidebearings of
            # -25/-51 px on a 57 px letter; the Cicero roman w). A sidebearing below -15% of the ink width (outside
            # letters that really kern: f j ſ Q ’) is not believed: the face's own similar letter is used instead.
            ANALOG = {"k": "hbl", "w": "vu", "z": "ecx", "x": "vu", "y": "vu", "K": "HR", "Y": "VT"}
            if sb is not None and ch in ANALOG and min(sb[0], sb[1]) < -0.15 * inkw:
                for a_ in ANALOG[ch]:
                    if a_ in M["glyphs"]:
                        sb = (M["glyphs"][a_]["lsb"], M["glyphs"][a_]["rsb"], f"like this face's {a_} (borrowed value {sb[2]} implausible)")
                        break
            if sb is None:
                print(face, ch, "no spacing reference"); continue
            lsb, rsb, how = sb
            gid = "".join(f"{ord(c):04X}" for c in ch)
            img = (can * 65535).astype(np.uint16)
            cv2.imwrite(f"{dst}/avg_{gid}.png", img); cv2.imwrite(f"{dst}/inst_{gid}.png", img)
            G["glyphs"][gid] = dict(ch=ch, n=1, target_area=float(ink.sum()), rejected=[], copies=[f"vervliet_{pid}"],
                                    plate=f"Vervliet {pid[1:4].lstrip('0')}{pid[4]}", provisional=True,
                                    **({"replaces": "sheet glyph judged broken by eye"} if ch in rep else {}))
            M["glyphs"][ch] = dict(adv=float(lsb + inkw + rsb), lsb=float(lsb), rsb=float(rsb), inkw=float(inkw), pairs=0,
                                   source=f"Vervliet plate {pid}; sidebearings borrowed: {how}")
            added[ch] = how if isinstance(how, str) else str(how)
        json.dump(G, open(f"{dst}/glyphs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(M, open(f"{dst}/metrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        fam, style, slant = C["family"], C["style"], C.get("slant", 0)
        common = [f"--family={fam}", f"--style={style}"] + ([f"--slant={slant}"] if slant else []) + \
                 ([f"--descent={C['descent']}"] if "descent" in C else []) + \
                 ([f"--extra={C['extra']}"] if C.get("extra") and os.path.exists(P(f"{C['extra']}/metrics.json")) else [])
        outs = []
        for v, sfx in (("clean", ""), ("impression", "Impression")):
            fn = f"{OUT_DIR}/{fam.replace(' ', '')}{sfx}-{style}.otf"
            r = subprocess.run(PY + [P("scripts/build.py"), f"work/{face}_avgV", v, str(pitch), fn] + common,
                               cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
            if r.returncode:
                print(r.stdout[-2000:], r.stderr[-3000:]); raise SystemExit(f"build failed: {face} {v}")
            outs.append(fn)
        report[face] = dict(plate=pid, weight_ratio=round(R, 3), added=added, replaced=rep, fonts=outs)
        print(face, "added", "".join(added), "->", outs)
    old = jl("work/vervliet/plate_letters.json") if os.path.exists(P("work/vervliet/plate_letters.json")) else {}
    old.update(report)
    json.dump(old, open(P("work/vervliet/plate_letters.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
