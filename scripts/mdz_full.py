r"""Download, read and harvest the MDZ books picked by the screening (Nov 11 2026).

The list (work/mdz_full_list.json, rebuilt here when missing books are added) is: the 25
editions the user chose first (13 S. Augustin, 12 Cicero), then every other unique edition
with a roman screen score >= 0.60 whose line pitch at BSB's usual 300 ppi falls in the
S. Augustin (88-99.5 mm / 20 lines) or Cicero (78-85.5) class, best score first: 170 books.
Harvesting only gathers evidence; which books feed the fonts is decided separately.

Usage: python -I -X utf8 scripts/mdz_full.py [--max-pages 0] [--workers 2 --worker 0|1]
(0 pages = whole volume, the default; detached: scripts/resume_all.ps1)   Restartable: every step
skips work already done.
Nov 17 2026 (user's go-ahead): OCR goes through _typelib/kraken_batch.py (8 pages per Kraken
launch; benchmarked Nov 11 at ~3.5x faster with identical output), and the list is split between
--workers processes: worker k takes the books whose list position % workers == k. Each worker
has its own status file (work/mdz_full_status_w<k>.json) and ends its part with
"WORKER <k> DONE" in the shared log; resume_all.ps1 restarts each worker separately.

Per book, in list order:
  1. pages: every canvas (or --max-pages spread over 5-95% of the volume) -> source/books/mdz/<bsb id>/p<NNNN>.jpg (NNNN = canvas index, as the samples)
  2. OCR as overnight.py phase 1, with ligocr_v6 directly: Kraken segmentation + McCATMuS
     -> <page>_mc.xml, then ligocr_v6 -> <page>_v6.xml, in N:\SimTools\_tmp\ocr\mdz_<bsb id>\
  3. harvest (rerun_v6.phase2) against the cleaned sheet templates of the book's size
     (reharvest_v7.py's fill lists) -> work/book_harvest_mdz/mdz_<bsb id>_<face>/
Log: work/mdz_full.log. Status: work/mdz_full_status.json.
"""
import os, sys, json, time, shutil, subprocess, importlib.util, glob
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
r7 = load("reharvest_v7", os.path.join(ROOT, "scripts", "reharvest_v7.py"))
hu = load("harvest_ufm", os.path.join(ROOT, "scripts", "harvest_ufm.py"))
rv, ov = r7.rv, r7.ov
sys.path.insert(0, r"N:\Claude Work\_typelib")
import kraken_batch  # noqa: E402

SRC = os.path.join(ROOT, "source", "books", "mdz")
LOG = os.path.join(ROOT, "work", "mdz_full.log")
STATUS = os.path.join(ROOT, "work", "mdz_full_status.json")
MANIFEST = "https://api.digitale-sammlungen.de/iiif/presentation/v2/{}/manifest"
FACES = {"sa": [("sa_roman", "sa_roman_avg3c", "roman", 0), ("sa_italic", "sa_italic_avg3c", "italic", 13.5)],
         "cic": [("cic_roman", "cic_roman_avg3", "roman", 0), ("cic_italic", "cic_italic_avg3c", "italic", 13.5)]}
hu.LOG = LOG


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def status(**kw):
    st = json.load(open(STATUS, encoding="utf-8")) if os.path.exists(STATUS) else {}
    st.update(kw, updated=time.strftime("%Y-%m-%d %H:%M"))
    json.dump(st, open(STATUS, "w", encoding="utf-8"), indent=1)


def pages(bid, cap):
    d = os.path.join(SRC, bid); os.makedirs(d, exist_ok=True)
    mp = os.path.join(d, "manifest.json")
    raw = open(mp, "rb").read() if os.path.exists(mp) else b""
    try:
        json.loads(raw)
    except ValueError:                                 # missing, or cut short (the Dec 6 full disk)
        raw = hu.get(MANIFEST.format(bid))
    open(mp, "wb").write(raw)
    canv = json.loads(raw)["sequences"][0]["canvases"]
    n = len(canv)
    idx = range(n) if not cap or n <= cap else sorted({int(round(x)) for x in np.linspace(n * .05, n * .95 - 1, cap)})
    got = []
    for k in idx:
        fp = os.path.join(d, f"p{k:04d}.jpg")
        if not os.path.exists(fp):
            img = hu.get(canv[k]["images"][0]["resource"]["service"]["@id"] + "/full/full/0/default.jpg")
            time.sleep(0.5)
            if not img or len(img) < 5000:          # missing scan or placeholder
                continue
            open(fp, "wb").write(img)
        got.append(fp)
    return n, got


def run_limited(cmd, out, limit=1800):
    """Run Kraken, ending it once its output file is written and has stopped changing.
    On Nov 11 a Kraken call wrote its ALTO at 07:46 and was still alive at 12:24; the whole
    process tree is killed then, or after `limit` seconds in any case."""
    p = subprocess.Popen(cmd, env=ov.ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0, last, still = time.time(), None, 0
    while p.poll() is None:
        time.sleep(5)
        size = os.path.getsize(out) if os.path.exists(out) else None
        still = still + 1 if size and size == last else 0
        last = size
        if still >= 6 or time.time() - t0 > limit:       # output unchanged for 30 s, or too long
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            if not size:
                log("  kraken timed out, killed:", os.path.basename(out))
            break


def ocr(bid, files):
    """Batched Kraken (same two ALTO files per page as the old one-page-per-launch loop)."""
    d = os.path.join(ov.OCR, f"mdz_{bid}"); os.makedirs(d, exist_ok=True)
    todo = []
    for p in files:
        img = os.path.join(d, os.path.basename(p))
        if os.path.exists(img[:-4] + "_v6.xml") or os.path.exists(img[:-4] + ".v6fail"):
            continue                                   # read, or failed under the old loop
        if not os.path.exists(img):
            shutil.copy(p, img)
        todo.append(img)
    n0 = len(files) - len(todo)

    def blog(*a):
        s = " ".join(str(x) for x in a)
        if "failed" in s:
            log(" ", bid, s)
        elif s.startswith("kraken_batch:") and "/" in s and "pages" in s:
            try:
                k = int(s.split()[1].split("/")[0])
                status(book=bid, step="ocr", page=n0 + k, of=len(files))
            except ValueError:
                pass
    # Nov 24 2026 (user's go-ahead): GPU, and segmentation without the McCATMuS reading the harvest never uses;
    # ~36 s/page instead of ~110, same lines and text (see kraken_batch.read_pages)
    kraken_batch.read_pages(todo, rv.V6, suffix="_v6", batch=8, device="cuda:0", log=blog, mc_read=False)
    for img in todo:                                   # keep the old fail marker the rest of the job knows
        if os.path.exists(img[:-4] + "_v6.fail") and not os.path.exists(img[:-4] + "_v6.xml"):
            open(img[:-4] + ".v6fail", "w").close()


def harvest(bid, face):
    ov.HARVEST = {f"mdz_{bid}": FACES[face]}
    ov.ROMAN_FILL, ov.ITAL_FILL = r7.ROMAN_FILL, r7.ITAL_FILL
    rv.OUT = os.path.join(ROOT, "work", "book_harvest_mdz")
    rv.LOG = LOG; rv.status = lambda **kw: None
    # Dec 9 2026: the disk filled for two minutes mid-book and 242 pages failed; phase2 logs a failed page
    # and moves on. Pages that fail for lack of space are now counted, and phase2 runs again once there is
    # room (it redoes only pages without instances.json), so the book is not marked harvested with gaps.
    plain = getattr(rv, "_plain_log", rv.log); rv._plain_log = plain
    full = [0]

    def counting_log(*a):
        s = " ".join(str(x) for x in a)
        if "Errno 28" in s or "WinError 112" in s or "not enough space" in s:
            full[0] += 1
        plain(*a)
    rv.log = counting_log
    for attempt in range(5):
        full[0] = 0
        wait_for_space()
        # Dec 10 2026: a page whose instances.json was cut short by a full disk counts as done in phase2 and then
        # breaks the book's counts (bsb11924639 p0030, Dec 9): such a page is redone
        for fc in FACES[face]:
            for ij in glob.glob(os.path.join(rv.OUT, f"mdz_{bid}_{fc[0]}", "p*", "instances.json")):
                try:
                    json.load(open(ij, encoding="utf-8"))
                except ValueError:
                    os.remove(ij); log(f"  {bid}: {os.path.relpath(ij, rv.OUT)} was cut short; page redone")
        rv.phase2()
        if not full[0]:
            return
        log(f"  {bid}: {full[0]} pages failed for lack of disk space; harvesting them again")
    raise OSError(28, f"{bid}: pages still failing for lack of disk space")


def book_list():
    """The user's 25 first, then every other screened edition of either size, best first."""
    import re
    lp = os.path.join(ROOT, "work", "mdz_full_list.json")
    sel = json.load(open(lp, encoding="utf-8"))
    if len(sel) > 25:
        return sel
    B = json.load(open(os.path.join(ROOT, "work", "screen_mdz_books.json"), encoding="utf-8"))
    C = json.load(open(os.path.join(ROOT, "work", "mdz_candidates.json"), encoding="utf-8"))
    key = lambda t: re.sub(r"[^a-z]", "", t.lower())[:22]
    seen = {key(r["title"]) for r in sel} | {r["book"] for r in sel}
    for b in sorted(B, key=lambda b: -b["roman"]):
        if b["roman"] < 0.60:
            break
        mm = 20 * 25.4 * b["ppi_if_cicero"] * (94.8 / 600) / 300
        face = "cic" if 78 <= mm < 85.5 else "sa" if 88 <= mm < 99.5 else None
        t = C.get(b["book"], {}).get("title", b["title"])
        if face and b["book"] not in seen and key(t) not in seen:
            seen |= {b["book"], key(t)}
            sel.append(dict(book=b["book"], year=b["year"], roman=b["roman"], mm20_at300=round(mm, 1), title=t[:45], face=face))
    json.dump(sel, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sel


def main():
    global STATUS
    arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
    cap, W, w = arg("--max-pages", 0), arg("--workers", 1), arg("--worker", 0)
    if W > 1:
        STATUS = os.path.join(ROOT, "work", f"mdz_full_status_w{w}.json")
    sel = book_list()
    log(f"start: {len(sel)} books, " + (f"up to {cap} pages each" if cap else "whole volumes")
        + (f"; worker {w} of {W} (list positions % {W} == {w})" if W > 1 else ""))
    errors = 0
    for i, r in enumerate(sel):
        if i % W != w:
            continue
        bid = r["book"]
        if os.path.exists(os.path.join(SRC, bid, "harvested")):
            continue
        while True:
            # Dec 8 2026: on Dec 6 the disk filled, and every remaining book failed in seconds and the worker
            # reported DONE. Now a low disk pauses the worker and the same book is tried again; a book is marked
            # harvested only if the disk still had room at the end (pages that failed have no instances.json
            # and are redone on the retry).
            wait_for_space()
            try:
                n, files = pages(bid, cap)
                log(f"[{i + 1}/{len(sel)}] {bid} ({r['face']}, {r['year']}) {len(files)} of {n} pages: {r['title'][:60]}")
                status(book=bid, n=i + 1, of=len(sel), step="ocr")
                ocr(bid, files)
                status(book=bid, n=i + 1, of=len(sel), step="harvest")
                harvest(bid, r["face"])
                if low_space():
                    raise OSError(28, "disk low after harvest; book will be redone")
                open(os.path.join(SRC, bid, "harvested"), "w").write("ok")
                drop_ocr_copies(bid)
                break
            except Exception as e:             # one bad book must not end the run
                log(f"error {bid}: {type(e).__name__}: {e}")
                if not (isinstance(e, OSError) and (e.errno == 28 or getattr(e, "winerror", 0) == 112 or low_space())):
                    errors += 1
                    break
    status(step="finished")
    log((f"WORKER {w} DONE" if W > 1 else "ALL BOOKS DONE") if not errors else f"worker {w} ended with {errors} failed books")


MIN_FREE_GB = 8


def drop_ocr_copies(bid):
    """Dec 8 2026 (user's OK): once a book is harvested, delete the page-scan copies Kraken read in the OCR
    folder; the originals stay in source/books/mdz/<bid>, and the ALTO XML stays. To harvest the book again,
    copy the .jpg files back from source first (ocr() does this for any page without its XML)."""
    d = os.path.join(ov.OCR, f"mdz_{bid}")
    if not os.path.isdir(d):
        return
    n = b = 0
    for f in os.listdir(d):
        src = os.path.join(SRC, bid, f)
        if f.endswith(".jpg") and os.path.exists(src) and os.path.getsize(src) > 0:
            p = os.path.join(d, f); b += os.path.getsize(p); os.remove(p); n += 1
    log(f"  {bid}: deleted {n} OCR scan copies ({b / 2**30:.1f} GB); originals kept in source")


def low_space():
    return shutil.disk_usage(ROOT).free < MIN_FREE_GB * 2**30


def wait_for_space():
    if not low_space():
        return
    log(f"disk below {MIN_FREE_GB} GB free: waiting")
    while low_space():
        time.sleep(600)
    log("disk has room again: resuming")


if __name__ == "__main__":
    main()
