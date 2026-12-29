"""Make the .alt sorts typable: Stylistic Set 2 (ss02) and Stylistic Alternates (salt) turn &, m, n, t into them.

Usage: python -I -X utf8 scripts/add_alternates.py      edits fonts/*.otf in place; run before make_ttf.py. Safe to run twice.
"""
import glob, os
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in sorted(glob.glob(os.path.join(ROOT, "fonts", "*.otf"))):
    t = TTFont(p); m = {g[:-4]: g for g in t.getGlyphOrder() if g.endswith(".alt") and g[:-4] in t.getGlyphOrder()}
    g = t["GSUB"].table; FL = g.FeatureList
    if not m or any(r.FeatureTag == "ss02" for r in FL.FeatureRecord): continue
    st = ot.SingleSubst(); st.mapping = m
    lk = ot.Lookup(); lk.LookupType, lk.LookupFlag, lk.SubTable, lk.SubTableCount = 1, 0, [st], 1
    g.LookupList.Lookup.append(lk); g.LookupList.LookupCount += 1; li = g.LookupList.LookupCount - 1
    have = {r.FeatureTag: r for r in FL.FeatureRecord}; new = []
    for tag in ("salt", "ss02"):
        if tag in have:
            f = have[tag].Feature; f.LookupListIndex.append(li); f.LookupCount += 1; continue
        r = ot.FeatureRecord(); r.FeatureTag = tag; r.Feature = ot.Feature(); r.Feature.FeatureParams = None
        r.Feature.LookupListIndex, r.Feature.LookupCount = [li], 1; new.append(r)
    old = list(FL.FeatureRecord); recs = sorted(old + new, key=lambda r: r.FeatureTag); ix = {id(r): i for i, r in enumerate(recs)}
    for s in g.ScriptList.ScriptRecord:
        for ls in [s.Script.DefaultLangSys] + [l.LangSys for l in s.Script.LangSysRecord]:
            if ls: ls.FeatureIndex = sorted([ix[id(old[i])] for i in ls.FeatureIndex] + [ix[id(r)] for r in new]); ls.FeatureCount = len(ls.FeatureIndex)
    FL.FeatureRecord, FL.FeatureCount = recs, len(recs); t.save(p); print(os.path.basename(p), m)
