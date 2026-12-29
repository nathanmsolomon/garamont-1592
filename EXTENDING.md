# Extending Garamont 1592

How to rebuild the fonts or add to them. Read [DOCUMENTATION.md](DOCUMENTATION.md) first: its rule (measure, never invent)
decides what may go into a font.

## Setup

- Python 3.12 or later, and `pip install numpy opencv-python pillow fonttools potracer scipy uharfbuzz`.
- Typst, for the catalogue and specimen.
- The two sheets are in `source/specimens/`. Everything else is listed in [SOURCES.md](SOURCES.md).

Intermediate data goes to `work/` and is mostly not in the repository: letter crops (`work/<fount>_al_p<copy>/`), averages
(`work/<fount>_avg*/`) and results (`work/<fount>_result.json`).

## Rebuild from the sheets

```sh
python -I -X utf8 scripts/prep_block.py                          # cut the blocks
python -I -X utf8 scripts/run_size.py configs/cic_roman.json     # one fount; the others in the same way
```

This gives the fount as the sheets alone show it. The configs in `configs/v6/` add the book letters, and need the harvested
crops in `work/bk6/`. Add `--reuse` to keep the alignment and redo only the averages, spacing and build.

The published fonts also have plate letters, swashes and hand corrections set into them. **Work on copies of the fonts in
`fonts/`, not on a fresh build, or those are lost.**

## Release

```sh
python -X utf8 scripts/add_alternates.py
python -X utf8 scripts/make_ttf.py fonts/ttf fonts/*.otf
python -X utf8 scripts/release_garamont.py stamp <dir>    # names, version and licence; then copy <dir> over fonts/
python -X utf8 scripts/release_garamont.py check <dir>
python -X utf8 scripts/release_garamont.py coverage
python -X utf8 scripts/garamont_catalogue.py
python -X utf8 scripts/garamont_specimen.py
```

## Add or replace a letter

1. **Look at the impressions first.** A wrong shape usually means that some of the copies are another letter, or are blotted.
   Leave those out and average again.
2. **Then look for better copies**: another book in the same type. Check the line pitch and the overlap with the sheet letters
   before using it (`scripts/vet_mdz.py`).
3. **Then the matrix plate**, one casting, with its weight matched to the print.
4. **Record it** in `configs/repairs.json` and `configs/provenance.json`.

**Never** draw a letter, borrow it from another size or cutting, or adapt another letter.

## What would help most

- Books in the Parangon and the Garamond sizes. None have been harvested, so their capitals rest on single castings.
- A j for the three smaller italics, and accented letters for all.
- The sheets show more sizes: Canon, Petit Canon and Gros Texte.
