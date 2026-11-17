"""Turn the v6 book harvest into supplementary source dirs for average.py / run_size.py.

Usage: python -I pack_book_v6.py <harvest face dir> <out dir> [--reject=<json>]

The harvest (Ligature OCR rerun_v6.py -> ocr_harvest.py) keeps one instances.json per
page, whose letters point into per-line dirs (key "dir"), each line with its own crop
frame. average.py and spacing.py want one dir per source with every letter's file
relative to it, so each page becomes <out>/<page>/instances.json:
  - file  = "<lineNNN>/<file>" (the crops stay where the harvest wrote them, read
            through a relative path, nothing is copied)
  - line  = the OCR line, so words on different lines never share a key
  - every y (y0, y1, crop, baseline) is moved down 1000 px per line, so baselines
    differ line to line; the line pitch average.py measures is then 1000 px and its
    neighbouring-line clip does nothing (the harvest's crops are already a band
    around the baseline)
  - otsu  = median of the page's line thresholds
  - a word set wholly in capitals (headings, letterspaced) gets one word number per
    letter, so spacing.py measures no pairs in it; its letters still feed the averages

--reject: letters judged wrong by eye (work/bk6/reject_<book face>.json), left out:
{"chars": {"<ch>": "reason"}, "files": {"<page>/<lineNNN>/<file>": "reason"}}
"chars" drops every book impression of that label (the sheet's own stay).
"""
import sys, os, json, glob
import numpy as np

STEP = 1000


def main():
    src, out = sys.argv[1], sys.argv[2]
    rj = next((a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--reject=")), None)
    R = json.load(open(rj, encoding="utf-8")) if rj and os.path.exists(rj) else {}
    REJ, RCH = R.get("files", {}), R.get("chars", {})
    os.makedirs(out, exist_ok=True)
    n_pages = n_inst = n_rej = 0
    for pj in sorted(glob.glob(os.path.join(src, "p*", "instances.json"))):
        pd = os.path.dirname(pj); page = os.path.basename(pd)
        I = json.load(open(pj, encoding="utf-8"))["instances"]
        if not I:
            continue
        ots = []
        for d in sorted({i["dir"] for i in I}):
            lj = os.path.join(pd, d, "instances.json")
            if os.path.exists(lj):
                ots.append(json.load(open(lj, encoding="utf-8"))["otsu"])
        rel = os.path.relpath(pd, os.path.join(out, page)).replace("\\", "/")
        words = {}
        for i in I:
            words.setdefault((i["ocr_line"], i["word"]), []).append(i["ch"])
        caps = {k for k, v in words.items() if len(v) >= 2 and all(c[:1].isupper() for c in v)}
        inst = []
        for i in I:
            key = f"{page}/{i['dir']}/{i['file']}"
            if key in REJ or i["ch"] in RCH:
                n_rej += 1; continue
            dy = STEP * i["ocr_line"]
            j = dict(i, file=f"{rel}/{i['dir']}/{i['file']}", line=i["ocr_line"],
                     y0=i["y0"] + dy, y1=i["y1"] + dy, baseline=i["baseline"] + dy,
                     crop=[i["crop"][0], i["crop"][1] + dy], src=key)
            if (i["ocr_line"], i["word"]) in caps:
                j["word"] = 1000 + 100 * i["word"] + i["pos"]
            inst.append(j)
        od = os.path.join(out, page)
        if not inst:
            if os.path.isdir(od):    # a page emptied by a later reject list: no stale letters
                json.dump(dict(instances=[], otsu=128.0, source=page), open(os.path.join(od, "instances.json"), "w", encoding="utf-8"))
            continue
        os.makedirs(od, exist_ok=True)
        json.dump(dict(instances=inst, otsu=float(np.median(ots)) if ots else 128.0, source=page),
                  open(os.path.join(od, "instances.json"), "w", encoding="utf-8"), ensure_ascii=False)
        n_pages += 1; n_inst += len(inst)
    print(f"{os.path.basename(os.path.normpath(src))}: {n_pages} pages, {n_inst} letters, {n_rej} rejected by eye")


if __name__ == "__main__":
    main()
