r"""Read and harvest the Bringer 1613 pages (260596, Cicero) that overnight.py skipped:
it took only every 3rd page (Nov 5 2026).
Safe to restart at any time: every step skips work already done.

    python -I -X utf8 scripts/bringer_rest.py        Step 1  per page, as overnight.py phase 1 but with ligocr_v6 directly (no v5 pass):
        Kraken segmentation + McCATMuS -> <page>_mc.xml, then ligocr_v6 -> <page>_v6.xml,
        in the OCR work folder.
Step 2  rerun_v6.py phase 2, restricted to Bringer: harvest into
        work\book_harvest_v6\ufm_260596_cic_{roman,italic}\ (finished pages are skipped),
        then the contact sheets and counts.
Log: work\bringer_rest.log. Status: work\bringer_rest_status.json.
Afterwards: repack work\bk6\br_cic_* (pack_book_v6.py) and rebuild both Cicero faces.
"""
import os, sys, glob, json, shutil, subprocess, time, importlib.util

LIG = os.environ.get("LIGATURE_OCR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Ligature OCR"))   # the ligature OCR model and its harvest scripts
spec = importlib.util.spec_from_file_location("rerun_v6", os.path.join(LIG, "rerun_v6.py"))
rv = importlib.util.module_from_spec(spec); spec.loader.exec_module(rv)
ov = rv.ov

BOOK = "ufm_260596"
SRC = os.path.join(ov.GAR, "source", "books", "ufm", "260596")
LOG = os.path.join(ov.GAR, "work", "bringer_rest.log")
STATUS = os.path.join(ov.GAR, "work", "bringer_rest_status.json")


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def status(**kw):
    st = json.load(open(STATUS, encoding="utf-8")) if os.path.exists(STATUS) else {}
    st.update(kw, updated=time.strftime("%Y-%m-%d %H:%M"))
    json.dump(st, open(STATUS, "w", encoding="utf-8"), indent=1)


def step1():
    d = os.path.join(ov.OCR, BOOK); os.makedirs(d, exist_ok=True)
    todo = sorted(glob.glob(os.path.join(SRC, "p*.jpg"))); done = 0
    for p in todo:
        img = os.path.join(d, os.path.basename(p))
        mc, v6 = img[:-4] + "_mc.xml", img[:-4] + "_v6.xml"
        if not os.path.exists(v6) and not os.path.exists(img[:-4] + ".fail") and not os.path.exists(img[:-4] + ".v6fail"):
            if not os.path.exists(img):
                shutil.copy(p, img)
            if not os.path.exists(mc):
                subprocess.run([ov.K, "-a", "-i", img, mc, "segment", "-bl", "ocr", "-m", ov.MC], env=ov.ENV, capture_output=True)
            if os.path.exists(mc):
                subprocess.run([ov.K, "-f", "alto", "-a", "-i", mc, v6, "ocr", "-m", rv.V6], env=ov.ENV, capture_output=True)
            if not os.path.exists(v6):
                open(img[:-4] + ".v6fail", "w").close(); log("ocr failed", os.path.basename(p))
        done += 1
        if done % 20 == 0:
            status(step=1, pages_done=done, pages_total=len(todo)); log(f"step 1: {done}/{len(todo)} pages")
    status(step=1, pages_done=done, pages_total=len(todo), step1="finished"); log("step 1 finished")


def step2():
    ov.HARVEST = {BOOK: ov.HARVEST[BOOK]}      # rerun_v6.phase2 reads ov.HARVEST when called
    rv.LOG = LOG; rv.status = lambda **kw: status(**{"step2_" + k: v for k, v in kw.items()})
    rv.phase2()
    status(step2="finished"); log("step 2 finished")


if __name__ == "__main__":
    log("start")
    step1()
    step2()
    log("all steps finished")
