"""List MDZ (Bayerische Staatsbibliothek, digitale-sammlungen.de) Latin prints of Frankfurt
am Main, 1555-1625: the Egenolff-Berner foundry's city and years, as for UB Frankfurt.

Usage: python -I mdz_candidates.py [--out work/mdz_candidates.json]

Uses the site's own JSON search (found Nov 5 2026 from the search page's requests):
  /api/search?query=*&handler=simple-all&startPage=N&pageSize=100&filter=...
  /api/search/facet?...&field=place_publ_facet&contains=ranc   (a bare JSON list)
  filters: date_facet:[1555 TO 1625], language_bib:"la", place_publ_facet:"<value>"
The place field holds both the imprint's spelling (Francofurti, Francofvrdi, ...) and a
normalised form (Frankfurt, Main / Frankfurt (Oder)). Every Frankfurt spelling is queried;
a book is dropped if any of its places names the Oder (Frankfurt an der Oder had a
university press that printed Latin too), and marked main=True when one names the Main.
Writes {bsb id: {year, title, authors, places, main, shelf}} ranked main-first, then by year.
Images: https://api.digitale-sammlungen.de/iiif/presentation/v2/<id>/manifest
"""
import sys, json, re, time, urllib.parse, urllib.request

API = "https://www.digitale-sammlungen.de/api"
BASE_F = ["date_facet:[1555 TO 1625]", 'language_bib:"la"']
ODER = re.compile(r"oder|viadr|ad\s*od", re.I)
MAIN = re.compile(r"main|moen|mœn|moem|mœn", re.I)


def get(path, params):
    q = urllib.parse.urlencode(params, doseq=True)
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{API}/{path}?{q}", headers={"User-Agent": "garamont-research"}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(5 * (t + 1))
    raise SystemExit(f"failed {path}: {err}")


def places():
    out = {}
    for frag in ("ranc", "rankf"):
        off = 0
        while True:
            c = get("search/facet", dict(query="*", handler="simple-all", field="place_publ_facet", contains=frag,
                                         offset=off, count=10, filter=BASE_F))
            for x in c:
                out[x["value"]] = x["count"]
            if len(c) < 10:
                break
            off += 10
    # Frankfurt spellings only (the "ranc" fragment also finds France, Francia, ...)
    return {p: n for p, n in out.items() if re.search(r"fr[ao]nc?[ko]?[fv]|frankf", p, re.I) and not ODER.search(p)}


def main():
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "work/mdz_candidates.json"
    P = places()
    print(len(P), "Frankfurt place spellings,", sum(P.values()), "hits (with overlap)")
    docs = {}
    for p in sorted(P, key=lambda p: -P[p]):
        page = 0
        while True:
            r = get("search", dict(query="*", handler="simple-all", startPage=page, pageSize=100,
                                   filter=BASE_F + [f'place_publ_facet:"{p}"']))
            for d in r.get("docs", []):
                docs[d["id"]] = d
            if (page + 1) * 100 >= r.get("numTotal", 0):
                break
            page += 1
    keep = {}
    for i, d in docs.items():
        pl = d.get("publicationPlaces") or []
        if any(ODER.search(x) for x in pl) or d.get("manufacturingType") != "print" or "book" not in (d.get("mediaTypes") or []):
            continue
        y = re.search(r"1[5-6]\d\d", str(d.get("publicationDate", "")))
        if not y or not (1555 <= int(y.group()) <= 1625):
            continue
        keep[i] = dict(year=int(y.group()), title=re.sub(r"</?em>", "", d.get("title", ""))[:200],
                       authors=d.get("authors", []), places=pl, main=any(MAIN.search(x) for x in pl),
                       shelf=(d.get("shelfNos") or [""])[0])
    ranked = dict(sorted(keep.items(), key=lambda kv: (not kv[1]["main"], kv[1]["year"], kv[0])))
    json.dump(ranked, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    nm = sum(v["main"] for v in ranked.values())
    print(f"{len(docs)} found, {len(ranked)} kept ({nm} name the Main, {len(ranked) - nm} only 'Francofurti' etc.) -> {out}")


if __name__ == "__main__":
    main()
