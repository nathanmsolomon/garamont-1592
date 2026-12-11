"""Figures and punctuation from the same-body partner face (Dec 11 2026).

User: "for characters, like commas, etc ... swap in the characters that would have been used respectively, in the
fonts where none exist". A printer setting italic used the roman figures and points cast on the same body (and the
other way round for a point only one of the pair has). Each font's 1000 units are its measured metal body, and the
roman and italic of each size were measured on the same body (within 3 %), so the partner's outline and advance are
copied unchanged: clean from clean, Impression from Impression. Only characters the font lacks are added.
Writes the fonts in place: back them up first.
"""
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHARS = "0123456789,.;:!?()-’&"


def copy_into(dst_path, src_path):
    D = TTFont(dst_path); S = TTFont(src_path)
    dcm, scm = D.getBestCmap(), S.getBestCmap(); sgs = S.getGlyphSet()
    td = D["CFF "].cff.topDictIndex[0]; cs = td.CharStrings
    order = D.getGlyphOrder()[:]; proto = cs[order[1]]; done = []
    for ch in CHARS:
        u = ord(ch)
        if u in dcm or u not in scm:
            continue
        g = scm[u]; adv = S["hmtx"][g][0]
        name = g if g not in order else g + ".roman"
        pen = T2CharStringPen(adv, sgs); sgs[g].draw(pen)
        td.charset.append(name)
        cs.charStringsIndex.append(pen.getCharString(private=proto.private, globalSubrs=proto.globalSubrs))
        cs.charStrings[name] = len(cs.charStringsIndex) - 1
        order.append(name)
        bp = BoundsPen(sgs); sgs[g].draw(bp)
        D["hmtx"].metrics[name] = (adv, int(round(bp.bounds[0])) if bp.bounds else 0)
        for t in D["cmap"].tables:
            if t.isUnicode():
                t.cmap[u] = name
        done.append(ch)
    if done:
        D.setGlyphOrder(order)
        if "post" in D and hasattr(D["post"], "extraNames"):
            D["post"].formatType = 3.0
        D.save(dst_path)
    return "".join(done)


if __name__ == "__main__":
    sizes = sys.argv[1:] or ["Cicero", "S.Augustin", "Garamond", "Parangon"]
    for size in sizes:
        for sfx in ("", "Impression"):
            p = {st: os.path.join(ROOT, "fonts", f"Garamont1592{size}{sfx}-{st}.otf") for st in ("Roman", "Italic")}
            a = copy_into(p["Italic"], p["Roman"])
            b = copy_into(p["Roman"], p["Italic"])
            print(f"{size}{sfx}: italic gets [{a}] from the roman; roman gets [{b}] from the italic")
