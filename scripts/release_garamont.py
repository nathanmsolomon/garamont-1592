"""Release step for Garamont 1592 (Caslon's release_names.py is the model).

  python -I -X utf8 scripts/release_garamont.py stamp <outdir>   stamped copies of fonts/*.otf and fonts/ttf/*.ttf
  python -I -X utf8 scripts/release_garamont.py check <outdir>   the copies against fonts/: outlines, metrics, shaping
  python -I -X utf8 scripts/release_garamont.py coverage         fonts/COVERAGE.md
  python -I -X utf8 scripts/release_garamont.py zip <distdir>    the two release zips from fonts/

Only names, version, licence and the header flags change; outlines, spacing and features do not.
"""
import glob, os, sys, zipfile
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "0.100"
URL = "https://github.com/nathanmsolomon/garamont-1592"
COPYRIGHT = f'Copyright (c) 2026, Nathan Solomon ({URL}), with Reserved Font Name "Garamont 1592".'
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
DESC = ("Reconstructed from the Egenolff-Berner specimens of 1592 and 1622 (UB Frankfurt am Main). Romans by Claude "
        "Garamont, italics by Robert Granjon, as the founders labelled them. Letters the specimens lack come from books "
        "in the same type, single impressions on matrix plates, or stand-ins; see fonts/COVERAGE.md in the repository. "
        "1000 units = the measured body.")


def fonts():
    return sorted(glob.glob(os.path.join(ROOT, "fonts", "*.otf"))) + sorted(glob.glob(os.path.join(ROOT, "fonts", "ttf", "*.ttf")))


def rel(f):
    return os.path.relpath(f, os.path.join(ROOT, "fonts"))


def stamp(out):
    for fp in fonts():
        f = TTFont(fp, recalcTimestamp=False)
        name = f["name"]
        fam, style = name.getDebugName(16) or name.getDebugName(1), name.getDebugName(2)
        # Windows cuts legacy family names at 31 characters; the full name stays in nameID 16
        short = fam if len(fam) <= 31 else fam.replace(" Impression", " Imp")
        assert len(short) <= 31, short
        for nid, s in {0: COPYRIGHT, 1: short, 16: fam, 17: style, 3: f"{VERSION};{fam.replace(' ', '')}-{style}",
                       5: f"Version {VERSION}", 10: DESC, 11: URL, 13: LICENSE, 14: "https://openfontlicense.org"}.items():
            name.setName(s, nid, 3, 1, 0x409)
            name.setName(s, nid, 1, 0, 0)
        f["head"].fontRevision = float(VERSION)
        if "CFF " in f:
            f["CFF "].cff.fontNames = [name.getDebugName(6)]
        o = f["OS/2"]
        f["head"].macStyle = 2 if o.fsSelection & 1 else 0
        o.version = max(o.version, 4)
        o.ulCodePageRange1 |= 1
        o.fsType = 0
        dst = os.path.join(out, rel(fp))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        f.save(dst)
    print(len(fonts()), "fonts stamped, version", VERSION)


def outlines(f):
    gs, r = f.getGlyphSet(), {}
    for g in f.getGlyphOrder():
        p = RecordingPen()
        gs[g].draw(p)
        r[g] = p.value
    return r


def shaped(fp, texts, feats):
    import uharfbuzz as hb
    font = hb.Font(hb.Face(hb.Blob.from_file_path(fp)))
    r = []
    for t in texts:
        b = hb.Buffer()
        b.add_str(t)
        b.guess_segment_properties()
        hb.shape(font, b, feats)
        r.append([(i.codepoint, i.cluster, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)])
    return r


def check(out):
    bad = 0
    for fp in fonts():
        new = os.path.join(out, rel(fp))
        a, b = TTFont(fp), TTFont(new)
        chars = [chr(c) for c in sorted(a.getBestCmap())]
        texts = [x + y for x in chars for y in chars] + ["Quouſque tandem abutere Catilina patientia noſtra", "affictus officina ſſi ct ſt fi fl"]
        same = {"order": a.getGlyphOrder() == b.getGlyphOrder(), "cmap": a.getBestCmap() == b.getBestCmap(),
                "outlines": outlines(a) == outlines(b), "hmtx": a["hmtx"].metrics == b["hmtx"].metrics,
                "vertical": all(getattr(a["hhea"], k) == getattr(b["hhea"], k) for k in ("ascent", "descent", "lineGap"))
                            and all(getattr(a["OS/2"], k) == getattr(b["OS/2"], k) for k in ("sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent", "usWinDescent")),
                "shaping": all(shaped(fp, texts, ft) == shaped(new, texts, ft) for ft in ({}, {"hist": True, "hlig": True, "swsh": True})),
                "names": all(b["name"].getDebugName(i) for i in (0, 5, 11, 13, 14)) and b["OS/2"].fsType == 0}
        fails = [k for k, v in same.items() if not v]
        bad += bool(fails)
        print("FAIL " + ",".join(fails) if fails else "ok  ", rel(fp), len(texts), "strings,", b["name"].getDebugName(1))
    raise SystemExit(bad)


def coverage():
    L = ["# Coverage of Garamont 1592, version " + VERSION, "",
         "Written by `scripts/release_garamont.py coverage` from the fonts. The Impression version of each font has the same characters.", "",
         "| Font | Characters |", "|---|---|"]
    for fp in fonts():
        if fp.endswith(".otf") and "Impression" not in fp:
            f = TTFont(fp)
            L.append(f"| {f['name'].getDebugName(4)} | {''.join(chr(c) for c in sorted(f.getBestCmap()) if c > 32)} |")
    L += ["", open(os.path.join(ROOT, "release", "STANDINS.md"), encoding="utf-8").read().strip(), ""]
    open(os.path.join(ROOT, "fonts", "COVERAGE.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))


def zips(dist):
    os.makedirs(dist, exist_ok=True)
    texts = [os.path.join(ROOT, p) for p in ("release/INSTALL.txt", "OFL.txt", "fonts/COVERAGE.md")]
    for kind, ext in (("OpenType", ".otf"), ("TrueType", ".ttf")):
        root = f"Garamont1592-{VERSION}-{kind}"
        fs = [f for f in fonts() if f.endswith(ext)]
        assert len(fs) == 16
        with zipfile.ZipFile(os.path.join(dist, root + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for f in fs + texts:
                z.write(f, f"{root}/{os.path.basename(f)}")
        print(root + ".zip", len(fs), "fonts")


cmd, *arg = sys.argv[1:]
{"stamp": stamp, "check": check, "coverage": coverage, "zip": zips}[cmd](*arg)
