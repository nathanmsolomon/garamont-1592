r"""Re-harvest book letters against sheet templates cleared of the sheet's mis-cuts (Nov 10 2026).

The v6 harvest aligned each book line against the size's own sheet templates and dropped
letters fitting below --min-ncc. Where the sheet template itself was a mis-cut (S. Augustin
roman "g" = "af", "ſt" = "ta"; Cicero italic "fi" = a word fragment ...), the book's real
letters failed the gate and only look-alike junk was kept. Here the size's templates are
the <face>_avg3c copies without those glyphs, so ocr_harvest.py --fill locates them with
another size's template (scaled), and every fill list uses the cleaned copies too.

Usage: python -I -X utf8 scripts/reharvest_v7.py <book: fl | eg | br>
  Restartable: finished pages are skipped.
Out: work/book_harvest_v7/<ufm id>_<face>/ with contact sheets and counts, as rerun_v6.py.
Log: work/reharvest_v7_<book>.log
"""
import os, sys, time, importlib.util

LIG = os.environ.get("LIGATURE_OCR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Ligature OCR"))   # the ligature OCR model and its harvest scripts
spec = importlib.util.spec_from_file_location("rerun_v6", os.path.join(LIG, "rerun_v6.py"))
rv = importlib.util.module_from_spec(spec); spec.loader.exec_module(rv)
ov = rv.ov
W = os.path.join(ov.GAR, "work")

BOOKS = {"fl": ("ufm_11104000", [("sa_roman", "sa_roman_avg3c", "roman", 0), ("sa_italic", "sa_italic_avg3c", "italic", 13.5)]),
         "eg": ("ufm_10800759", [("sa_roman", "sa_roman_avg3c", "roman", 0), ("sa_italic", "sa_italic_avg3c", "italic", 13.5)]),
         "br": ("ufm_260596", [("cic_italic", "cic_italic_avg3c", "italic", 13.5)])}
# fill order: the nearest design first (Cicero roman's g for S. Augustin), cleaned italics only
ROMAN_FILL = ",".join(os.path.join(W, d) for d in ("cic_roman_avg3", "par_roman_avg3", "ga_roman_avg3", "sa_roman_avg3c")) \
    + "," + os.path.join(ov.CAS, "work", "pica_roman_avg4")
ITAL_FILL = ",".join(os.path.join(W, d) for d in ("sa_italic_avg3c", "cic_italic_avg3c", "par_italic_avg3")) \
    + "," + os.path.join(ov.CAS, "work", "pica_italic_avg11")


def main():
    b = sys.argv[1]
    book, faces = BOOKS[b]
    ov.HARVEST = {book: faces}
    ov.ROMAN_FILL, ov.ITAL_FILL = ROMAN_FILL, ITAL_FILL
    rv.OUT = os.path.join(W, "book_harvest_v7")
    rv.LOG = os.path.join(W, f"reharvest_v7_{b}.log")
    rv.status = lambda **kw: None
    rv.log("start", book, [f[0] for f in faces])
    rv.phase2()
    rv.log("finished")


if __name__ == "__main__":
    main()
