r"""Proof of the swashes (Dec 15 2026): for each italic with swashes, the swash glyphs beside their plain letters, then
Latin words set twice through HarfBuzz: without and with the swsh feature (what a layout program does).
Usage: python -I -X utf8 proof_swash.py <font dir> <out.png>
"""
import os, sys
import uharfbuzz as hb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen


class MplPen(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.v = []; self.c = []
    def _moveTo(self, p): self.v.append(p); self.c.append(Path.MOVETO)
    def _lineTo(self, p): self.v.append(p); self.c.append(Path.LINETO)
    def _curveToOne(self, a, b, p): self.v += [a, b, p]; self.c += [Path.CURVE4] * 3
    def _closePath(self): self.v.append(self.v[-1] if self.v else (0, 0)); self.c.append(Path.CLOSEPOLY)


FACES = [("Parangon", "Ecce Bonum Cicero Dominus Esto Gloria Hora Iesus Mundus Natura Pater Roma Verbum Zelus ante parte nomen"),
         ("Cicero", "Amor Arma Maria Mundus Anima"),
         ("S.Augustin", "Maria Mundus Memoria")]


def draw_run(ax, S, gs, names_xy, y, scale):
    for name, x in names_xy:
        pen = MplPen(gs); gs[name].draw(TransformPen(pen, (scale, 0, 0, scale, x, y)))
        if pen.v:
            ax.add_patch(PathPatch(Path(pen.v, pen.c), fc="black", ec="none"))


def shape(fp, text, feats):
    blob = hb.Blob.from_file_path(fp); face = hb.Face(blob); font = hb.Font(face)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, feats)
    return [(i.codepoint, p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def main():
    d, out = sys.argv[1], sys.argv[2]
    rows = []
    for face, words in FACES:
        fp = os.path.join(d, f"Garamont1592{face}-Italic.otf")
        if os.path.exists(fp):
            rows.append((face, fp, words))
    H = sum(3 + (len(w) // 45 + 1) * 2 for _, _, w in rows)
    fig = plt.figure(figsize=(22, 1.15 * H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 22000); ax.set_ylim(-1150 * H, 400)
    ax.axis("off"); y = 0
    for face, fp, words in rows:
        S = TTFont(fp); gs = S.getGlyphSet(); order = S.getGlyphOrder(); cm = S.getBestCmap()
        ax.text(0, y + 250, f"{face} italic: plain | swash", fontsize=14, color="#a00")
        y -= 1000; x = 0; items = []
        for g in order:
            if g.endswith(".swsh"):
                base = cm.get(ord(g[0]))
                for n in (base, g):
                    if n:
                        items.append((n, x)); x += S["hmtx"][n][0] * 0.8
                x += 500
        draw_run(ax, S, gs, [(n, x_) for n, x_ in items], y, 0.8)
        ax.axhline(y, color="#9cf", lw=0.5)
        # words, split into lines
        ws = words.split(); lines = []
        while ws:
            lines.append(" ".join(ws[:6])); ws = ws[6:]
        for feats, lab in (({}, "plain"), ({"swsh": True}, "swsh on")):
            for ln in lines:
                y -= 1100
                ax.text(0, y + 700, lab, fontsize=9, color="#888")
                x = 1200; items = []
                for gid, adv in shape(fp, ln, feats):
                    items.append((order[gid], x)); x += adv
                draw_run(ax, S, gs, items, y, 1.0)
        y -= 1500
    ax.set_ylim(y, 400)
    fig.set_size_inches(22, (400 - y) / 1000)
    fig.savefig(out, dpi=90); print(out)


if __name__ == "__main__":
    main()
