r"""Dec 15 2026: swash sorts from the Vervliet matrix plates of the
cuttings that match our italics, built with add_plate_letters.py's machinery (weight matched to the face, italic
sheared upright by the face slant).

  par_italic <- 298b (Granjon Paragon Italic, MA 15): swash A B C D E G H J M N P R V Z + swash-tailed e m.
                The sheet's own A.sw and M.sw (measured from Berner 1592) are kept; its N.sw (one impression cut with
                a full stop and part of an e, Dec 3 review) is REPLACED by the plate's. The plate's swash T is
                already the font's T (Dec 11).
  cic_italic <- 270a (Granjon Pica Italic A): swash A (the plate's only swash).
No other matched plate shows a swash: 282a (S. Augustin italic, 'couche') and 250a (Garamond italic) have none, and
Garamont's romans were never cut with swashes.

Spacing: one plate impression measures nothing, so a swash capital gets the median sidebearings of the face's
sheet-measured swashes (Parangon A.sw/M.sw, Cicero M.sw; tight, the flourishes fill the side); e.sw / m.sw take
the plain e / m sidebearings.
Builds into work/swash_dec15/build (PLATE_OUT); swash_transplant.py then grafts them into copies of the installed fonts.
"""
import os, sys, json
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
os.environ["PLATE_OUT"] = "work/swash_dec15/build"
os.makedirs(os.path.join(ROOT, "work/swash_dec15/build"), exist_ok=True)
import add_plate_letters as A  # noqa: E402

A.OUT_DIR = "work/swash_dec15/build"
A.FACES = {
    "par_italic": ("v298b_par_italic", "work/par_italic_result.json", "configs/par_italic.json",
                   ["A.sw", "B.sw", "C.sw", "D.sw", "E.sw", "G.sw", "H.sw", "J.sw", "M.sw",
                    "P.sw", "R.sw", "V.sw", "Z.sw", "e.sw", "m.sw"]),
    "cic_italic": ("v270a_cic_italic", "work/cic_italic_result_v6.json", "configs/v6/cic_italic.json", ["A.sw"]),
}
A.REPLACE = {"par_italic": ["N.sw"], "cic_italic": []}

_orig = A.borrowed


def borrowed(ch, pitch, own, skip_own=False, refs=None):
    if not ch.endswith(".sw"):
        return _orig(ch, pitch, own, skip_own, refs)
    base = ch[0]
    if base.islower():
        m = own.get(base)
        return (m["lsb"], m["rsb"], f"plain {base} of this face") if m else None
    sw = [v for k, v in own.items() if k.endswith(".sw") and k != ch and k not in A.REPLACE.get("par_italic", [])
          and "Vervliet" not in str(v.get("source", ""))]
    if sw:
        l_ = float(np.median([v["lsb"] for v in sw])); r_ = float(np.median([v["rsb"] for v in sw]))
        return l_, r_, "median of this face's sheet-measured swashes"
    return _orig(base, pitch, own, False, refs)


A.borrowed = borrowed

if __name__ == "__main__":
    os.chdir(ROOT)
    A.main()
