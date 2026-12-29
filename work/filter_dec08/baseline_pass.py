"""Dec 9 2026: put floating letters back on the baseline, in every Garamont font.

Many glyphs sit 13-110 units above the baseline because the impressions they were averaged from were
registered to a misjudged line. Every letter here is one that stands on the line by design (no descender), so:
  - a letter whose bottom is FLAT (a serif: the lowest 2% of its height is wider than 18% of its width) goes to
    the face's flat level: the median bottom of i, l, n, m (whichever of them do not float);
  - a ROUND or POINTED bottom goes to the face's o level (overshoot), or -2 if o floats.
Only glyphs more than 12 units above their target move; descenders, punctuation, figures and plate letters are not
touched. Shapes and widths are unchanged: a vertical move only.

Shifts are measured on the CLEAN font and the same shift is applied to its Impression twin (same impressions,
same registration error; the Impression outlines are too ragged to measure).

  python -I -X utf8 baseline_pass.py <clean font.otf> ... -> fonts/_baseline_candidate/ (clean + Impression) + report
"""
import json, os, sys
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "fonts", "_baseline_candidate")
SKIP = {"hyphen", "quoteright", "quoteleft", "asterisk", "colon", "semicolon", "period", "comma", "exclam",
        "quotesingle", "quotedbl", "parenleft", "parenright", "question", "bracketleft", "bracketright", "slash",
        "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "space", ".notdef"}
FLOAT = 12


def mask(font, g, sc=0.5):
    gs = font.getGlyphSet(); pen = DecomposingRecordingPen(gs); gs[g].draw(pen)
    W, H, ox, oy = 1500, 1000, 500, 1200
    m = np.zeros((H, W), bool); pts, last = [], None
    for op, a in pen.value:
        if op == "moveTo": pts = [a[0]]; last = a[0]
        elif op == "lineTo": pts.append(a[0]); last = a[0]
        elif op == "curveTo":
            p0 = np.array(last); p1, p2, p3 = map(np.array, a)
            for t in np.linspace(0, 1, 10)[1:]:
                pts.append(tuple((1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t**2*p2 + t**3*p3))
            last = a[-1]
        elif op in ("closePath", "endPath"):
            if len(pts) > 2:
                i = Image.new("1", (W, H), 0)
                ImageDraw.Draw(i).polygon([((x + ox) * sc, (oy - y) * sc) for x, y in pts], fill=1); m ^= np.array(i)
            pts = []
    return m


def is_flat(font, g):
    m = mask(font, g)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return False
    h = ys.max() - ys.min() + 1; w = xs.max() - xs.min() + 1
    band = m[ys.max() - max(1, int(0.02 * h)):ys.max() + 1]
    cols = np.nonzero(band.any(0))[0]
    return (cols.max() - cols.min() + 1) > 0.18 * w if len(cols) else False


def ymin(font, g):
    bp = BoundsPen(font.getGlyphSet()); font.getGlyphSet()[g].draw(bp)
    return bp.bounds[1] if bp.bounds else None


def plate_glyphs(font_path):
    """glyph names that are plate letters in the face's template (left alone)."""
    name = os.path.basename(font_path)
    size = {"Cicero": "cic", "S.Augustin": "sa", "Garamond": "ga", "Parangon": "par"}
    sz = next(v for k, v in size.items() if k in name)
    st = "italic" if "Italic" in name else "roman"
    p = os.path.join(ROOT, "work", "glyphfix_dec03", f"{sz}_{st}", "tpl", "glyphs.json")
    if not os.path.exists(p):
        return set()
    G = json.load(open(p, encoding="utf-8"))["glyphs"]
    cm = TTFont(font_path).getBestCmap()
    out = set()
    for gid, e in G.items():
        if e.get("plate") and len(e["ch"]) == 1 and ord(e["ch"]) in cm:
            out.add(cm[ord(e["ch"])])
    return out


def run(path):
    f = TTFont(path)
    order = [g for g in f.getGlyphOrder() if g not in SKIP]
    y = {g: ymin(f, g) for g in order}
    refs = [y[g] for g in ("i", "l", "n", "m") if g in y and y[g] is not None and abs(y[g]) <= FLOAT]
    flat = float(np.median(refs)) if refs else 0.0
    round_ = y["o"] if "o" in y and y["o"] is not None and -25 <= y["o"] <= 5 else -2.0
    plates = plate_glyphs(path)
    moves = {}
    for g in order:
        if y[g] is None or y[g] < -40 or g in plates:      # descenders and plate letters: leave
            continue
        target = flat if is_flat(f, g) else round_
        if y[g] > FLOAT and y[g] - target > FLOAT:
            moves[g] = (round(y[g]), round(target), "flat" if target == flat else "round")
    os.makedirs(OUT, exist_ok=True)
    imp = os.path.join(os.path.dirname(path), os.path.basename(path).replace("-", "Impression-", 1))
    for fp in (path, imp):
        if not os.path.exists(fp):
            continue
        ff = TTFont(fp); gs = ff.getGlyphSet(); cs = ff["CFF "].cff[0].CharStrings
        for g, (y0, t, _) in moves.items():
            if g not in gs:
                continue
            adv = ff["hmtx"][g][0]
            pen = T2CharStringPen(adv, gs); gs[g].draw(TransformPen(pen, (1, 0, 0, 1, 0, t - y0)))
            cs[g] = pen.getCharString(private=cs[g].private, globalSubrs=cs[g].globalSubrs)
        ff.save(os.path.join(OUT, os.path.basename(fp)))
    return dict(flat_level=round(flat), round_level=round(round_), moved={g: dict(was=a, now=b, kind=k) for g, (a, b, k) in moves.items()},
                plates_left=sorted(plates))


if __name__ == "__main__":
    rep = {}
    for p in sys.argv[1:]:
        r = run(p); rep[os.path.basename(p)] = r
        print(os.path.basename(p), "flat", r["flat_level"], "round", r["round_level"], "|",
              ", ".join(f"{g} {v['was']}->{v['now']}" for g, v in r["moved"].items()))
    rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "baseline_report.json")
    old = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else {}
    old.update(rep); json.dump(old, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
