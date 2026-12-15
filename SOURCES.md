# Sources

What this repository holds, and where everything else it was built from can be found. Large scans and
copyrighted literature are not in the repository; the lists below say how to get them.

## In the repository
- `source/specimens/berner1592_UBFfm_7499396.jpg`: Conrad Berner's 1592 type specimen (Egenolff-Berner foundry,
  Frankfurt), Universitätsbibliothek Johann Christian Senckenberg, Frankfurt am Main, urn:nbn:de:hebis:30:2-246255.
  400 ppi colour scan.
- `source/specimens/berner1622_UBFfm_10865369.jpg`: Johann Berner's 1622 specimen, same library, VD17 30:760659A.
  400 ppi.
- The fonts (`fonts/`, `fonts/ttf/`), the scripts that measured them (`scripts/`, `work/*/`), the block configs
  and transcriptions, and the working notes (`README.md`, `HANDOFF.md`, `VERVLIET.md`, `SURVEY.md`).

## Not in the repository
- **Archival TIFFs of both specimens** (lossless, the same pixels as the JPEGs; 908 MB): from UB Frankfurt on request,
  records 7499387 and 10875802.
- **Book scans** used for letters the specimens lack (tens of GB):
  - UB Frankfurt digital collections: the 1555–1625 Frankfurt imprints in `work/ufm_candidates.json`. The books that
    feed the fonts are Fludd, *Utriusque Cosmi* 1617 (11104000), an Egenolff print of 1571 (10800759) and Bringer 1613,
    *De Judaeis* (260596).
  - Münchener DigitalisierungsZentrum (BSB): the books in `work/mdz_full_list.json` (bsb ids); the ones accepted
    are named in `README.md` and `HANDOFF.md`.
  - e-rara: the Paris imprints in `work/erara_candidates.json`.
  - Gallica (BnF): Estienne, Wechel and Plantin printings, by their ark ids (Bible 1578 bd6t542815134, Budé
    btv1b550053658, Estienne 1540 btv1b86246398, 1544 btv1b8624628g, *Libri in officina* btv1b86158056, Eusebius
    btv1b55004274h, Lipsius 1585 bpt6k1090801t, Meigret 1550 btv1b8624665r, Ronsard 1555 btv1b86095996).
- **Literature** (cited, not redistributed: in copyright):
  - H. D. L. Vervliet, *The Palaeotypography of the French Renaissance* (Brill, 2008): "The Young Garamont" and the
    body-size tables of "Early Paris Italics" and "The Italics of Robert Granjon".
  - H. D. L. Vervliet, *French Renaissance Printing Types: A Conspectus* (2010). Its matrix plates (nos. 43, 45, 73, 97,
    128, 250, 268–282, 298) supplied the single-impression "plate letters" and the swashes; see `VERVLIET.md` and
    `configs/vervliet_plates.json` for which letter came from which plate.
  - Paul Beaujon (Beatrice Warde), "The Garamond Types", *The Fleuron* V (1926).
  - James Mosley, "Garamond or Garamont", Typefoundry blog (2011).
