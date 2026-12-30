# Garamont 1592

Digital reconstructions of the romans of **Claude Garamont** and the italics of **Robert Granjon**, as the Egenolff-Berner
foundry of Frankfurt showed them on its type specimens of 1592 and 1622. The fonts are built from impressions of the real
type, not redrawn.

![Specimen](specimen/specimen1.png)

## The fonts

Four sizes, each a roman with its italic, under the names the specimen gives them.

| Family | Body | Roman (Garamont) | Italic (Granjon) |
|---|---|---|---|
| Garamont 1592 Parangon | 17.7 pt | 79 glyphs | 92 glyphs, with 16 swashes |
| Garamont 1592 S. Augustin | 13.3 pt | 84 glyphs | 82 glyphs |
| Garamont 1592 Cicero | 11.3 pt | 84 glyphs | 83 glyphs |
| Garamont 1592 Garamond | 9.4 pt | 74 glyphs | 74 glyphs |

Each comes in two versions:

- **Garamont 1592 …**: the shape of the type itself, from the average of every good impression of each letter.
- **Garamont 1592 … Impression**: one real, typical impression of each letter, with its ink spread and wear.

## Where the letters come from

The sheets show each fount in only a few lines. So the letters have three sources, and the
[catalogue](specimen/Garamont1592_catalogue.pdf) names the source of every one:

1. **The two specimens**, averaged from as many as 54 impressions of a letter.
2. **Books printed in the same type**, for the Cicero and S. Augustin.
3. **Castings from Garamont's and Granjon's surviving matrices**, one impression each, for letters the print does not supply.
   Most capitals and figures of the Parangon and Garamond are of this kind.

A letter the founts never had is set as printers of the time would have set it: I for J, V for U, VV for W.
[fonts/COVERAGE.md](fonts/COVERAGE.md) lists these stand-ins and what is missing. The Garamond italic is the weakest font: its
block on the sheets is small and worn.

## Using the fonts

- The body is the measured line pitch: set each font at the size in the table to match the specimen, or larger for display.
- Long s: type ſ (U+017F), or turn on Historical Forms. Ligatures come from typing their letters.
- Swash capitals in the Parangon, S. Augustin and Cicero italics: Swash, or Stylistic Set 1. The second form of & in the three
  smaller italics, and of m, n and t in the Parangon roman: Stylistic Set 2.
- In Microsoft Word, these are under Font > Advanced.

## Installing

Install **one** of the two sets, not both: they share font names. The [Releases page](https://github.com/nathanmsolomon/garamont-1592/releases)
has each as a zip.

- **Microsoft Word and Office: `fonts/ttf/`** (TrueType outlines). Word on Windows does not lay out fonts with CFF outlines
  correctly, and shows some Impression families under shortened names, for example "Garamont 1592 Parangon Imp".
- **Everything else: `fonts/`** (OpenType, CFF outlines). These are the reference versions.

## Repository

- `fonts/`: the sixteen OpenType fonts; `fonts/ttf/`: the same with TrueType outlines.
- `specimen/`: a specimen and the catalogue, with their Typst sources.
- [DOCUMENTATION.md](DOCUMENTATION.md): sources, pipeline, corrections, checks and known weak points.
- [EXTENDING.md](EXTENDING.md): how to rebuild the fonts or add to them. [SOURCES.md](SOURCES.md): what is here and where the
  rest can be found.
- `scripts/`, `configs/`, `transcriptions/`, `work/`: the pipeline, its settings and its records.

## Changes

- **1.0.1** (December 2026): no letter changes its look. The W or w of three Impression fonts, two V's or v's set close, had
  overlapping outlines, which could leave small gaps in cutting or engraving software; each is now one outline.
  The box shown for a missing character is an open box again, not a black one.
- **1.0** (December 2026): first full release. 63 badly formed glyphs rebuilt, from better copies or from the matrix castings;
  about twenty letters respaced; VV and vv set close, as one letter; the alternate &, m, n and t can be typed (Stylistic Set 2);
  the straight apostrophe works in every font.
- **0.100** (December 2026): preview.

## Credits

Scans of the specimens: **Universitätsbibliothek Johann Christian Senckenberg**, Frankfurt am Main. Book scans: the same library
and the **Bayerische Staatsbibliothek**, Munich. Identification of the types and the matrix castings: H. D. L. Vervliet, *French
Renaissance Printing Types: A Conspectus* (2010).

## Licence

Fonts: [SIL Open Font License 1.1](OFL.txt), Reserved Font Name "Garamont 1592".
Code and documentation: [MIT](LICENSE). The two specimen scans in `source/specimens/` belong to
UB Frankfurt's collections and are not covered; see [SOURCES.md](SOURCES.md).
