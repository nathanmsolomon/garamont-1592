# Garamont 1592: processes and materials

## 1. Aim

Fonts rebuilt from four sizes of roman cut by Claude Garamont (c. 1510–1561) and four of italic cut by Robert
Granjon (1513–1590), as the Egenolff-Berner foundry of Frankfurt showed them on its type specimens of 1592 and 1622.
The specimen names the punchcutter of each fount, and so became the main record of whose type was whose.

The fonts are measured, not drawn. A letter's shape is the registered average of real impressions, or one real
impression, and its side bearings come from the distances between printed neighbours wherever there are enough of them.
The same pipeline made [Caslon 1734](https://github.com/nathanmsolomon/caslon-1734) and
[Colines Gros-romain](https://github.com/nathanmsolomon/colines-1531).

**The rule: measure, never invent.** Nothing is drawn, and no letter is made by altering another. The stand-ins that
ordinary text needs are listed in section 5.

## 2. Materials

### 2.1 The specimens

| Copy | Sheet | Holder | Resolution |
|---|---|---|---|
| 0 | Conrad Berner, Frankfurt 1592 | UB Johann Christian Senckenberg, Frankfurt, urn:nbn:de:hebis:30:2-246255 | 400 ppi colour |
| 1 | Johann Berner, Frankfurt 1622 | the same, VD17 30:760659A | 400 ppi colour |

The 1622 sheet shows mostly the same founts in a different setting, so it adds impressions of the same type. Both are
damaged in places (a paper repair and a crease in 1592, tears in 1622); those parts are masked. The scans are in
`source/specimens/`. The Garamond and Parangon italics were built from the library's archival TIFFs of the same scans.

| Size | Body | 20 lines | Roman | Italic |
|---|---|---|---|---|
| Parangon | 17.7 pt | 128 mm | Romain Parangon de Garamond (Vervliet 128) | Cursif Parangon de Granjon (Vervliet 298) |
| S. Augustin | 13.3 pt | 95–97 mm | Romain S. Augustin de Garamond (Vervliet 97) | Cursif S. Augustin de Granjon (Vervliet 282) |
| Cicero | 11.3 pt | 82 mm | Romain Cicero de Garamond (Vervliet 73) | Cursif Cicero de Granjon (Vervliet 270) |
| Garamond | 9.4 pt | 67–69 mm | Romain Garamond de Garamond (Vervliet 45) | Cursif Garamond ou Immortel de Granjon (Vervliet 250) |

"Garamond" is here the name of a body size, about 10 point. The numbers are entries in H. D. L. Vervliet, *French
Renaissance Printing Types: A Conspectus* (2010). The romans match their entries closely (overlap 0.79–0.84 with the sheet
letters). Among the italics, the S. Augustin matches entry 282 clearly; the Cicero matches 270 and 272 about equally well,
and 270 is used.

### 2.2 Books in the same type

The sheets show each fount in a few lines, so the Cicero and S. Augustin take the letters the sheets lack, or show three
times or fewer, from books printed in the same type. A book was used only if its letters matched the sheet's by overlap and
by eye. Letters rejected by eye are listed in `work/bk6/reject_*.json`.

| Fount | Book | Letters |
|---|---|---|
| S. Augustin roman, italic | Robert Fludd, *Utriusque Cosmi*, 1617 (UB Frankfurt 11104000); an Egenolff print of 1571 (UB Frankfurt 10800759) | all missing letters found |
| Cicero roman, italic | *De Judaeis*, Bringer, 1613 (UB Frankfurt 260596) | all missing letters found |
| Cicero roman | Munich, BSB bsb11764429; bsb00089206; bsb11926719; bsb11936258; Mylius 1618, bsb11742272 | K W Y Z j k; w ?; Y ?; ?; U |
| Cicero italic | Munich, BSB bsb11764429; bsb11922697; bsb11926719; bsb11703240 | capitals, j k z; z Z ?; ?; ? |

### 2.3 Castings from the matrices

Matrices of these types survive in the Plantin-Moretus Museum, Antwerp, and Vervliet's *Conspectus* shows an alphabet
cast from each. A letter that neither the sheets nor the books supply, or that they give only broken, is taken from one
impression on that plate. The modern castings print thinner than sixteenth-century type, so each plate letter is thickened
to the weight of the printed letters both sources share. The plates used are 73a, 97b, 45a, 128b (romans), and 270a, 282a,
250a, 298b (italics). They are in copyright and are not in this repository.

`configs/provenance.json` records the source of every glyph, and the catalogue prints it under each one.

## 3. Pipeline

1. **Blocks** (`scripts/prep_block.py`, `configs/blocks.json`). Each block is cut from its sheet; Greek, spaced capitals,
   tears and borders are masked; it is resampled to 600 ppi, straightened, and the italics are sheared upright (13.5° for
   most). The slant is put back when the font is built.
2. **Transcription** (`transcriptions/`), read by eye, one for each fount and sheet. Ligatures and swash sorts are in braces:
   `{ſt}`, `{M.sw}`.
3. **Build** (`scripts/run_size.py configs/<fount>.json`). Letters are cut and aligned to the transcription, registered and
   averaged. The clean outline follows the average at the ink area the letter really printed; the Impression outline is the
   single most typical impression. Spacing is solved from printed neighbours.
4. **Book letters** (`configs/v6/`, `scripts/ocr_harvest.py`, `scripts/pack_book_v6.py`). Pages are read by a line-recognition
   model, letters are cut, matched to the sheet's and averaged with it.
5. **Plate letters** (`scripts/vervliet_plates.py`, `scripts/add_plate_letters.py`, `work/plates_dec11/`) and **swashes**
   (`work/swash_dec15/`).
6. **Corrections set into the finished fonts**: section 4. A plain run of the scripts does not reproduce them.
7. **Release** (`scripts/add_alternates.py`, `scripts/make_ttf.py`, `scripts/release_garamont.py`, `scripts/provenance.py`,
   `scripts/garamont_catalogue.py`, `scripts/garamont_specimen.py`).

## 4. Corrections by hand

- **Wrong cuts.** The sheets had some letters cut in the wrong place (S. Augustin roman g, ſi, ſt; S. Augustin italic g, ſ and
  period; Cicero italic ct and j). Those cuts are ignored and the books supply the letters.
- **Baseline.** Letters whose impressions had been registered to a misjudged line were moved vertically.
- **Release 1.0.** Every glyph was looked at beside its impressions. 63 were rebuilt; `configs/repairs.json` lists each with its
  source:
  - 50 were blotted, broken or wrongly cut, with no better copies on the sheets or in the books. They now come from the
    matrix plates.
  - 13 were averaged again from chosen copies, leaving out those that were blotted or were another letter. In a few of
    these a speck, or part of the next letter, was erased.
- **Spacing.** Letters measured from too few printed pairs stood visibly too tight or too loose. About twenty of them were
  given even spacing, judged from the shape of their sides against the well-measured letters of the same font.
- **VV and vv.** W and w set as two V's or v's now stand close together, as one letter.

## 5. Stand-ins

A letter that a fount never had is set as its printers would have set it. `fonts/COVERAGE.md` has the full list.

- J is the font's I, and U its V, where neither the sheets, the books nor the plate have the letter.
- W and w are two V's or v's, except in the Cicero roman, which takes both from German books, and the w of the Parangon
  italic, which is on its plate.
- Figures and some points of the italics come from the roman of the same body, and in two places the other way round.
- j is missing from the Cicero, S. Augustin and Garamond italics, and nearly all accented letters are missing everywhere.

## 6. OpenType features

| Feature | Effect |
|---|---|
| Standard ligatures | ct, ff, fi, ſi, ſſ, ſt and others, where the fount has them |
| Historical forms (`hist`) | long s |
| Swash (`swsh`), Stylistic Set 1 | swash capitals of the Parangon, S. Augustin and Cicero italics; the Parangon e and m at the end of a word |
| Stylistic Set 2 | the second & of the S. Augustin, Cicero and Garamond italics; the second m, n and t of the Parangon roman |

## 7. Checks

**Fidelity** is the median overlap (IoU) between each letter of the font and its printed impressions, beside the overlap of
the impressions with each other. It was measured on the averaged builds, before the plate letters and the corrections of
section 4, so it describes the letters that are averages.

| Fount | Font and print | Print and print |
|---|---|---|
| Parangon roman | 0.849 | 0.793 |
| Parangon italic | 0.801 | 0.510 |
| S. Augustin roman | 0.844 | 0.815 |
| S. Augustin italic | 0.809 | 0.697 |
| Cicero roman | 0.824 | 0.774 |
| Cicero italic | 0.819 | 0.756 |
| Garamond roman | 0.791 | 0.721 |
| Garamond italic | 0.605 | 0.365 |

The Garamond italic is the weakest: the block is small, worn and tightly set, and its impressions agree poorly with each other.

**Known weak points**
- The K of the Cicero italic is about four fifths the height of the other capitals. It is so on the plate, and it has not been
  scaled.
- The ſt of the Parangon italic is slightly broken on the plate.
- The q of the Garamond roman is the plate's q with a tilde, with the tilde left out: the plate has no plain q, and the tails of
  the two on the sheets are clipped.
- The v of the Garamond italic, with a loop at the left, is Granjon's own form.
- The ) of several fonts is the plate's ( turned round.
- The fonts have no kerning: metal type had none, apart from the overhangs that are built into the letters.

## 8. Names

Published as **Garamont 1592**, in the spelling Garamont himself used, with the year of the specimen. The fonts are not
related to the many typefaces called Garamond, of which EB Garamond is also based on this specimen.
