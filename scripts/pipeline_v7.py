r"""Unattended second half of the sheet mis-cut fix (Nov 11 2026): runs on from reharvest_v7.py
to proofs, so the only manual step left is reviewing them.

  1. wait until no reharvest_v7.py process is running (checks every 10 min)
  2. take the mis-cut letters out of the by-eye reject lists (they were rejected for the
     junk the old templates let through), back up work/bk6, pack book_harvest_v7 into bk6
  3. back up fonts/_v6_candidate, rebuild sa_roman, sa_italic and cic_italic
     (run_size.py configs/v6/<face>.json --reuse; the configs carry sheet_drop)
  4. proofs/v7/<face>.png (fonts/ vs the new candidate) and proofs/v7/fixed_letters.png
     (book impressions of each fixed letter, for checking by eye)
Writes work/pipeline_v7_summary.json at the end. Log: work/pipeline_v7.log.
Usage: python -I -X utf8 scripts/pipeline_v7.py   (detached: start_pipeline_v7.ps1)
"""
import os, sys, json, time, shutil, subprocess, glob, random

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "pipeline_v7.log")
DROP = {"sa_roman": ["g", "ſi", "ſt", "J"], "sa_italic": ["g", ".", "ſ"], "cic_italic": ["fi", "ct", "j"]}
PACK = [("fl", "11104000", "sa_roman"), ("eg", "10800759", "sa_roman"), ("fl", "11104000", "sa_italic"),
        ("eg", "10800759", "sa_italic"), ("br", "260596", "cic_italic")]
FONT = {"sa_roman": "S.Augustin-Roman", "sa_italic": "S.Augustin-Italic", "cic_italic": "Cicero-Italic"}


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} failed: {r.stderr[-800:]}")
    return r.stdout


def reharvest_running():
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'reharvest_v7.py' -and $_.Name -match 'python' }).Count"],
                       capture_output=True, text=True)
    return int((r.stdout.strip() or "0")) > 0


def montage():
    import numpy as np, cv2
    random.seed(3); H = 80; rows = []
    for b, uid, face in PACK:
        for ch in DROP[face]:
            t = []; files = glob.glob(os.path.join(W, "book_harvest_v7", f"ufm_{uid}_{face}", "p*", "instances.json")); random.shuffle(files)
            for f in files:
                d = os.path.dirname(f)
                for i in json.load(open(f, encoding="utf-8"))["instances"]:
                    if i["ch"] != ch or len(t) >= 14: continue
                    a = cv2.imread(os.path.join(d, i.get("dir", ""), i["file"]), 0)
                    if a is None: continue
                    x0, y0 = i["x0"] - i["crop"][0], i["y0"] - i["crop"][1]
                    c = a[max(0, y0 - 4):y0 + i["y1"] - i["y0"] + 4, max(0, x0 - 4):x0 + i["x1"] - i["x0"] + 4]
                    if c.size and min(c.shape) > 4:
                        t.append(np.pad(cv2.resize(c, (max(1, int(c.shape[1] * H / c.shape[0])), H)), 5, constant_values=255))
                if len(t) >= 14: break
            lab = np.full((H + 10, 190), 255, np.uint8)
            cv2.putText(lab, f"{b} {face} {ch.replace('ſ', 's*')}", (3, H // 2 + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, 0, 1)
            rows.append(np.hstack([lab] + t) if t else lab)
    w = max(r.shape[1] for r in rows)
    cv2.imwrite(os.path.join(ROOT, "proofs", "v7", "fixed_letters.png"),
                np.vstack([np.pad(r, ((0, 0), (0, w - r.shape[1])), constant_values=255) for r in rows]))


def main():
    log("start: waiting for reharvest_v7")
    while reharvest_running():
        time.sleep(600)
    log("reharvest finished")
    os.makedirs(os.path.join(ROOT, "proofs", "v7"), exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M")
    if not os.path.exists(os.path.join(W, f"_bk6_before_v7")):
        shutil.copytree(os.path.join(W, "bk6"), os.path.join(W, "_bk6_before_v7"))
    for b, uid, face in PACK:
        rj = os.path.join(W, "bk6", f"reject_{b}_{face}.json")
        R = json.load(open(rj, encoding="utf-8"))
        freed = [c for c in DROP[face] if R["chars"].pop(c, None) is not None]
        json.dump(R, open(rj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        out = os.path.join(W, "bk6", f"{b}_{face}"); shutil.rmtree(out, ignore_errors=True)
        r = run([os.path.join("scripts", "pack_book_v6.py"), os.path.join(W, "book_harvest_v7", f"ufm_{uid}_{face}"), out, f"--reject={rj}"])
        log(f"packed {b}_{face} (freed from rejects: {freed}):", r.strip().splitlines()[-1])
    cand = os.path.join(ROOT, "fonts", "_v6_candidate")
    shutil.copytree(cand, os.path.join(W, f"_v6_candidate_before_v7_{stamp}"))
    summary = {}
    for face in DROP:
        log("building", face)
        run([os.path.join("scripts", "run_size.py"), os.path.join("configs", "v6", f"{face}.json"), "--reuse"])
        R = json.load(open(os.path.join(W, f"{face}_result_v6.json"), encoding="utf-8"))
        fn = f"Garamont1592{FONT[face]}.otf"
        pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join("fonts", fn), os.path.join("fonts", "_v6_candidate", fn),
                  os.path.join("proofs", "v7", f"{face}.png"), f"--title={FONT[face]}, sheet mis-cuts replaced from books"]).strip().splitlines()[-1]
        summary[face] = dict(fidelity=R["fidelity"][0], lowest=R["fidelity"][2], proof=pr)
        log(face, "done:", R["fidelity"][0], "|", pr)
    montage()
    json.dump(summary, open(os.path.join(W, "pipeline_v7_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished: proofs/v7/")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
