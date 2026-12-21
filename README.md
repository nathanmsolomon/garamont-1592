# Garamont 1592: Garamont romans + Granjon italics from the Berner specimens

The same method as `N:\Claude Work\Caslon 1734`: fonts measured from printed impressions,
never drawn. See `SURVEY.md` for the sources and the reasons for the pilot.

## Download (version 0.100, a preview)
The [Releases page](https://github.com/nathanmsolomon/garamont-1592/releases) has the 16 fonts as two zips: TrueType
(for Word) and OpenType (everything else). Install one, not both. [fonts/COVERAGE.md](fonts/COVERAGE.md) lists every
character and says which are stand-ins or rest on a single impression. The rest of this page is the working notes.

## Sources (ground truth)
- `source/specimens/berner1592_UBFfm_7499396.jpg`: Conrad Berner's 1592 specimen,
  UB Frankfurt (urn:nbn:de:hebis:30:2-246255), 400 ppi colour (confirmed by the library; archival TIFFs in UB_Frankfurt_7499387+10875802).
- `source/specimens/berner1622_UBFfm_10865369.jpg`: Johann Berner's 1622 specimen,
  same library (VD17 30:760659A), 400 ppi. The Cicero blocks are a **different setting**
  of the same type (other line breaks, "mihi" for "michi"), so each copy has its own
  transcription.

## Fonts and coverage (Nov 24 2026)
The table below is from that date; `fonts/COVERAGE.md` has what the released fonts hold now.

`fonts/` holds each face in two versions: clean and `Impression` (the averaged printed impression).
TrueType copies for Word are in `fonts/ttf/` (`Caslon 1734/scripts/make_ttf.py`). The fonts are not installed.
- **Parangon and Garamond:** from the 1592/1622 Berner sheets only. The italics are TIFF builds.
- **S. Augustin and Cicero (v6):** the sheets plus letters averaged from books printed in the same type, used only
  for letters the sheet lacks or shows ≤ 3 times. S. Augustin uses Fludd 1617 and Egenolff 1571; Cicero uses Bringer 1613
  (all 607 pages) and, since Nov 18, eye-checked letters from Munich book bsb11764429 (roman K W Z j k;
  italic capitals B C D F G H J L N O P Q R S T U X and k) and, since Nov 24, from five more (roman ? Y w; italic ? Z z), and since Dec 2 the roman U (41 impressions, Mylius 1618, bsb11742272). Letters judged wrong by eye are in `work/bk6/reject_*.json`. Pre-merge fonts: `work/_before_v6_merge_nov5/`.
- **Plate letters in the romans (Nov 24, provisional):** letters no sheet or book supplied, each from ONE clean
  impression on a plate in Vervliet's *Conspectus of French Renaissance Printing Types* that matches the face
  (Cicero no. 73, S. Augustin no. 97, Garamond no. 45). They also replace four broken sheet glyphs: the Garamond I and x
  and the S. Augustin colon and X. Weight is matched to the sheet, and spacing is borrowed from the other Garamont
  romans; see VERVLIET.md. Book letters seen 3 or more times will replace them as they are found.

| Face | Glyphs | Capitals | Lowercase missing | Figures | Other | Ligatures, alternates |
|---|---|---|---|---|---|---|
| Parangon roman | 38 | ADEIOS | jkwxyz | – | & , - . æ ſ | ct ſt ſſ, m/n/t alternates |
| Parangon italic | 36 | EJMQ | kwxyz | – | & , - . ſ | ct ſt ſſ, swash A B C D E G H J M N P R V Z, swash-tailed e m |
| S. Augustin roman | 82 | ABCDEFGHIKLMNOPQRSTUVXYZ | w | 0–9 | & ! ( ) , - . : ; ? à æ œ ſ | ct ff ffi fi ſi ſt ſſ ſſi, q alternate |
| S. Augustin italic | 42 | AIMNQV | jkwz | – | , - . ? à ſ | ct ff ſi ſt ſſ ſſi, swash M, & alternate |
| Cicero roman | 84 | ABCDEFGHIKLMNOPQRSTUVWXYZ | – | 0–9 | & ! ( ) , - . : ; ? ’ à æ œ ſ | ct ff ffi fi ſi ſt ſſ ſſi |
| Cicero italic | 62 | ABCDEFGHIJLMNOPQRSTUVXZ | jw | – | & , - . ? à ſ | ct ff ſi ſt ſſ ſſi, swash A M, & alternate |
| Garamond roman | 71 | ABCDEFGHIKLMNOPQRSTVXYZ | w | 0–9 | & ! ( ) , . : ; ? ’ æ ſ | ſt |
| Garamond italic | 27 | OQ | fhjkwxyz | – | & , . ſ | ct ſt, & alternate |

### Swashes (Dec 15 2026)
Every swash sort the sources show is in the italics, and all of them can now be typed: the italics carry the OpenType
features **swsh** (Swash), **salt** (Stylistic Alternates) and **ss01** (Stylistic Set 1; in Word: Font > Advanced >
Stylistic sets > 1). Each turns a capital into its swash form; the swash-tailed e and m of the Parangon italic are
word-final sorts, so they replace e and m only at the end of a word.
- **Parangon italic:** swash A M (sheet) and B C D E G H J N P R V Z, e m (Vervliet 298b, Granjon's Paragon Italic
  as cast from matrices MA 15; one impression each, weight matched to the face). The plate N replaces the sheet's
  broken one. The plate has no plain T, so the font's T is already the swash T.
- **Cicero italic:** swash M (book) and A (Vervliet 270a, Granjon Pica Italic A).
- **S. Augustin italic:** swash M (sheet). Its matrix plate (282a, the 'couché' cutting) has no swashes.
- **Garamond italic:** none on its sheet or plate (250a). **The romans:** Garamont never cut swash romans.
Scripts: `work/swash_dec15/` (add_swash.py, swash_transplant.py, proof_swash.py; proof swash_proof.png).

### Realistic targets (Nov 25 2026)
Not every letter was cast for every fount. `configs/target_sets.json` gives each face the sorts it really had. These
come from its Vervliet matrix plate, a complete alphabet struck from the surviving matrices, plus what our own sheets
and books prove. The table below is made by `scripts/coverage_targets.py --readme`.
- **required:** the fount certainly had the sort.
- **optional:** another cutting, or a Frankfurt addition. Accepted if found, never counted as missing.
- **excluded:** no evidence it was cast; not sought.

What the plates settle:
- **No capital J, U or W in the Garamont romans.** I and V stood for them. Frankfurt castings added W and w for the
  German market; the Cicero roman's come from German books.
- **K and k were cast:** they are on every plate.
- **Italic figures only in some Granjon cuttings:** printers otherwise set roman figures with italic.

Where an italic's cutting is unresolved, required = what all its complete candidate plates share. The Parangon targets
are inferred, since Vervliet shows those faces only as text.

<!-- targets -->
| Face | Required present | Missing (required) | Provisional (one plate impression) | Optional present | Basis |
|---|---|---|---|---|---|
| Parangon roman | 69 of 69 | – | ’ B C F G H K L M N P Q R T V X Y Z j k x y z 0 1 2 3 4 5 6 7 8 9 ; : ? ! ( ) | J U W w ’ | inferred |
| Parangon italic | 56 of 56 | – | 1 ( 8 9 3 ) 6 2 w 7 ’ 5 4 0 A B C D F G H I K L N O P R S T V X Y Z k x y z ; : ? ! | ( ) j w J U W 0 1 2 3 4 5 6 7 8 9 ’ | inferred |
| S. Augustin roman | 70 of 70 | – | K X Y Z k 0 1 3 4 5 6 8 9 : ! ( | J W w ’ | plate |
| S. Augustin italic | 60 of 60 | – | 1 8 9 3 6 2 7 5 4 0 B C D E F G H J K L O P R S T X Y Z k z ’ ( ) | W w 0 1 2 3 4 5 6 7 8 9 | plate |
| Cicero roman | 72 of 72 | – | E 0 1 3 4 5 6 8 9 : ! ( ’ | J U | plate |
| Cicero italic | 59 of 59 | – | ) ( K Y : ! | W 0 1 2 3 4 5 6 7 8 9 ( ) | plate |
| Garamond roman | 70 of 70 | – | A B C D F G H I K L M N O P Q R S T V X Y Z j k l x y z 0 1 2 3 4 5 6 7 8 9 ; : ? ! ( ) ’ | J U W w | plate |
| Garamond italic | 56 of 56 | – | ) A B C D E F G H I K L M N O P R S T V X Y Z f h k v x y z : ? ! ( - | ; ) w J U W 0 1 2 3 4 5 6 7 8 9 | plate |
<!-- /targets -->

The italic capitals are few because the sheets show few, and most books set upright roman capitals in
italic text; the Cicero italic now has a nearly full set, from a Munich book that prints true italic capitals. Vervliet records that Granjon's early S. Augustin italic was issued with upright capitals, so those may
be original; they are held back for now.

**Sheet mis-cuts fixed (Nov 13 2026).** The sheets had mis-cut some letters (S. Augustin roman ſi = "di", ſt = "ta",
g = "af", J = "u"; S. Augustin italic g, period and ſ; Cicero italic fi = a fragment, j = "lij", ct = "un").
- Those sheet labels are now ignored (`sheet_drop` in configs/v6) and the books supply the letters. The books were
  re-harvested against templates cleared of the mis-cuts (`work/*_avg3c`, `work/book_harvest_v7`); the old templates
  had rejected the books' real letters.
- The roman g: Fludd and Egenolff for S. Augustin (since Nov 19, re-harvested with a deeper line band so the lower
  loop is no longer clipped; it now reaches p's full depth), the sheet for Cicero.
- Where no good book letter exists, the glyph is left out (`scripts/reject_glyphs.json`): S. Augustin roman J,
  Cicero roman J, Cicero italic j. Cicero italic fi has no good book impression either, so text sets f + i.
- Fonts before this fix: `work/_fonts_before_misscut_fix_nov13/`.

**Known remaining flaws:** the Cicero roman has a slightly wide space before X.

**Size check:** body sizes in Vervliet's measure (20 lines, mm) agree with his size classes. Cicero 82.2 (Pica 82),
S. Augustin 95–97 (English 89–98), Garamond 67–69 (Long Primer 65–67), Parangon 128 (Paragon 130).

## Pilot: Cicero roman (Garamont) + Cicero italic (Granjon)

### 1. Block preparation (`scripts/prep_block.py`, `configs/blocks.json`)
Each block is cut from its sheet, then:
1. Areas that must not be read are blanked: the inserted Greek, the letterspaced
   IEHOVAH, torn or repaired areas, and the borders.
2. The block is resampled to 600 ppi. The Caslon scripts' pixel constants (gaps,
   smoothing, line spacing) were tuned at 600 ppi, so they then apply unchanged. The
   Cicero body comes out at ~97 px, between Caslon's Pica and English.
3. It is deskewed, using rotations measured by cross-correlating the left and right
   ink profiles: 1592 roman −0.35°, 1592 italic +0.35°, 1622 roman 1.7°, 1622 italic
   2.8°. Residual offset ≤ 1 px across the block.
4. Italics are sheared upright at 13.5°, the angle measured on the undamaged 1592
   block and used for both.

Blanks in `blank_out` are in output pixels. `blank_ref` records the geometry they were
drawn on, so they stay on the same ink if the rotation changes.

Excluded on purpose:
- The note line under the 1592 italic ("Est & hæc melioris nota Litera Currens
  Ciceroniana … vulgo Scolasticalis …"). It announces a *different* Granjon Cicero
  italic.
- IEHOVAH, which is set in spaced capitals.
- The Greek, and the torn starts of the 1622 italic lines.

### 2. Transcriptions (`transcriptions/cicero_*_{1592,1622}.txt`)
- Sorts identified at full size: roman {ſi}; italic {ſi} {ſſi} {ſt} {ct} {fi}.
- Swash capitals are separate glyphs, `{M.sw}` and `{N.sw}`, named M.swsh and N.swsh.
- Where a word space is narrower than the gaps inside words (e.g. 1622 "longeaberisab",
  "doctiàIehouah,"), the words are written joined. Forced alignment places the letters
  either way. Joining only avoids a wrong word split.

### 3. Changes to the Caslon scripts
- `run_size.py`: `trans` may be a per-copy dict.
- `glyphnames.py`: à, and `.sw` swash names.
- `build.py`: the font description names these sources.
- Configs use `no_alpha_merge`, because the Berner sheet has no alphabet lines.

## Licence

Fonts: [SIL Open Font License 1.1](OFL.txt), Reserved Font Name "Garamont 1592".
Code and documentation: [MIT](LICENSE). The two specimen scans in `source/specimens/` belong to
UB Frankfurt's collections and are not covered; see [SOURCES.md](SOURCES.md).
