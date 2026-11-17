"""Download a few sample pages of every MDZ candidate (work/mdz_candidates.json), for
screen_books.py to pick out the books printed in the Berner sheet's founts (Nov 6 2026).
Only the books that pass the screen get downloaded in full later.

Usage: python -I mdz_sample.py [--pages 6] [--min-free-gb 60] [--limit N]
(detached: start_mdz_sample.ps1)

Per book -> source/books/mdz/<bsb id>/:
  manifest.json, meta.json (the candidate entry + manifest label/metadata)
  p<NNNN>.jpg   --pages pages at full size, spread evenly over 15-90% of the volume
                (front matter, plates and indexes sit at the ends); NNNN = canvas index
  survey.json   width, height, line pitch per page (harvest_ufm.line_pitch), as for ufm
  done          marker; finished books are skipped, so a restart resumes
Progress: work/mdz_sample_status.json, log work/mdz_sample.log.
"""
import sys, os, json, time, shutil, importlib.util
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
spec = importlib.util.spec_from_file_location("harvest_ufm", os.path.join(ROOT, "scripts", "harvest_ufm.py"))
hu = importlib.util.module_from_spec(spec); spec.loader.exec_module(hu)

OUT = os.path.join(ROOT, "source", "books", "mdz")
LOG = os.path.join(ROOT, "work", "mdz_sample.log")
STATUS = os.path.join(ROOT, "work", "mdz_sample_status.json")
MANIFEST = "https://api.digitale-sammlungen.de/iiif/presentation/v2/{}/manifest"
PAUSE = 0.5
hu.LOG = LOG                       # hu.get logs its retries through hu.log


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def pick(n, k):
    """k canvas indices spread over 15-90% of an n-page volume (all of a short one)."""
    if n <= k:
        return list(range(n))
    lo, hi = int(n * .15), max(int(n * .15) + k, int(n * .90))
    return sorted({int(round(x)) for x in np.linspace(lo, min(hi, n - 1), k)})


def main():
    k = int(sys.argv[sys.argv.index("--pages") + 1]) if "--pages" in sys.argv else 6
    min_free = float(sys.argv[sys.argv.index("--min-free-gb") + 1]) if "--min-free-gb" in sys.argv else 60.0
    cand = json.load(open(os.path.join(ROOT, "work", "mdz_candidates.json"), encoding="utf-8"))
    if "--limit" in sys.argv:          # a trial run on the first few books
        cand = dict(list(cand.items())[:int(sys.argv[sys.argv.index("--limit") + 1])])
    os.makedirs(OUT, exist_ok=True)
    st = dict(started=time.strftime("%Y-%m-%d %H:%M"), books_total=len(cand), books_done=0, pages=0, stopped=None)
    log(f"start: {len(cand)} candidates, {k} pages each, keep {min_free} GB free")
    for tid, c in cand.items():
        d = os.path.join(OUT, tid)
        if os.path.exists(os.path.join(d, "done")):
            st["books_done"] += 1
            continue
        try:
            if sample_book(tid, c, d, k, min_free, st) == "stop":
                return
        except Exception as e:     # one bad book must not end the run
            log(f"error {tid}: {type(e).__name__}: {e}")
    st["stopped"] = "finished all candidates"
    json.dump(st, open(STATUS, "w"), indent=1); log("finished")


def sample_book(tid, c, d, k, min_free, st):
    """Sample one book; returns "stop" when the disk limit is reached."""
    if shutil.disk_usage(OUT).free / 1e9 < min_free:
        st["stopped"] = "disk limit reached"; json.dump(st, open(STATUS, "w"), indent=1); log("STOP: disk"); return "stop"
    os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "manifest.json")
    raw = open(mp, "rb").read() if os.path.exists(mp) else hu.get(MANIFEST.format(tid))
    if not raw:
        log("no manifest", tid); return
    open(mp, "wb").write(raw)
    m = json.loads(raw)
    meta = {}
    for x in m.get("metadata", []):
        lab = x.get("label"); lab = next((l["@value"] for l in lab if l.get("@language") == "en"), str(lab)) if isinstance(lab, list) else str(lab)
        meta.setdefault(lab, str(x.get("value"))[:300])
    json.dump(dict(id=tid, year=c["year"], candidate=c, label=m.get("label"), metadata=meta),
              open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    canv = m["sequences"][0]["canvases"]
    sp = os.path.join(d, "survey.json")
    survey = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    for n in pick(len(canv), k):
        fn = f"p{n:04d}.jpg"; fp = os.path.join(d, fn)
        if not os.path.exists(fp):
            svc = canv[n]["images"][0]["resource"]["service"]["@id"]
            img = hu.get(f"{svc}/full/full/0/default.jpg")
            time.sleep(PAUSE)
            if not img:
                continue
            open(fp, "wb").write(img); st["pages"] += 1
        if fn not in survey:
            g = cv2.imdecode(np.frombuffer(open(fp, "rb").read(), np.uint8), cv2.IMREAD_GRAYSCALE)
            # MDZ serves a few hundred bytes of placeholder for some missing scans; line_pitch
            # crops those to nothing and OpenCV raises (this stopped the run on Nov 6)
            if g is not None and min(g.shape) >= 200:
                p, s = hu.line_pitch(g)
                survey[fn] = dict(w=int(g.shape[1]), h=int(g.shape[0]), pitch_px=p, strength=round(s, 3))
    json.dump(survey, open(sp, "w"), indent=0)
    open(os.path.join(d, "done"), "w").write("ok")
    st["books_done"] += 1
    if st["books_done"] % 10 == 0:
        json.dump(st, open(STATUS, "w"), indent=1)
        log(f"{st['books_done']}/{st['books_total']} books, {st['pages']} pages this run")


if __name__ == "__main__":
    main()
