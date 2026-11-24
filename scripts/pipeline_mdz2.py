r"""Second Munich (MDZ) supplement for the Cicero fonts (user's go-ahead, Nov 24 2026).

Only the letters eye-checked on work/vet_mdz/*.png (Nov 21 and Nov 24) go in. Each book has a whitelist,
and every other label in its harvest is rejected:
  cic_roman : w ? (bsb00089206)   Y ? (bsb11926719)   ? (bsb11936258)
  cic_italic: z Z ? (bsb11922697)   ? (bsb11926719)   ? (bsb11703240)
Left out: the italics of bsb00089206 and bsb11936258, which fail vetting (core 0.63 / 0.61); every book's J and E (junk).
Steps:
  1. back up work/bk6, configs/v6/cic_*.json and fonts/_v6_candidate into work/_before_mdz2/
  2. pack each (book, face) into work/bk6/m2_<book>_<face> with a whitelist reject list
  3. add them to "supp" in configs/v6/cic_{roman,italic}.json
  4. rebuild both faces (run_size.py --reuse) into fonts/_v6_candidate
  5. proofs/v11/<face>.png: the current fonts (= candidates before this run) against the new ones
Writes work/pipeline_mdz2_summary.json. Log: work/pipeline_mdz2.log. Rerun-safe (in resume_all.ps1).
fonts/ is not touched: swap only with the user's OK after a look at proofs/v11.
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "pipeline_mdz2.log")
ACCEPT = {
    "cic_roman": {"bsb00089206": "w?", "bsb11926719": "Y?", "bsb11936258": "?"},
    "cic_italic": {"bsb11922697": "zZ?", "bsb11926719": "?", "bsb11703240": "?"},
}
FONT = {"cic_roman": "Cicero-Roman", "cic_italic": "Cicero-Italic"}
BK = os.path.join(W, "_before_mdz2")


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
    os.makedirs(os.path.join(ROOT, "proofs", "v11"), exist_ok=True)
    summary = {}
    for face, fn in FONT.items():
        cp = os.path.join(ROOT, "configs", "v6", f"{face}.json")
        C = json.load(open(cp, encoding="utf-8"))
        supp = C["supp"].split(",")
        for book, letters in ACCEPT[face].items():
            src = os.path.join(W, "book_harvest_mdz", f"mdz_{book}_{face}")
            counts = json.load(open(src + "_counts.json", encoding="utf-8"))
            tag = f"m2_{book}_{face}"
            rj = os.path.join(W, "bk6", f"reject_{tag}.json")
            json.dump({"chars": {c: "Nov 24 whitelist: not eye-checked / not accepted (pipeline_mdz2)"
                                 for c in counts if c not in letters}, "files": {}},
                      open(rj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            out = os.path.join(W, "bk6", tag); shutil.rmtree(out, ignore_errors=True)
            last = run([os.path.join("scripts", "pack_book_v6.py"), src, out, f"--reject={rj}"]).strip().splitlines()
            log("packed", tag, letters, last[-1] if last else "")
            pat = f"work/bk6/{tag}/p*"
            if pat not in supp:
                supp.append(pat)
        C["supp"] = ",".join(supp)
        C["note_mdz2"] = "Nov 24: Munich letters " + "; ".join(f"{b} {l}" for b, l in ACCEPT[face].items()) + " only (eye-checked, vet_mdz)"
        json.dump(C, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log("building", face)
        run([os.path.join("scripts", "run_size.py"), cp, "--reuse"])
        R = json.load(open(os.path.join(W, f"{face}_result_v6.json"), encoding="utf-8"))
        pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join(BK, "_v6_candidate", f"Garamont1592{fn}.otf"),
                  os.path.join("fonts", "_v6_candidate", f"Garamont1592{fn}.otf"), os.path.join("proofs", "v11", f"{face}.png"),
                  f"--title={fn}: current vs + Munich supplement 2"]).strip().splitlines()[-1]
        summary[face] = dict(fidelity=R["fidelity"][0], lowest=R["fidelity"][2], proof=pr)
        log(face, "done:", R["fidelity"][0], "|", pr)
    json.dump(summary, open(os.path.join(W, "pipeline_mdz2_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished: proofs/v11/")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
