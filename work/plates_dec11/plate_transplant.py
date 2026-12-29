"""Dec 11 2026: put the plate letters built by add_plate_letters.py (fonts/_plate_candidate) into copies of the
INSTALLED fonts (fonts/), so the installed glyphs (SDF rollout, baseline pass, hand fixes) are kept.
Each added letter: outline + advance from the candidate build, added as a new glyph with its cmap entry.
Letters the installed font already has are left alone. hmtx lsb = ink xMin.
Usage: python -I -X utf8 plate_transplant.py par_roman par_italic ga_italic  -> fonts/_plate_install/
"""
import json, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
NAME = {"par_roman": "Parangon{}-Roman", "par_italic": "Parangon{}-Italic", "ga_italic": "Garamond{}-Italic",
        "cic_italic": "Cicero{}-Italic", "sa_italic": "S.Augustin{}-Italic"}


def xmax_above(gs, g, steps=16):
    """Rightmost x of the outline at or above the baseline (curves flattened)."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    r = DecomposingRecordingPen(gs); gs[g].draw(r)
    pts, last = [], None
    for op, a in r.value:
        if op in ("moveTo", "lineTo"):
            pts.append(a[0]); last = a[0]
        elif op == "curveTo":
            p0 = last; p1, p2, p3 = a
            for i in range(1, steps + 1):
                t = i / steps
                pts.append(tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t ** 2 * p2[k] + t ** 3 * p3[k] for k in (0, 1)))
            last = p3
        elif op == "qCurveTo":
            pts.extend(a); last = a[-1]
    xs = [x for x, y in pts if y >= 0]
    return max(xs) if xs else None


def add(face):
    rep = json.load(open(os.path.join(ROOT, "work/vervliet/plate_letters.json"), encoding="utf-8"))[face]
    chars = list(rep["added"]) + [c for c in rep.get("replaced", "") if c not in rep["added"]]
    os.makedirs(os.path.join(ROOT, "fonts/_plate_install"), exist_ok=True)
    for sfx in ("", "Impression"):
        fn = f"Garamont1592{NAME[face].format(sfx)}.otf"
        S = TTFont(os.path.join(ROOT, "fonts", fn)); N = TTFont(os.path.join(ROOT, "fonts/_plate_candidate", fn))
        scm, ncm = S.getBestCmap(), N.getBestCmap(); ngs = N.getGlyphSet()
        cff = S["CFF "].cff; td = cff.topDictIndex[0]; cs = td.CharStrings
        order = S.getGlyphOrder()[:]; done = []
        for ch in chars:
            u = ord(ch)
            if u not in ncm or (u in scm and ch not in rep.get("replaced", "")):
                continue
            g = ncm[u]
            if u in scm:          # a broken installed glyph replaced by the plate letter (REPLACE in add_plate_letters)
                name = scm[u]
                adv = N["hmtx"][g][0]
                pen = T2CharStringPen(adv, ngs); ngs[g].draw(pen)
                proto = cs[name]
                cs[name] = pen.getCharString(private=proto.private, globalSubrs=proto.globalSubrs)
                bp = BoundsPen(ngs); ngs[g].draw(bp)
                S["hmtx"].metrics[name] = (adv, int(round(bp.bounds[0])))
                done.append(ch + "(replaced)")
                continue
            name = g if g not in order else g + ".plate"
            adv = N["hmtx"][g][0]
            if face.endswith("italic") and ch.isupper():
                # an italic capital's tail below the baseline (K) runs under the next letter: the advance is set
                # from the part above the baseline, keeping the right sidebearing the build gave the whole letter
                xa = xmax_above(ngs, g); bpa = BoundsPen(ngs); ngs[g].draw(bpa)
                if xa is not None and bpa.bounds[2] - xa > 0.05 * adv:
                    adv = int(round(adv - (bpa.bounds[2] - xa)))
            pen = T2CharStringPen(adv, ngs); ngs[g].draw(pen)
            proto = cs[order[1]]
            c = pen.getCharString(private=proto.private, globalSubrs=proto.globalSubrs)
            td.charset.append(name)
            cs.charStringsIndex.append(c)
            cs.charStrings[name] = len(cs.charStringsIndex) - 1
            order.append(name)
            bp = BoundsPen(ngs); ngs[g].draw(bp)
            S["hmtx"].metrics[name] = (adv, int(round(bp.bounds[0])) if bp.bounds else 0)
            for t in S["cmap"].tables:
                if t.isUnicode():
                    t.cmap[u] = name
            done.append(ch)
        S.setGlyphOrder(order)
        if "post" in S and hasattr(S["post"], "extraNames"):
            S["post"].formatType = 3.0
        out = os.path.join(ROOT, "fonts/_plate_install", fn)
        S.save(out)
        T = TTFont(out)
        print(fn, "added", "".join(done), "->", len(T.getGlyphOrder()), "glyphs")


if __name__ == "__main__":
    for f in sys.argv[1:]:
        add(f)
