r"""Cicero roman rebuilt with the 3-impression floor (Nov 11 2026, user's decision: Garamont's
book-only letters need 3 agreeing impressions, not 5; average.py MIN_BOOK). pipeline_v7.py
rebuilds sa_roman, sa_italic and cic_italic, which pick the new floor up by themselves; this
does the fourth face, cic_roman (expected gain: J, 3 impressions), AFTER pipeline_v7 has finished,
so the two never write fonts/_v6_candidate at the same time.

  1. wait for work/pipeline_v7_summary.json (checks every 10 min)
  2. back up the Cicero roman candidate + work/cic_roman_avgS glyph list
  3. run_size.py configs/v6/cic_roman.json --reuse
  4. proofs/v7/cic_roman.png (fonts/ vs the new candidate)
Writes work/floor3_cic_roman_summary.json; log work/floor3_cic_roman.log ("finished" on its last
line when done). Nothing is swapped into fonts/: that needs the user's OK, as for v7.
Usage: python -I -X utf8 scripts/floor3_cic_roman.py   (detached: scripts/resume_all.ps1 starts it)
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "floor3_cic_roman.log")
FN = "Garamont1592Cicero-Roman.otf"


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} failed: {r.stderr[-800:]}")
    return r.stdout


def chars(avg):
    p = os.path.join(avg, "glyphs.json")
    return {v["ch"]: v.get("n") for v in json.load(open(p, encoding="utf-8"))["glyphs"].values()} if os.path.exists(p) else {}


def main():
    log("start: waiting for pipeline_v7")
    while not os.path.exists(os.path.join(W, "pipeline_v7_summary.json")):
        time.sleep(600)
    bk = os.path.join(W, "_before_floor3_nov11"); os.makedirs(bk, exist_ok=True)
    for f in os.listdir(os.path.join(ROOT, "fonts", "_v6_candidate")):
        if "Cicero" in f and f.endswith("-Roman.otf") and not os.path.exists(os.path.join(bk, f)):
            shutil.copy2(os.path.join(ROOT, "fonts", "_v6_candidate", f), bk)
    before = chars(os.path.join(W, "cic_roman_avgS"))
    json.dump(before, open(os.path.join(bk, "cic_roman_avgS_glyphs_before.json"), "w", encoding="utf-8"), ensure_ascii=False)
    log("building cic_roman")
    run([os.path.join("scripts", "run_size.py"), os.path.join("configs", "v6", "cic_roman.json"), "--reuse"])
    after = chars(os.path.join(W, "cic_roman_avgS"))
    R = json.load(open(os.path.join(W, "cic_roman_result_v6.json"), encoding="utf-8"))
    os.makedirs(os.path.join(ROOT, "proofs", "v7"), exist_ok=True)
    pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join("fonts", FN), os.path.join("fonts", "_v6_candidate", FN),
              os.path.join("proofs", "v7", "cic_roman.png"), "--title=Cicero-Roman, 3-impression floor"]).strip().splitlines()[-1]
    S = dict(fidelity=R["fidelity"][0], added={c: after[c] for c in after if c not in before},
             lost=[c for c in before if c not in after], proof=pr)
    json.dump(S, open(os.path.join(W, "floor3_cic_roman_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("added", S["added"], "lost", S["lost"], "|", pr)
    log("finished")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
