r"""Unattended fixes found on the v7 proofs (Nov 12 2026), run after floor3_cic_roman.py:

  * roman g lost its lower bowl. In Fludd (S. Augustin) and Bringer (Cicero) the bowl is a
    faint hairline (depth/height 0.18-0.45, against Egenolff 0.49 and the sheet 0.66), so the
    average falls under the outline threshold. S. Augustin roman g now comes from Egenolff
    only (g rejected in Fludd); Cicero roman g from the sheet only (g rejected in Bringer).
  * J (S. Augustin roman) and j (Cicero italic): the book impressions are junk; rejected in
    scripts/reject_glyphs.json (average.py) and so dropped from the fonts.
  * Cicero italic h had a 35 px left side; merge_metrics.py now resets outlying book sides.

Steps: wait for work/floor3_cic_roman.log to end "finished" (checks every 10 min); add the g
rejects; back up bk6 and the candidates; repack fl_sa_roman and br_cic_roman; rebuild
sa_roman and cic_roman (run_size --reuse) and re-space cic_italic (--reuse --respace);
proofs/v8/<face>.png against fonts/. Writes work/pipeline_g_summary.json.
Log: work/pipeline_g.log.   Usage: python -I -X utf8 scripts/pipeline_g.py (via resume_all.ps1)
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "pipeline_g.log")
G_REJECT = {"fl_sa_roman": "Nov 12: Fludd prints the g's lower bowl as a faint hairline; the average loses it (Egenolff's g used)",
            "br_cic_roman": "Nov 12: Bringer prints the g's lower bowl faintly; the sheet's own g has the full bowl"}
PACK = {"fl_sa_roman": "ufm_11104000_sa_roman", "br_cic_roman": "ufm_260596_cic_roman"}
FONT = {"sa_roman": "S.Augustin-Roman", "cic_roman": "Cicero-Roman", "cic_italic": "Cicero-Italic"}


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} failed: {r.stdout[-400:]} {r.stderr[-800:]}")
    return r.stdout


def floor3_done():
    p = os.path.join(W, "floor3_cic_roman.log")
    return os.path.exists(p) and open(p, encoding="utf-8").read().rstrip().splitlines()[-1].endswith("finished")


def main():
    log("start: waiting for floor3_cic_roman")
    while not floor3_done():
        time.sleep(600)
    stamp = time.strftime("%Y%m%d_%H%M")
    shutil.copytree(os.path.join(W, "bk6"), os.path.join(W, f"_bk6_before_g_{stamp}"))
    shutil.copytree(os.path.join(ROOT, "fonts", "_v6_candidate"), os.path.join(W, f"_v6_candidate_before_g_{stamp}"))
    for key, why in G_REJECT.items():
        rj = os.path.join(W, "bk6", f"reject_{key}.json")
        R = json.load(open(rj, encoding="utf-8")); R["chars"]["g"] = why
        json.dump(R, open(rj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        out = os.path.join(W, "bk6", key); shutil.rmtree(out, ignore_errors=True)
        src = os.path.join(W, "book_harvest_v7" if key.startswith("fl") else "book_harvest_v6", PACK[key])
        r = run([os.path.join("scripts", "pack_book_v6.py"), src, out, f"--reject={rj}"])
        log("packed", key, "(g rejected):", r.strip().splitlines()[-1])
    summary = {}
    for face, extra in (("sa_roman", []), ("cic_roman", []), ("cic_italic", ["--respace"])):
        log("building", face, *extra)
        run([os.path.join("scripts", "run_size.py"), os.path.join("configs", "v6", f"{face}.json"), "--reuse", *extra])
        R = json.load(open(os.path.join(W, f"{face}_result_v6.json"), encoding="utf-8"))
        fn = f"Garamont1592{FONT[face]}.otf"
        os.makedirs(os.path.join(ROOT, "proofs", "v8"), exist_ok=True)
        pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join("fonts", fn), os.path.join("fonts", "_v6_candidate", fn),
                  os.path.join("proofs", "v8", f"{face}.png"), f"--title={FONT[face]}: g bowl, J/j, h spacing fixes"]).strip().splitlines()[-1]
        summary[face] = dict(fidelity=R["fidelity"][0], lowest=R["fidelity"][2], proof=pr)
        log(face, "done:", R["fidelity"][0], "|", pr)
    json.dump(summary, open(os.path.join(W, "pipeline_g_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished: proofs/v8/")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
