"""Windows/Word metadata for fonts built before build.py set it (Nov 5 2026).

Usage: python -I fix_win_meta.py <font.otf> ...     (rewrites each file in place)

- OS/2 ulCodePageRange1 = Latin-1: with no code-page bits Word treats a font as unable
  to set Western text and substitutes Arial, even for the TrueType copies.
- fsType 0 (installable), OS/2 version 4 (fsSelection bit 7 needs it).
- head.macStyle marks the italic.
- Name ID 2 Regular/Italic so Windows links roman and italic as one family (Ctrl+I);
  the typographic names (16/17) keep "Roman".
Outlines, metrics and features are untouched.
"""
import sys
from fontTools.ttLib import TTFont


def fix(p):
    f = TTFont(p)
    o = f["OS/2"]
    italic = bool(o.fsSelection & 0x01)
    o.ulCodePageRange1, o.ulCodePageRange2 = 0x1, 0
    o.fsType = 0
    if o.version < 4:
        o.version = 4
    f["head"].macStyle = 0x02 if italic else 0x00
    n = f["name"]
    fam, sub = n.getDebugName(1), n.getDebugName(2)
    n.setName(fam, 16, 3, 1, 0x409); n.setName(sub, 17, 3, 1, 0x409)
    if sub == "Roman":
        n.setName("Regular", 2, 3, 1, 0x409)
        if n.getName(2, 1, 0, 0) is not None:
            n.setName("Regular", 2, 1, 0, 0)
    f.save(p)
    print(p, "italic" if italic else "roman", fam, "/", n.getDebugName(2))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        fix(p)
