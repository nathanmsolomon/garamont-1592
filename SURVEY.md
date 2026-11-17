# Garamont + Granjon reconstruction: source survey (Oct 28 2026)

Goal: repeat the Caslon 1734 project (same pipeline, same "measure, never invent" rule)
for Claude Garamont's romans paired with Robert Granjon's italics, as the
Egenolff–Berner foundry sold them.

## 1. Master source: the Berner specimens (Frankfurt UB) — FOUND, downloaded

| Sheet | Record | IIIF image | Size | Measured ppi |
|---|---|---|---|---|
| 1592, Conrad Berner | https://sammlungen.ub.uni-frankfurt.de/drucke/content/titleinfo/7499387 (URN urn:nbn:de:hebis:30:2-246255) | `i3f/v20/7499396` | 8150 × 10734 | 400 (confirmed by UB Frankfurt, Nov 2026; first estimated ~410 from the sheet edges) |
| 1622, Johann Berner | https://sammlungen.ub.uni-frankfurt.de/drucke/content/titleinfo/10875802 (VD17 30:760659A) | `i3f/v20/10865369` | 8112 × 10773 | 400 (first estimated ~420) |

- Both are colour scans of the sheet itself, not microfilm. The second canvas of each record is the blank back of the mount.
- Local copies are in `source/specimens/`. They are the server's full-size JPEGs (~8.6 MB each, so moderately compressed). It's worth asking UB Frankfurt for the archival TIFFs.
- **The ppi was checked against the type itself.** Line-pitch autocorrelation gives Cicero 83.8 mm / 20 lines and "Garamond" 68.6 mm / 20 lines at the true 400 ppi (81.8 and 66.9 mm at the ~410 first assumed). Both are the expected Renaissance body sizes.
- **The 1622 sheet is a second, partly damaged printing of mostly the same founts.** It's the equivalent of Caslon's three copies: a second set of impressions to average. It also adds Breuis Antiqua (a roman, presumably Brevier size), Romain Galliard petit, Romain Minion, more lines of Garamond-size roman (Rom. 8), Hebrew, and a capital **W** on the Canon line. The 1592 sheet has "W. H. S. G." in Petit Canon.
- **Damage.** On the 1592 sheet, a paper repair strip crosses the Gros Texte / S. Augustin area, with a crease through the Garamond block. The 1622 sheet has tears and losses down the middle and lower left.

### Founts on the sheets (as labelled by the founders, not yet checked against Vervliet)

| Size (≈ body) | Roman | Italic | Greek |
|---|---|---|---|
| Canon (~40 pt) | Canon de Garamond | – | – |
| Petit Canon (~28 pt) | Petit Canon de Garamond | – | – |
| Parangon (18.5 pt measured) | Romain Parangon de Garamond | Cursif Parangon de Granjon | Græc. Parangon de Robert Granjon |
| Gros Texte (16.6 pt) | Romain Gros Text de Garamond | Curs. Gros Text de Granjon | – |
| S. Augustin (13.7 pt) | Romain S. Augustin de Garamond | Curs. S. Augustin de Granjon (label legible on 1622) | Græc. S. Augustin |
| Cicero (11.9 pt) | Romain Cicero de Garamond | Curs. Cicero de Granjon ("vulgo Scolasticalis") | Græc. Cicero de Granjon |
| Garamond (9.7 pt) | Romain Garamond de Garamond | Curs. Garamond ou Immortel de Granjon | Græc. Garamond de Granjon |
| Gaillard | **Rom. Galliard de Granjon** (a Granjon roman) | – | – |
| Petit Texte | – | Curs. Petit Text de G[ranjon] | – |
| Nonpareil | Rom. Non parel (unattributed) | Curs. Non parel | – |

So "Garamont romans + Granjon italics" covers seven sizes, Canon down to Garamond. Below that, the romans are Granjon's or unattributed. **Every attribution must be checked against Vervliet** before we name a font after Garamont. The founders' labels are 30+ years after his death.

## 2. Plantin's specimens and the scholarly key — NOT online

- Plantin's *Index sive specimen characterum* (1567) and *Folio specimen* (c.1579–85): only two 1567 copies are known, both at the Plantin-Moretus Museum. Neither appears to be digitized. A printed facsimile exists: Vervliet & Carter (eds.), *Christopher Plantin's Index sive specimen characterum 1567 & Folio specimen of c.1585, with the Le Bé–Moretus specimen c.1599* (1972).
- **Vervliet, *French Renaissance Printing Types: A Conspectus* (Oak Knoll, 2010) is the essential reference.** It has attributions, dates and 20-line measurements for 413 types. Also useful: Vervliet, *Robert Granjon, letter-cutter: an oeuvre-catalogue* (2018), and his "The young Garamont" (*Typography Papers* 7). The PDF of the latter at typography.network returned 503 today.
- **Recommendation:** get the Conspectus (purchase or library). It's the Mosley-equivalent for this project, and the pipeline can't separate Garamont from his imitators without it.
- Wikimedia Commons has Plantin-Moretus Museum photos of surviving matrices (e.g. objectno MPM.MA.*). These are useful for authentication, not for harvesting.

## 3. Book sources (for averaging and missing letters)

| Library | Access | Resolution (first check) | Notes |
|---|---|---|---|
| UB Frankfurt (Visual Library) | IIIF works with plain curl | 400 ppi colour (confirmed) | Also holds Egenolff's own Frankfurt imprints: search next |
| e-rara (Swiss) | IIIF works from inside the browser after an automatic check (no clicking needed) | Plantin octavos ~1350 × 2200 px ≈ 330–350 ppi (estimated from format, not yet from type) | Many Plantin imprints (Clusius 1576, Junius *Nomenclator* 1577, …) |
| MDZ / BSB Munich | IIIF works with plain curl | A Froben 1520 folio was 2332 × 3451 ≈ 275 ppi (estimated) | Lower ppi on large formats; octavos will be better. Good for Wechel and Egenolff |
| Gallica (BnF) | **Blocked**: Cloudflare "Verify you are human" checkbox, and IIIF returns 403 | not measured | SRU search works from a page: 166 Estienne hits for 1540–60, 67 Wechel for 1545–60, 57 Plantin for 1565–90. Needs the user to pass the check once in the browser pane. On Oct 28 the site refused connections for "traffic" even after the user tried; retry later |

Gallica candidates already found (ark IDs): Estienne *Les Mots françois* 1544 `btv1b8624628g`; Estienne *Maniere de tourner* 1540 `btv1b86246398`; Ronsard *Hymnes* (A. Wechel 1555) `btv1b86095996`; Meigret *Trętté de la grammęre* (C. Wechel 1550) `btv1b8624665r`, which also has unusual phonetic sorts; Plantin *Saincte Bible* 1578 `bd6t542815134`; Lipsius *Saturnalia* (Plantin 1585) `bpt6k1090801t`. `btv1b` are direct colour scans; `bpt6k` are often from microfilm, so prefer `btv1b`.

## 4. The northern letters (w, k, y, z)

- The Berner sheets themselves show capital W in Canon (1622) and Petit Canon (1592).
- The pasted suggestion (John Day, Vautrollier, Eliot's Court Press importing Garamont/Granjon matrices and adding English sorts) is **plausible but unverified**. I found nothing yet tying Vautrollier's or Day's founts to specific Garamont matrices. `skel_match.py` can test any candidate book directly, as it did for the Caslon books.
- Caveat: a w or k added in London or Antwerp was cut by someone else. Like the Caslon book letters, it's "a period sort cast with this fount", and the documentation must say so.
- Promising alternatives:
  - Dutch-language books from Plantin and Raphelengius, since Dutch uses k, w, y and z heavily. Check which were set in roman or italic rather than blackletter, e.g. Kiliaan's dictionaries and Stevin's Leiden books of 1585–86.
  - Latin books with German place and personal names, from Egenolff and Wechel in Frankfurt.
- EEBO/ECCO-style microfilm of London books would bring back the Caslon resolution problem. Look for Folger or IA colour scans instead.

## 5. Differences from the Caslon project (decide early)

1. Character set: no J/U/W in the founts proper; many abbreviation sorts (q̃, ꝑ, ã ẽ õ, ę), ſ ligatures, and accents only after c.1530. Options: a historical set only, plus an optional, clearly marked extended font, as offered for Caslon.
2. Rougher presswork (damp handmade paper, heavy inking), so expect to raise the minimum number of agreeing impressions above Caslon's five.
3. Name: avoid "EB Garamond" and "Adobe Garamond". Something like "Garamont 1592" (source-dated, as with Caslon 1734).
4. Prior art to be honest about: EB Garamond (Duffner, OFL, drawn from this same 1592 sheet) and Adobe Garamond / Garamond Premier (Slimbach, from the Plantin-Moretus material).

## 6. Recommended pilot

**Cicero roman (Garamont) + Cicero italic (Granjon)**, the analogue of Caslon Pica:
- About 7 lines of roman and 7 of italic on the 1592 sheet, undamaged, plus the 1622 copy.
- At 400 ppi the body is ~64 px, so letters are big enough for the averaging step.
- Cicero was a standard text size, so books will be plentiful.
- Success test, as for Caslon: font-vs-impression IoU must beat impression-vs-impression.

Next steps:
1. Get Vervliet's Conspectus.
2. Pass the Gallica check once (user).
3. Transcribe the Cicero blocks of both sheets.
4. Copy the Caslon scripts into `scripts/` and adapt the configs for 16th-century Latin.
5. Build the Cicero pilot from the sheets alone.
6. Search books for Cicero.
