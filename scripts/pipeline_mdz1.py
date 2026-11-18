r"""First Munich (MDZ) letters into the Cicero fonts (user's go-ahead, Nov 18 2026).

Only the letters eye-checked on work/vet_mdz/mdz_bsb11764429_*.png go in (a whitelist; every other
label in that harvest is rejected, so nothing unchecked reaches the fonts):
  cic_roman : K Y Z j k W            (J is really ")", E carries a "t", ? blurry, w too weak: left out)
  cic_italic: B C D F G H L N O P Q R S T U X k z j J   (real sloped italic capitals; K Y not accepted)
Steps:
  1. back up work/bk6, configs/v6/cic_*.json and fonts/_v6_candidate
  2. pack the two harvests into work/bk6/m29_cic_{roman,italic} with whitelist reject lists
  3. add them to "supp" in configs/v6/cic_{roman,italic}.json
  4. rebuild cic_roman and cic_italic (run_size.py --reuse) into fonts/_v6_candidate
  5. proofs/v10/<face>.png: the previous candidate (v9, not yet swapped) against the new one
Writes work/pipeline_mdz1_summary.json. Log: work/pipeline_mdz1.log. Rerun-safe (in resume_all.ps1).
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "pipeline_mdz1.log")
BOOK = "bsb11764429"
ACCEPT = {"cic_roman": set("KYZjkW"), "cic_italic": set("BCDFGHLNOPQRSTUXkzjJ")}
FONT = {"cic_roman": "Cicero-Roman", "cic_italic": "Cicero-Italic"}
BK = os.path.join(W, "_before_mdz1")


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} failed: {r.stdout[-400:]} {r.stderr[-800:]}")
    return r.stdout


def main():
    log("start")
    if not os.path.exists(BK):          # first run only: later reruns keep the original backup
        os.makedirs(BK)
        shutil.copytree(os.path.join(W, "bk6"), os.path.join(BK, "bk6"))
        shutil.copytree(os.path.join(ROOT, "fonts", "_v6_candidate"), os.path.join(BK, "_v6_candidate"))
        for f in FONT:
            shutil.copy(os.path.join(ROOT, "configs", "v6", f"{f}.json"), os.path.join(BK, f"{f}.json"))
        log("backed up to", BK)
    os.makedirs(os.path.join(ROOT, "proofs", "v10"), exist_ok=True)
    summary = {}
    for face, fn in FONT.items():
        src = os.path.join(W, "book_harvest_mdz", f"mdz_{BOOK}_{face}")
        counts = json.load(open(src + "_counts.json", encoding="utf-8"))
        rj = os.path.join(W, "bk6", f"reject_m29_{face}.json")
        json.dump({"chars": {c: "Nov 18 whitelist: not eye-checked / not accepted (pipeline_mdz1)" for c in counts if c not in ACCEPT[face]},
                   "files": {}}, open(rj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        out = os.path.join(W, "bk6", f"m29_{face}"); shutil.rmtree(out, ignore_errors=True)
        log("packed", face, run([os.path.join("scripts", "pack_book_v6.py"), src, out, f"--reject={rj}"]).strip().splitlines()[-1])
        cp = os.path.join(ROOT, "configs", "v6", f"{face}.json")
        C = json.load(open(cp, encoding="utf-8"))
        pat = f"work/bk6/m29_{face}/p*"
        if pat not in C["supp"].split(","):
            C["supp"] += "," + pat
            C["note_mdz1"] = f"Nov 18: Munich {BOOK} letters {''.join(sorted(ACCEPT[face]))} only (eye-checked, vet_mdz)"
            json.dump(C, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log("building", face)
        run([os.path.join("scripts", "run_size.py"), cp, "--reuse"])
        R = json.load(open(os.path.join(W, f"{face}_result_v6.json"), encoding="utf-8"))
        pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join(BK, "_v6_candidate", f"Garamont1592{fn}.otf"),
                  os.path.join("fonts", "_v6_candidate", f"Garamont1592{fn}.otf"), os.path.join("proofs", "v10", f"{face}.png"),
                  f"--title={fn}: v9 candidate vs + Munich {BOOK}"]).strip().splitlines()[-1]
        summary[face] = dict(fidelity=R["fidelity"][0], lowest=R["fidelity"][2], proof=pr)
        log(face, "done:", R["fidelity"][0], "|", pr)
    json.dump(summary, open(os.path.join(W, "pipeline_mdz1_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished: proofs/v10/")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
