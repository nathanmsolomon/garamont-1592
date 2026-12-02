r"""Third Munich (MDZ) supplement: the Cicero roman U (Dec 1 2026).

Vetting of eight new Munich books (work/vet_mdz_dec01.log): all eight romans pass. Eye check (contact sheets of the
crops): bsb11742272 (Mylius, 1618; roman core 0.723) prints a clean, consistent roman capital U, 41 impressions.
U is "optional" for the Cicero roman (configs/target_sets.json: not on Vervliet plate 73; accepted if found 3+ times).
Rejected by eye the same day: the Thucydides (bsb11935793) italic "K" (11 = upright roman K and X set in italic text);
roman E in every book (real E, but each crop takes in the next letter: "Et", "Ex", "Er"; the plate E stays).
Steps:
  1. back up work/bk6, configs/v6/cic_roman.json and fonts/_v6_candidate into work/_before_mdz3/
  2. pack bsb11742272 cic_roman with a whitelist (U only) into work/bk6/m3_bsb11742272_cic_roman
  3. add it to "supp" in configs/v6/cic_roman.json; rebuild (run_size.py --reuse)
  4. re-add the provisional plate letters (add_plate_letters.py cic_roman), since the rebuild makes new averages
  5. proofs/v13/cic_roman.png: fonts/ (current) against the new candidate
Writes work/pipeline_mdz3_summary.json. Log: work/pipeline_mdz3.log. fonts/ is not touched.
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
W = os.path.join(ROOT, "work")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(W, "pipeline_mdz3.log")
ACCEPT = {"cic_roman": {"bsb11742272": "U"}}
FONT = {"cic_roman": "Cicero-Roman"}
BK = os.path.join(W, "_before_mdz3")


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
    if not os.path.exists(BK):
        os.makedirs(BK)
        shutil.copytree(os.path.join(W, "bk6"), os.path.join(BK, "bk6"))
        shutil.copytree(os.path.join(ROOT, "fonts", "_v6_candidate"), os.path.join(BK, "_v6_candidate"))
        for f in FONT:
            shutil.copy(os.path.join(ROOT, "configs", "v6", f"{f}.json"), os.path.join(BK, f"{f}.json"))
        log("backed up to", BK)
    os.makedirs(os.path.join(ROOT, "proofs", "v13"), exist_ok=True)
    summary = {}
    for face, fn in FONT.items():
        cp = os.path.join(ROOT, "configs", "v6", f"{face}.json")
        C = json.load(open(cp, encoding="utf-8"))
        supp = C["supp"].split(",")
        for book, letters in ACCEPT[face].items():
            src = os.path.join(W, "book_harvest_mdz", f"mdz_{book}_{face}")
            counts = json.load(open(src + "_counts.json", encoding="utf-8"))
            tag = f"m3_{book}_{face}"
            rj = os.path.join(W, "bk6", f"reject_{tag}.json")
            json.dump({"chars": {c: "Dec 1 whitelist: not eye-checked / not accepted (pipeline_mdz3)"
                                 for c in counts if c not in letters}, "files": {}},
                      open(rj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            out = os.path.join(W, "bk6", tag); shutil.rmtree(out, ignore_errors=True)
            last = run([os.path.join("scripts", "pack_book_v6.py"), src, out, f"--reject={rj}"]).strip().splitlines()
            log("packed", tag, letters, last[-1] if last else "")
            pat = f"work/bk6/{tag}/p*"
            if pat not in supp:
                supp.append(pat)
        C["supp"] = ",".join(supp)
        C["note_mdz3"] = "Dec 1: Munich letters " + "; ".join(f"{b} {l}" for b, l in ACCEPT[face].items()) + " only (eye-checked, vet_mdz)"
        json.dump(C, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log("building", face)
        run([os.path.join("scripts", "run_size.py"), cp, "--reuse"])
        log("re-adding plate letters", face)
        run([os.path.join("scripts", "add_plate_letters.py"), face])
        R = json.load(open(os.path.join(W, f"{face}_result_v6.json"), encoding="utf-8"))
        pr = run([os.path.join("scripts", "proof_v6_grid.py"), os.path.join("fonts", f"Garamont1592{fn}.otf"),
                  os.path.join("fonts", "_v6_candidate", f"Garamont1592{fn}.otf"), os.path.join("proofs", "v13", f"{face}.png"),
                  f"--title={fn}: current vs + Munich supplement 3 (U)"]).strip().splitlines()[-1]
        summary[face] = dict(fidelity=R["fidelity"][0], lowest=R["fidelity"][2], proof=pr)
        log(face, "done:", R["fidelity"][0], "|", pr)
    json.dump(summary, open(os.path.join(W, "pipeline_mdz3_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished: proofs/v13/")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
