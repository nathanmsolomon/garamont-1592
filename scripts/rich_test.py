r"""Test (Dec 10 2026, user's go-ahead): can the books make thinly attested letters BETTER, not just fill gaps?

Today a letter takes book impressions only if the 1592/1622 sheets show it 3 times or fewer (average.py RARE = 3).
This builds the Cicero roman twice more, letting the books also help letters the sheets show up to 10 times
(f & v æ N q h) and up to 20 (adds l p b , d ſ s), from the same vetted sources as the current font (Bringer
1613 all letters; the whitelisted Munich letters), then re-adds the provisional plate letters as usual.

Isolated: it runs a copy of scripts/ (from git HEAD, so another session's uncommitted edits are not in it)
in work/_rich_test/scripts, with its own work/cic_romanR<n>_* dirs, fonts in fonts/_rich_test/R<n>/ and its own
configs. Nothing the current fonts or candidates use is written.
Outputs: proofs/rich_test/cic_roman_R<n>.png (current fonts/ vs test), work/_rich_test/fid_*.json (per-letter IoU
against the sheet impressions), work/_rich_test/summary.json. Log: work/_rich_test/rich_test.log.
"""
import os, sys, json, time, shutil, subprocess, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T = os.path.join(ROOT, "work", "_rich_test")
TS = os.path.join(T, "scripts")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(T, "rich_test.log")
LEVELS = [10, 20, 3]     # 3 = today's rule, a control: it should reproduce the current font
SRC_DIRS = ["al_p0", "al_p1", "avg3", "seg_p0", "seg_p1"]


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args, env=None):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"{os.path.basename(args[0])} failed: {r.stdout[-400:]} {r.stderr[-1200:]}")
    return r.stdout


def patch(fn, old, new, count=1):
    p = os.path.join(TS, fn); s = open(p, encoding="utf-8").read()
    if s.count(old) < 1:
        raise RuntimeError(f"patch target not found in {fn}: {old[:60]}")
    s = s.replace(old, new) if count == 0 else s.replace(old, new, count)
    open(p, "w", encoding="utf-8").write(s)


def setup():
    shutil.rmtree(TS, ignore_errors=True); os.makedirs(T, exist_ok=True)
    tar = os.path.join(T, "scripts_head.tar")
    subprocess.run(["git", "archive", "-o", tar, "HEAD", "scripts"], cwd=ROOT, check=True)
    subprocess.run(["tar", "-xf", tar, "-C", T], check=True); os.remove(tar)
    patch("average.py", "    RARE = 3\n", '    RARE = int(os.environ.get("GARAMONT_RARE", "3"))   # rich_test.py\n')
    root_line = 'ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))'
    for fn in ("add_plate_letters.py", "vervliet_plates.py"):
        patch(fn, root_line, f"ROOT = {ROOT!r}  # rich_test.py: the project, not this copy")
    faces = "".join(f'    "cic_romanR{n}": ("v073a_cic_roman", "work/cic_romanR{n}_result_R{n}.json", '
                    f'"work/_rich_test/cic_romanR{n}.json", "!(01345689:E’"),\n' for n in LEVELS)
    patch("add_plate_letters.py", "FACES = {\n", "FACES = {\n" + faces)
    patch("add_plate_letters.py", 'fn = f"fonts/_v6_candidate/', 'fn = f"{C[\'fonts_dir\']}/')
    patch("add_plate_letters.py", '"work/vervliet/plate_letters.json"', '"work/_rich_test/plate_letters.json"', 0)
    log("scripts copied from HEAD and patched:", TS)


def main():
    log("start")
    setup()
    base = json.load(open(os.path.join(ROOT, "configs", "v6", "cic_roman.json"), encoding="utf-8"))
    al = ["work/cic_roman_al_p0", "work/cic_roman_al_p1"]
    pitch = json.load(open(os.path.join(ROOT, "work", "cic_roman_result_v6.json"), encoding="utf-8"))["pitch_px"]
    env0 = dict(os.environ, TYPELIB_PROJECT=ROOT, CASLON_SINGLES_KEY="cic_roman_avgS")
    os.makedirs(os.path.join(ROOT, "proofs", "rich_test"), exist_ok=True)
    fid = os.path.join(T, "fid_current.json")
    run([os.path.join(TS, "fidelity.py"), "work/cic_roman_upright_v6.otf", str(pitch)] + al + [f"--json={fid}"], env0)
    summary = {}
    for n in LEVELS:
        nm = f"cic_romanR{n}"
        for d in SRC_DIRS:
            dst = os.path.join(ROOT, "work", f"{nm}_{d}"); shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(os.path.join(ROOT, "work", f"cic_roman_{d}"), dst)
        C = dict(base, name=nm, fonts_dir=f"fonts/_rich_test/R{n}", tag=f"_R{n}",
                 note_rich=f"rich_test.py: books also help letters the sheets show up to {n} times")
        os.makedirs(os.path.join(ROOT, C["fonts_dir"]), exist_ok=True)
        cp = os.path.join(T, f"{nm}.json"); json.dump(C, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        env = dict(env0, GARAMONT_RARE=str(n))
        log(f"R{n}: building (books help letters shown <= {n} times)")
        run([os.path.join(TS, "run_size.py"), cp, "--reuse"], env)
        log(f"R{n}: re-adding plate letters")
        run([os.path.join(TS, "add_plate_letters.py"), nm], env)
        fj = os.path.join(T, f"fid_R{n}.json")
        run([os.path.join(TS, "fidelity.py"), f"work/{nm}_upright_R{n}.otf", str(pitch)] + al + [f"--json={fj}"], env)
        out = os.path.join("proofs", "rich_test", f"cic_roman_R{n}.png")
        pr = run([os.path.join(TS, "proof_v6_grid.py"), "fonts/Garamont1592Cicero-Roman.otf",
                  f"{C['fonts_dir']}/Garamont1592Cicero-Roman.otf", out,
                  f"--title=Cicero roman: current vs books also helping letters the sheets show <= {n} times"], env)
        a, b = json.load(open(fid, encoding="utf-8")), json.load(open(fj, encoding="utf-8"))
        ch = {c: [a[c][0], b[c][0], a[c][1]] for c in b if c in a and abs(b[c][0] - a[c][0]) >= 0.01}
        summary[f"R{n}"] = dict(proof=out, proof_note=pr.strip().splitlines()[-1] if pr.strip() else "",
                                changed_iou={c: v for c, v in sorted(ch.items(), key=lambda x: x[1][1] - x[1][0])})
        log(f"R{n} done:", json.dumps(summary[f"R{n}"]["changed_iou"], ensure_ascii=False))
    json.dump(summary, open(os.path.join(T, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
