r"""Dec 15 2026: put the plate swashes (work/swash_dec15/build) into copies of the INSTALLED fonts (fonts/), and make
every swash in the italics reachable: GSUB features swsh (swashes), salt (stylistic alternates) and ss01 (Stylistic
Set 1, the one Word exposes under Font > Advanced), each substituting X -> X.swsh for every swash the font has.
Existing GSUB features (liga, hist, hlig, smcp, c2sc) are kept: the new lookups are appended.

Usage: python -I -X utf8 swash_transplant.py [--dy=Parangon:units]  -> fonts/_swash_candidate/
"""
import os, sys, copy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plates_dec11"))
from plate_transplant import xmax_above
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables import otTables as ot

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "fonts/_swash_candidate")
NEW = {"Parangon": ["A.swsh" if False else None, "B.swsh", "C.swsh", "D.swsh", "E.swsh", "G.swsh", "H.swsh", "J.swsh",
                    "N.swsh", "P.swsh", "R.swsh", "V.swsh", "Z.swsh", "e.swsh", "m.swsh"],
       "Cicero": ["A.swsh"]}
REPLACED = {"Parangon": {"N.swsh"}}
DY = {}   # face -> vertical shift in font units for the new plate swashes (baseline correction)
for a in sys.argv[1:]:
    if a.startswith("--dy="):
        k, v = a[5:].split(":"); DY[k] = int(v)


def add_glyphs(S, N, names, replaced, dy):
    ngs = N.getGlyphSet(); cff = S["CFF "].cff; td = cff.topDictIndex[0]; cs = td.CharStrings
    order = S.getGlyphOrder()[:]; done = []
    for name in names:
        if name is None or name not in ngs:
            continue
        adv = N["hmtx"][name][0]
        if name[0].isupper():
            # a tail below the baseline runs under the next letter: advance from the part above the baseline,
            # keeping the right sidebearing the build gave the whole letter (as plate_transplant.py, Dec 11)
            xa = xmax_above(ngs, name); bpa = BoundsPen(ngs); ngs[name].draw(bpa)
            if xa is not None and bpa.bounds[2] - xa > 0.05 * adv:
                adv = int(round(adv - (bpa.bounds[2] - xa)))
        pen = T2CharStringPen(adv, ngs)
        ngs[name].draw(TransformPen(pen, (1, 0, 0, 1, 0, dy)) if dy else pen)
        proto = cs[order[1]]
        c = pen.getCharString(private=proto.private, globalSubrs=proto.globalSubrs)
        if name in order:
            if name not in replaced:
                continue
            cs[name] = c
        else:
            td.charset.append(name); cs.charStringsIndex.append(c)
            cs.charStrings[name] = len(cs.charStringsIndex) - 1; order.append(name)
        bp = BoundsPen(ngs); ngs[name].draw(bp)
        S["hmtx"].metrics[name] = (adv, int(round(bp.bounds[0])) if bp.bounds else 0)
        done.append(name)
    S.setGlyphOrder(order)
    if "post" in S:
        S["post"].formatType = 3.0
    return done


def fix_lsb(S, name, like):
    """S. Augustin italic M.swsh (Dec 9, one sheet impression) starts 182 u left of its origin, so its curl runs
    into the word space before it: move the outline right so its ink starts where the plain M's does."""
    gs = S.getGlyphSet(); bp = BoundsPen(gs); gs[name].draw(bp); x0 = bp.bounds[0]
    target = S["hmtx"][like][1]; dx = int(round(target - x0))
    if dx <= 0:
        return
    adv = S["hmtx"][name][0] + dx
    cs = S["CFF "].cff.topDictIndex[0].CharStrings; proto = cs[name]
    pen = T2CharStringPen(adv, gs); gs[name].draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)))
    cs[name] = pen.getCharString(private=proto.private, globalSubrs=proto.globalSubrs)
    S["hmtx"].metrics[name] = (adv, target)
    print("  ", name, f"moved right {dx} u, advance {adv}")


def add_features(S):
    cmap = S.getBestCmap(); order = S.getGlyphOrder()
    pairs = []
    for g in sorted(order):
        if g.endswith(".swsh"):
            base = cmap.get(ord(g[0]))
            if base:
                pairs.append((base, g))
    if not pairs:
        return []
    # capitals: always; lowercase swash-tailed sorts (Parangon e m) are word-final: only before a non-letter
    caps = [(a, b) for a, b in pairs if b[0].isupper()]; low = [(a, b) for a, b in pairs if b[0].islower()]
    letters = sorted({g for u, g in cmap.items() if chr(u).isalpha()} |
                     {g for g in order if ("." in g or "_" in g) and g not in (".notdef", "period")})
    fea = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
    fea += "@LETTERS = [" + " ".join(letters) + "];\n"
    if low:
        fea += "lookup TERMINAL {\n" + "".join(f"  sub {a} by {b};\n" for a, b in low) + "} TERMINAL;\n"
    body = "".join(f"  sub {a} by {b};\n" for a, b in caps)
    if low:
        lo = "[" + " ".join(a for a, _ in low) + "]"
        body += f"  ignore sub {lo}' @LETTERS;\n  sub {lo}' lookup TERMINAL;\n"
    fea += "".join(f"feature {t} {{\n{body}}} {t};\n" for t in ("swsh", "salt", "ss01"))
    T = TTFont(); T.setGlyphOrder(S.getGlyphOrder())
    addOpenTypeFeaturesFromString(T, fea, tables=["GSUB"])
    g, n = S["GSUB"].table, T["GSUB"].table
    off = len(g.LookupList.Lookup)
    for lk in n.LookupList.Lookup:            # contextual lookups name other lookups by index: shift them too
        for st in lk.SubTable:
            for rec in getattr(st, "SubstLookupRecord", []) or []:
                rec.LookupListIndex += off
            for sets in (getattr(st, "ChainSubRuleSet", None) or []) + (getattr(st, "ChainSubClassSet", None) or []):
                for rule in (getattr(sets, "ChainSubRule", None) or getattr(sets, "ChainSubClassRule", None) or []):
                    for rec in rule.SubstLookupRecord:
                        rec.LookupListIndex += off
    g.LookupList.Lookup.extend(n.LookupList.Lookup); g.LookupList.LookupCount = len(g.LookupList.Lookup)
    old = list(g.FeatureList.FeatureRecord)
    new = []
    for fr in n.FeatureList.FeatureRecord:
        if any(o.FeatureTag == fr.FeatureTag for o in old) or any(x.FeatureTag == fr.FeatureTag for x in new):
            continue
        fr = copy.deepcopy(fr); fr.Feature.LookupListIndex = [i + off for i in fr.Feature.LookupListIndex]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex); new.append(fr)
    allf = old + new
    idx = sorted(range(len(allf)), key=lambda i: (allf[i].FeatureTag, i))
    remap = {o: k for k, o in enumerate(idx)}
    g.FeatureList.FeatureRecord = [allf[i] for i in idx]; g.FeatureList.FeatureCount = len(allf)
    newidx = [remap[len(old) + k] for k in range(len(new))]
    for sr in g.ScriptList.ScriptRecord:
        lss = ([sr.Script.DefaultLangSys] if sr.Script.DefaultLangSys else []) + [l.LangSys for l in sr.Script.LangSysRecord]
        for ls in lss:
            ls.FeatureIndex = sorted([remap[i] for i in ls.FeatureIndex] + newidx)
            ls.FeatureCount = len(ls.FeatureIndex)
    return [b for a, b in pairs]


def main():
    os.makedirs(OUT, exist_ok=True)
    for face in ("Parangon", "Cicero", "S.Augustin", "Garamond"):
        for sfx in ("", "Impression"):
            fn = f"Garamont1592{face}{sfx}-Italic.otf"
            S = TTFont(os.path.join(ROOT, "fonts", fn))
            done = []
            if face in NEW:
                N = TTFont(os.path.join(ROOT, "work/swash_dec15/build", fn))
                done = add_glyphs(S, N, NEW[face], REPLACED.get(face, set()), DY.get(face, 0))
            if face == "S.Augustin":
                fix_lsb(S, "M.swsh", "M")
            reach = add_features(S)
            if not done and not reach:
                print(fn, "no swashes"); continue
            out = os.path.join(OUT, fn); S.save(out)
            T = TTFont(out)
            print(fn, "added", done, "| swsh/salt/ss01:", reach, "|", len(T.getGlyphOrder()), "glyphs")


if __name__ == "__main__":
    main()
