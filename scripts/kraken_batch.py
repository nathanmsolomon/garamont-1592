r"""Read many pages per Kraken launch (instead of one launch per page, as every project did).

As a module:   from kraken_batch import read_pages
               read_pages(images, model, suffix="_v6", outdir=None, batch=8, device="cpu", log=print)
As a command:  python -I -X utf8 kraken_batch.py --model=<ligature model> [--suffix=_v6] [--outdir=<dir>]
                      [--batch=8] [--device=cpu] <page.jpg> ... | @<file listing pages>

For each page X.jpg it writes X_mc.xml (baseline segmentation + McCATMuS) and X<suffix>.xml (the
ligature model read on the same lines), ALTO, beside the image or in --outdir: the same two files,
with the same names, that kraken_books.py (Arrighi), mdz_full.py / overnight.py (Garamont) and
ocr_draft.py (Colines) produce one page at a time. Nov 11 2026 benchmark (bench\<stamp>\report.md):
the batched output is identical to the per-page output.

Why it is faster: every launch loads Python, PyTorch and the models again (most of a single-page
launch), and Kraken sometimes stays alive long after its output is written. Here a launch covers
`batch` pages, is ended as soon as its outputs are complete and unchanged for 20 s, and anything
left unread is retried page by page; a page that still fails gets X<suffix>.fail (as before).
Finished pages are skipped, so a job can be stopped and restarted at any time.
Only the -d argument selects the device; nothing about the Kraken installation is changed.
"""
import os, sys, time, subprocess

K = os.environ.get("KRAKEN", "kraken")
MC = os.environ.get("KRAKEN_MODEL", "McCATMuS_nfd_nofix_V1.mlmodel")
ENV = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", MSYS_NO_PATHCONV="1")


def _launch(cmd, outs, limit):
    p = subprocess.Popen(cmd, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0, last, still = time.time(), None, 0
    while p.poll() is None:
        time.sleep(2)
        sizes = [os.path.getsize(o) if os.path.exists(o) else 0 for o in outs]
        still = still + 1 if all(sizes) and sizes == last else 0
        last = sizes
        if still >= 10 or time.time() - t0 > limit:      # complete and unchanged for 20 s, or too long
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)   # this launch's own tree only
            break
    return [o for o in outs if os.path.exists(o) and os.path.getsize(o)]


def _stage(pairs, tail, device, fmt, limit):
    cmd = [K, "-d", device] + fmt + ["-a"] + sum((["-i", a, b] for a, b in pairs), []) + tail
    return _launch(cmd, [b for _, b in pairs], limit)


def read_pages(images, model, suffix="_v6", outdir=None, batch=8, device="cpu", log=print, per_page_limit=900, mc_read=True):
    """mc_read=False (Garamont, Nov 24 2026): X_mc.xml holds the segmentation only, without the McCATMuS reading,
    for jobs that use only the ligature model's text (Garamont's harvest reads X_v6.xml alone). Timed on 4 pages
    of mdz_bsb11935793 under load: segmentation 40 s/page on cpu, 22 on cuda:0; ligature read 34 s/page on cpu,
    14 on cuda:0; same baselines and same text as the default on all 4 pages. Default unchanged.
    With a cuda device, a page left unread by its batch is retried page by page on the cpu."""
    def names(img):
        stem = os.path.splitext(os.path.basename(img))[0]; d = outdir or os.path.dirname(img)
        return os.path.join(d, stem + "_mc.xml"), os.path.join(d, stem + suffix + ".xml"), os.path.join(d, stem + suffix + ".fail")
    todo = [i for i in images if not os.path.exists(names(i)[1]) and not os.path.exists(names(i)[2])]
    log(f"kraken_batch: {len(todo)} of {len(images)} pages to read, {batch} per launch, device {device}"
        + ("" if mc_read else ", segmentation only in _mc.xml"))
    seg_tail = ["segment", "-bl"] + ([] if not mc_read else ["ocr", "-m", MC])
    done = 0
    for k in range(0, len(todo), batch):
        grp = todo[k:k + batch]
        for size in (len(grp), 1):                       # the batch, then whatever is left page by page
            left = [i for i in grp if not os.path.exists(names(i)[1])]
            for j in range(0, len(left), size):
                g = left[j:j + size]
                seg = [(i, names(i)[0]) for i in g if not os.path.exists(names(i)[0])]
                dev = device if size > 1 or device == "cpu" else "cpu"     # the page-by-page retry runs on the cpu
                if seg:
                    _stage(seg, seg_tail, dev, [], per_page_limit * len(seg))
                rd = [(names(i)[0], names(i)[1]) for i in g if os.path.exists(names(i)[0])]
                if rd:
                    _stage(rd, ["ocr", "-m", model], dev, ["-f", "alto"], per_page_limit * len(rd))
        for i in grp:
            if os.path.exists(names(i)[1]):
                done += 1
            else:
                open(names(i)[2], "w").close(); log("kraken_batch: failed", os.path.basename(i))
        log(f"kraken_batch: {min(k + batch, len(todo))}/{len(todo)} pages")
    return done


def main():
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    imgs = []
    for a in sys.argv[1:]:
        if a.startswith("@"):
            imgs += [l.strip() for l in open(a[1:], encoding="utf-8") if l.strip()]
        elif not a.startswith("--"):
            imgs.append(a)
    if "model" not in opt or not imgs:
        sys.exit(__doc__)
    read_pages(imgs, opt["model"], opt.get("suffix", "_v6"), opt.get("outdir"), int(opt.get("batch", 8)), opt.get("device", "cpu"),
               log=lambda *a: print(time.strftime("%Y-%m-%d %H:%M"), *a, flush=True))


if __name__ == "__main__":
    main()
