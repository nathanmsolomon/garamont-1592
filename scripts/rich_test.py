r"""Test (Dec 10 2026, user's go-ahead): can the books make thinly attested letters BETTER, not just fill gaps?

Today a letter takes book impressions only if the 1592/1622 sheets show it 3 times or fewer (average.py RARE = 3).
This rebuilds the Cicero roman with the books also helping letters the sheets show up to 10 times (f & v æ N q h)
and up to 20 (adds l p b , d ſ s), plus a control at 3, each through the SAME pipeline the shipped fonts went
through on Dec 9 (work/filter_dec08: run.py + rollout.py), so every impression must pass the letter checks:
  1. average.py (mean) over the shipped source list (work/cic_roman_sources.txt: sheets + vetted book packs),
     dumping the registered stacks
  2. letter-definition structure check + shape check on every impression (Glyph Review/letterdefs imp_check,
     run.py drops): failures are left out; a letter keeps at least max(3, half) of its impressions
  3. shape (SDF) average of the kept impressions
  4. rollout.py swap: changed glyphs go into a copy of the shipped font (advances kept; Dec 3 hand fixes, plate
     letters and holds untouched; a glyph that fails its letter definition where the shipped one passes is
     guarded out), then the Dec 9 fixups
Only step 1's RARE differs between the runs (a copy of the working-tree average.py with RARE from the env).
Writes only work/_rich_test/ and proofs/rich_test/. Log: work/_rich_test/rich_test.log; summary.json.
"""
import os, sys, json, time, shutil, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T = os.path.join(ROOT, "work", "_rich_test")
TS = os.path.join(T, "scripts")
FD = os.path.join(ROOT, "work", "filter_dec08")
PY = [sys.executable, "-I", "-X", "utf8"]
LOG = os.path.join(T, "rich_test.log")
FACE = "cic_roman"
LEVELS = [3, 10, 20]       # 3 = today's rule (control)


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")


def run(args, env=None, out=None):
    r = subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT, env=env)
    if out:
        open(out, "w", encoding="utf-8").write(r.stdout + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(f"{os.path.basename(args[0])} failed: {r.stdout[-400:]} {r.stderr[-1200:]}")
    return r.stdout


def setup():
    """A copy of the WORKING-TREE scripts (average.py's SDF + drop list are uncommitted, and they built the
    shipped fonts), with RARE readable from the env."""
    shutil.rmtree(TS, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, "scripts"), TS, ignore=shutil.ignore_patterns("__pycache__"))
    p = os.path.join(TS, "average.py"); s = open(p, encoding="utf-8").read()
    assert s.count("    RARE = 3\n") == 1 and "CASLON_DROP_IDS" in s and "sdf_mean" in s, "average.py is not the Dec 9 version"
    open(p, "w", encoding="utf-8").write(s.replace("    RARE = 3\n", '    RARE = int(os.environ.get("GARAMONT_RARE", "3"))   # rich_test.py\n'))
    log("working-tree scripts copied, RARE from env:", TS)


def avg(here, n, variant):
    """run.py avg, with the copied average.py and RARE = n."""
    import run as R
    C = R.cfg(FACE)
    env = dict(os.environ, GARAMONT_SHEET_DROP=",".join(C.get("sheet_drop", [])), GARAMONT_RARE=str(n),
               GARAMONT_COMBINE="sdf" if variant.startswith("sdf") else "mean")
    if variant == "mean":
        env["CASLON_DUMP_STACK"] = os.path.join(here, FACE, "stacks")
    if variant.endswith("_f"):
        env["CASLON_DROP_IDS"] = os.path.join(here, FACE, "drops.json")
    run([os.path.join(TS, "average.py"), os.path.join(here, FACE, f"avg_{variant}"), "@work/cic_roman_sources.txt"],
        env, out=os.path.join(here, FACE, f"avg_{variant}.log"))


def level(n):
    here = os.path.join(T, f"R{n}")
    os.makedirs(os.path.join(here, FACE), exist_ok=True)
    for f in ("singles.json", "holds.json"):
        shutil.copy(os.path.join(FD, f), os.path.join(here, f))
    sys.path.insert(0, FD)
    import run as R, rollout as RO
    R.HERE = RO.HERE = here
    RO.CAND = os.path.join(here, "fonts")
    if not os.path.exists(os.path.join(here, FACE, "avg_mean", "glyphs.json")):
        log(f"R{n}: average (mean, stacks dumped)"); avg(here, n, "mean")
    if not os.path.exists(os.path.join(here, FACE, "drops.json")):
        log(f"R{n}: letter checks on every impression"); R.drops(FACE)
    if not os.path.exists(os.path.join(here, FACE, "avg_sdf_f", "glyphs.json")):
        log(f"R{n}: shape average of the impressions that passed"); avg(here, n, "sdf_f")
    log(f"R{n}: build from these averages")
    build(here, RO)
    return here


def build(here, RO):
    """rollout.py swap's template step (Dec 3 hand fixes and plate letters kept as they are), then the whole
    font is built from it. Not transplanted into the shipped font: the shipped font already holds the Dec 9
    versions, so swap would hold back exactly the letters under test. All three runs are built the same way."""
    import numpy as np  # noqa: F401
    from run import cfg
    src_tpl = os.path.join(RO.GF, FACE, "tpl")
    fixed = {RO.gid(RO.NAMES.get(k.split("|")[1], k.split("|")[1])) for k in
             json.load(open(os.path.join(RO.GF, "fix_log.json"), encoding="utf-8")) if k.startswith(FACE + "|")}
    new_avg = os.path.join(here, FACE, "avg_sdf_f")
    NG = json.load(open(os.path.join(new_avg, "glyphs.json"), encoding="utf-8"))["glyphs"]
    tpl = os.path.join(here, FACE, "tpl")
    shutil.rmtree(tpl, ignore_errors=True); shutil.copytree(src_tpl, tpl)
    G = json.load(open(os.path.join(tpl, "glyphs.json"), encoding="utf-8"))
    for g, e in NG.items():
        if g in fixed or g not in G["glyphs"] or G["glyphs"][g].get("plate") or not os.path.exists(os.path.join(tpl, f"avg_{g}.png")):
            continue
        for pre in ("avg", "inst", "std"):
            p = os.path.join(new_avg, f"{pre}_{g}.png")
            if os.path.exists(p):
                shutil.copy(p, os.path.join(tpl, f"{pre}_{g}.png"))
        G["glyphs"][g].update(sdf_drops_dec09=dict(n=e["n"], target_area_kept=e["target_area"]))
    json.dump(G, open(os.path.join(tpl, "glyphs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    C = cfg(FACE)
    common = [f"--family={C['family']}", f"--style={C['style']}"] + \
             ([f"--extra={C['extra']}"] if C.get("extra") and os.path.exists(os.path.join(ROOT, C["extra"], "metrics.json")) else [])
    pitch = str(json.load(open(os.path.join(ROOT, "work", "cic_roman_result_v6.json"), encoding="utf-8"))["pitch_px"])
    os.makedirs(os.path.join(here, "fonts"), exist_ok=True)
    for v, sfx in (("clean", ""), ("impression", "Impression")):
        run(["scripts/build.py", tpl, v, pitch, os.path.join(here, "fonts", f"Garamont1592Cicero{sfx}-Roman.otf")] + common)


def main():
    log("start")
    setup()
    os.makedirs(os.path.join(ROOT, "proofs", "rich_test"), exist_ok=True)
    pitch = str(json.load(open(os.path.join(ROOT, "work", "cic_roman_result_v6.json"), encoding="utf-8"))["pitch_px"])
    al = ["work/cic_roman_al_p0", "work/cic_roman_al_p1"]
    summary, fid = {}, {}
    for n in LEVELS:
        here = level(n)
        dr = json.load(open(os.path.join(here, FACE, "drops_report.json"), encoding="utf-8"))
        font = os.path.join(here, "fonts", "Garamont1592Cicero-Roman.otf")
        fj = os.path.join(here, "fid.json")
        run([os.path.join(TS, "fidelity.py"), font, pitch] + al + [f"--json={fj}"])
        fid[n] = json.load(open(fj, encoding="utf-8"))
        # the rollout guard as a report: glyphs that fail their letter definition in this build
        import proof_rollout as PR
        from fontTools.ttLib import TTFont
        defs = json.load(open(os.path.join(PR.LD, "defs.json"), encoding="utf-8"))
        F = TTFont(font)
        fails = [g for g in F.getGlyphOrder() if g not in (".notdef", "space") and PR.fails(F, g, "roman", defs)]
        summary[f"R{n}"] = dict(fails_letter_definition=fails,
                                impressions_n_dropped={k: [v["n"], len(v["dropped"])] for k, v in dr.items()})
        log(f"R{n} built; glyphs failing their letter definition:", fails)
    ctrl = os.path.join(T, "R3", "fonts", "Garamont1592Cicero-Roman.otf")
    for n in LEVELS[1:]:
        out = os.path.join("proofs", "rich_test", f"cic_roman_R{n}.png")
        run([os.path.join(TS, "proof_v6_grid.py"), ctrl, os.path.join(T, f"R{n}", "fonts", "Garamont1592Cicero-Roman.otf"), out,
             f"--title=Cicero roman: today's rule (top) vs books also helping letters the sheets show <= {n} times"])
        summary[f"R{n}"]["proof"] = out
        summary[f"R{n}"]["iou_vs_sheet_changed"] = {c: [fid[3][c][0], fid[n][c][0], fid[n][c][1]] for c in fid[n]
                                                     if c in fid[3] and abs(fid[n][c][0] - fid[3][c][0]) >= 0.01}
        log(f"R{n} vs control, IoU against the sheet impressions [control, test, n]:",
            json.dumps(summary[f"R{n}"]["iou_vs_sheet_changed"], ensure_ascii=False))
    json.dump(summary, open(os.path.join(T, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("finished")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e}")
        raise
