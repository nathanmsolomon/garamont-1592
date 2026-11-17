r"""Re-harvest the three UB Frankfurt books from their existing OCR with the deeper line band
(ocr_harvest.py --below 0.45, the new default; Nov 13 2026). At 0.28 the band cut the g's
lower loop, and the averaged g came out broken or short. Same clean templates and fill lists
as reharvest_v7.py; all four faces, so every descender gets the full band.

Usage: python -I -X utf8 scripts/reharvest_v8.py <book: fl | eg | br>   (via resume_all.ps1)
Out: work/book_harvest_v8/<ufm id>_<face>/. Log: work/reharvest_v8_<book>.log (ends "finished").
"""
import os, sys, importlib.util

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
spec = importlib.util.spec_from_file_location("reharvest_v7", os.path.join(ROOT, "scripts", "reharvest_v7.py"))
r7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r7)
rv, ov = r7.rv, r7.ov
W = os.path.join(ROOT, "work")

BOOKS = {"fl": ("ufm_11104000", [("sa_roman", "sa_roman_avg3c", "roman", 0), ("sa_italic", "sa_italic_avg3c", "italic", 13.5)]),
         "eg": ("ufm_10800759", [("sa_roman", "sa_roman_avg3c", "roman", 0), ("sa_italic", "sa_italic_avg3c", "italic", 13.5)]),
         "br": ("ufm_260596", [("cic_roman", "cic_roman_avg3", "roman", 0), ("cic_italic", "cic_italic_avg3c", "italic", 13.5)])}


def main():
    b = sys.argv[1]
    book, faces = BOOKS[b]
    ov.HARVEST = {book: faces}
    ov.ROMAN_FILL, ov.ITAL_FILL = r7.ROMAN_FILL, r7.ITAL_FILL
    rv.OUT = os.path.join(W, "book_harvest_v8")
    rv.LOG = os.path.join(W, f"reharvest_v8_{b}.log")
    rv.status = lambda **kw: None
    rv.log("start", book, [f[0] for f in faces], "(band 0.45)")
    rv.phase2()
    rv.log("finished")


if __name__ == "__main__":
    main()
