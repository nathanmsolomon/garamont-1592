r"""Coverage of each face against its realistic target set (configs/target_sets.json), Nov 25 2026.

Usage: python -I -X utf8 scripts/coverage_targets.py [--readme]
Prints a Markdown table: per face, how much of the REQUIRED set the font has, which required sorts are missing, which
of those it has only provisionally (one Vervliet plate impression, work/vervliet/plate_letters.json), and which
optional sorts it has. --readme also writes the table into README.md between the markers
<!-- targets --> and <!-- /targets -->.
"""
import os, sys, json
from fontTools.ttLib import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONT = {"cic_roman": "Cicero-Roman", "cic_italic": "Cicero-Italic", "sa_roman": "S.Augustin-Roman",
        "sa_italic": "S.Augustin-Italic", "ga_roman": "Garamond-Roman", "ga_italic": "Garamond-Italic",
        "par_roman": "Parangon-Roman", "par_italic": "Parangon-Italic"}
NAME = {"cic_roman": "Cicero roman", "cic_italic": "Cicero italic", "sa_roman": "S. Augustin roman",
        "sa_italic": "S. Augustin italic", "ga_roman": "Garamond roman", "ga_italic": "Garamond italic",
        "par_roman": "Parangon roman", "par_italic": "Parangon italic"}
ORDER = ["par_roman", "par_italic", "sa_roman", "sa_italic", "cic_roman", "cic_italic", "ga_roman", "ga_italic"]


def fmt(s):
    return " ".join(s) if s else "–"


def main():
    T = json.load(open(os.path.join(ROOT, "configs", "target_sets.json"), encoding="utf-8"))["faces"]
    pp = os.path.join(ROOT, "work", "vervliet", "plate_letters.json")
    plate = json.load(open(pp, encoding="utf-8")) if os.path.exists(pp) else {}
    rows = ["| Face | Required present | Missing (required) | Provisional (one plate impression) | Optional present | Basis |",
            "|---|---|---|---|---|---|"]
    for f in ORDER:
        t = T[f]
        cm = TTFont(os.path.join(ROOT, "fonts", f"Garamont1592{FONT[f]}.otf")).getBestCmap()
        has = lambda c: ord(c) in cm
        req = "".join(t["required"][k] for k in ("capitals", "lowercase", "figures", "punctuation")) + t["attested"]
        miss = [c for c in req if not has(c)]
        prov = sorted({c for c in (plate.get(f, {}).get("added", {}) or {}) if has(c)} |
                      {c for c in (plate.get(f, {}).get("replaced", "") or "") if has(c)}, key=req.find)
        opt = [c for c in t["optional"]["chars"] if has(c)]
        n = len(req) - len(miss)
        basis = "inferred" if t["evidence"].startswith("INFERRED") else ("cutting unresolved" if "unresolved" in t["evidence"] else "plate")
        rows.append(f"| {NAME[f]} | {n} of {len(req)} | {fmt(miss)} | {fmt(prov)} | {fmt(opt)} | {basis} |")
    table = "\n".join(rows)
    print(table)
    if "--readme" in sys.argv:
        rp = os.path.join(ROOT, "README.md"); s = open(rp, encoding="utf-8").read()
        a, b = s.index("<!-- targets -->"), s.index("<!-- /targets -->")
        s = s[:a] + "<!-- targets -->\n" + table + "\n" + s[b:]
        open(rp, "w", encoding="utf-8").write(s)
        print("README.md updated")


if __name__ == "__main__":
    main()
