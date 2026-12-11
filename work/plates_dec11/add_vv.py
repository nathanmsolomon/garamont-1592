"""W and w set as VV and vv (Dec 11 2026, user: "Yes, use VV and vv").

Garamont's founts had no W or w; printers set two V's (or v's) side by side. In every installed Garamont font that has
no W (or w), a glyph is added that is exactly two copies of the face's own V (v): the second one starts at the first's
advance, and the advance is twice V's, as two sorts set together would print. Letters the font already has are kept.
Writes the fonts in place: back them up first.
"""
import glob
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def add_double(f, ch, src):
    cm = f.getBestCmap()
    if ord(ch) in cm or ord(src) not in cm:
        return None
    gs = f.getGlyphSet(); sg = cm[ord(src)]
    adv = f["hmtx"][sg][0]
    cff = f["CFF "].cff; td = cff.topDictIndex[0]; cs = td.CharStrings
    order = f.getGlyphOrder()[:]
    name = ch if ch not in order else ch + ".vv"
    pen = T2CharStringPen(2 * adv, gs)
    gs[sg].draw(pen)
    gs[sg].draw(TransformPen(pen, (1, 0, 0, 1, adv, 0)))
    proto = cs[order[1]]
    c = pen.getCharString(private=proto.private, globalSubrs=proto.globalSubrs)
    td.charset.append(name)
    cs.charStringsIndex.append(c)
    cs.charStrings[name] = len(cs.charStringsIndex) - 1
    order.append(name)
    f.setGlyphOrder(order)
    bp = BoundsPen(gs); gs[sg].draw(bp)
    f["hmtx"].metrics[name] = (2 * adv, int(round(bp.bounds[0])) if bp.bounds else 0)
    for t in f["cmap"].tables:
        if t.isUnicode():
            t.cmap[ord(ch)] = name
    return f"{ch}={src}{src}"


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "fonts", "Garamont1592*.otf")))
    for p in paths:
        f = TTFont(p)
        done = [r for r in (add_double(f, "W", "V"), add_double(f, "w", "v")) if r]
        if done:
            if "post" in f and hasattr(f["post"], "extraNames"):
                f["post"].formatType = 3.0
            f.save(p)
        print(os.path.basename(p), done or "nothing to add")
