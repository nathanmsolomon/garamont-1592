r"""Unattended rebuild after the deeper-band re-harvest (Nov 13 2026).

  1. wait until work/reharvest_v8_{fl,eg,br}.log all end "finished" (checks every 10 min)
  2. g back in from Fludd and Bringer: it was rejected there only because the 0.28 band cut its loop
  3. back up work/bk6 and fonts/_v6_candidate; pack book_harvest_v8 into bk6 (same reject lists)
  4. rebuild sa_roman, sa_italic, cic_roman and cic_italic (run_size.py --reuse)
  5. proofs/v9/<face>.png against fonts/, and proofs/v9/g.png (the four g's beside p)
Writes work/pipeline_v8_summary.json. Log: work/pipeline_v8.log.  (via resume_all.ps1)
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "pipeline_v8.log")
PACK = [("fl", "ufm_11104000", "sa_roman"), ("eg", "ufm_10800759", "sa_roman"), ("fl", "ufm_11104000", "sa_italic"),
        ("eg", "ufm_10800759", "sa_italic"), ("br", "ufm_260596", "cic_roman"), ("br", "ufm_260596", "cic_italic")]
FONT = {"sa_roman": "S.Augustin-Roman", "sa_italic": "S.Augustin-Italic", "cic_roman": "Cicero-Roman", "cic_italic": "Cicero-Italic"}


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} failed: {r.stdout[-400:]} {r.stderr[-800:]}")
    return r.stdout


def harvest_done():
    for b in ("fl", "eg", "br"):
        p = os.path.join(W, f"reharvest_v8_{b}.log")
        if not (os.path.exists(p) and open(p, encoding="utf-8").read().rstrip().splitlines()[-1].endswith("finished")):
            return False
    return True


def g_sheet():
    import numpy as np, cv2
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    class P(BasePen):
        def __init__(s, gs): super().__init__(gs); s.c = []; s.cur = []
        def _moveTo(s, p): s.cur = [p]
        def _lineTo(s, p): s.cur.append(p)
        def _curveToOne(s, a, b, c):
            p0 = np.array(s.cur[-1])
            for t in np.linspace(0, 1, 12)[1:]:
                s.cur.append(tuple((1-t)**3*p0 + 3*(1-t)**2*t*np.array(a) + 3*(1-t)*t**2*np.array(b) + t**3*np.array(c)))
        def _closePath(s): s.c.append(s.cur); s.cur = []
    tiles = []
    for f in FONT.values():
        t = TTFont(os.path.join(ROOT, "fonts", "_v6_candidate", f"Garamont1592{f}.otf")); gs = t.getGlyphSet(); cm = t.getBestCmap()
        for ch in "gp":
            p = P(gs); gs[cm[ord(ch)]].draw(p); img = np.zeros((1300, 800), np.uint8)
            cv2.fillPoly(img, [np.array([[x + 120, 950 - y] for x, y in c], np.int32) for c in p.c], 255)
            tiles.append(np.pad(255 - cv2.resize(img, (200, 325)), 6, constant_values=255))
    cv2.imwrite(os.path.join(ROOT, "proofs", "v9", "g.png"), np.hstack(tiles))


def main():
    log("start: waiting for reharvest_v8")
    while not harvest_done():
        time.sleep(600)
    log("reharvest finished")
    os.makedirs(os.path.join(ROOT, "proofs", "v9"), exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M")
    shutil.copytree(os.path.join(W, "bk6"), os.path.join(W, f"_bk6_before_v8_{stamp}"))
    shutil.copytree(os.path.join(ROOT, "fonts", "_v6_candidate"), os.path.join(W, f"_v6_candidate_before_v8_{stamp}"))
    for b, uid, face in PACK:
        rj = os.path.join(W, "bk6", f"reject_{b}_{face}.json")
        R = json.load(open(rj, encoding="utf-8"))
        if R["chars"].get("g", "").startswith("Nov 12"):        # the band-cut g rejects from pipeline_g.py
            R["chars"].pop("g"); json.dump(R, open(rj, "w", encoding="utf-8"), ensure_ascii=False, indent=1); log("g allowed again in", f"{b}_{face}")
        out = os.path.join(W, "bk6", f"{b}_{face}"); shutil.rmtree(out, ignore_errors=True)
        r = run([os.path.join("scripts", "pack_book_v6.py"), os.path.join(W, "book_harvest_v8", f"{uid}_{face}"), out, f"--reject={rj}"])
        log("packed", f"{b}_{face}:", r.strip().splitlines()[-1])
    summary = {}
    for face, fn in FONT.items():
        log("building", face)
        run([os.path.join("scripts", "run_size.py"), os.path.join("configs", "v6", f"{face}.json"), "--reuse"])
        R = json.load(open(os.path.join(W, f"{face}_result_v6.json"), encoding="utf-8"))
        pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join("fonts", f"Garamont1592{fn}.otf"),
                  os.path.join("fonts", "_v6_candidate", f"Garamont1592{fn}.otf"), os.path.join("proofs", "v9", f"{face}.png"),
                  f"--title={fn}: re-harvested with the deeper line band"]).strip().splitlines()[-1]
        summary[face] = dict(fidelity=R["fidelity"][0], lowest=R["fidelity"][2], proof=pr)
        log(face, "done:", R["fidelity"][0], "|", pr)
    g_sheet()
    json.dump(summary, open(os.path.join(W, "pipeline_v8_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished: proofs/v9/")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
