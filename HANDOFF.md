# Handoff (started Oct 28 2026; status block updated Nov 11 2026, 06:30)

**Dec 21 2026: RELEASE v0.100 (preview).** scripts/release_garamont.py stamps names/licence/version (outlines, spacing and
features unchanged, checked), writes fonts/COVERAGE.md and the zips (../garamont-1592-dist). After a font rebuild: stamp,
check, copy into fonts/, coverage, zip. Run scripts/install_fonts.ps1 to update the copies installed in Windows.

**Dec 15 2026: BOOK PAGE SCANS DELETED (user: "Yes, delete both").** source/books/ (MDZ 43 GB, UFM 20 GB, e-rara
8.6 GB) and Additional Source Materials/books/ (9 BnF PDFs, 0.9 GB) are gone. The harvested letters in work/ stay, and
rebuilds read those, not the pages. To re-harvest, download again (ids in SOURCES.md; harvest_ufm.py / mdz_full.py).
Kept: UB_Frankfurt TIFFs, source/specimens, scholarship PDFs.

**Dec 15 2026: SWASHES (user: "add the swash letters to all fonts"). INSTALLED in fonts/ + fonts/ttf.**
Plate 298b's two swash rows labelled in configs/vervliet_plates.json (A B C D E G H J M / N P R T V e m Z) and
re-segmented. work/swash_dec15/add_swash.py (add_plate_letters machinery; spacing = median of the face's sheet swashes,
e/m like plain e/m) -> work/swash_dec15/build; swash_transplant.py grafts them into copies of the installed fonts
(tail advances trimmed as plate_transplant; S. Augustin M.swsh moved right 226/203 u: it started 182 u left of its origin)
and appends GSUB swsh/salt/ss01 (capitals always; e.swsh m.swsh word-final via a contextual lookup). Old features shape
identically (checked with HarfBuzz). Added: Parangon italic B C D E G H J P R V Z e m + N replaced (94 glyphs); Cicero
italic A (85). S. Augustin italic: only the feature (M.swsh). Garamond italic and romans: no swash on any matched source
(278a/281a swash A is another S. Augustin cutting: not taken). Proof work/swash_dec15/swash_proof.png. Backup
work/_before_sdf_dec09/before_swash_dec15/. Run scripts/install_fonts.ps1 in a normal PowerShell to update Windows.
Glyph Review data.json NOT rebuilt. plate_letters.json kept as Dec 11 (swash report: work/swash_dec15/swash_report.json).

**Dec 11 2026: Garamond roman J -> I and U -> V (user: "use an I for both I and J, and V for U and V").** cmap aliases
only (U+004A -> glyph I, U+0055 -> glyph V) in Garamond roman clean + Impression, OTF + TTF; backup
work/_before_sdf_dec09/before_JU_dec11/. Re-add after any rebuild of that face.
**Dec 11 2026: the Parangon plates DO have full alphabets (the Nov 25 "text specimen, no alphabet" note was wrong).**
French Renaissance Printing/paragon roman2.jpg = fig. 128b, matrix casting MA 97: A-Z (no J U W), a-z with j k x y z (no w),
ligatures, 1234567890, , . ' ; : ! ? ( [ - *. "granjon paragon or petit-parangon2.jpg" = fig. 298b, MA 15: sloped
capitals A-Z with J, a-z with k w x y z, 1234567890, , . ' ; : ! ? ( -, swash capitals. Figs 128 and 298 (the *.jpg
without "2") are the 1567 Plantin Index characterum pages themselves. 600 dpi, cap height ~115 px. Next: add v128b /
v298b alphabets to configs/vervliet_plates.json and run add_plate_letters.py for par_roman / par_italic (not done).
Dec 11 later (user: "Yes, add them"; "the swash T looks good"): DONE as candidates, NOT installed. v128b/v298b added to
vervliet_plates.json (roman IoU vs sheet 0.84; italic 0.44 only because italic templates are upright and plates were not
deslanted). add_plate_letters.py: par_roman, par_italic, ga_italic; italics sheared upright by the face slant; italic
spacing refs first then roman; implausible borrowed sidebearings (< -15% ink) -> own similar letter; PLATE_OUT env;
ga_italic REPLACE "Ov" (O was a blotted P, v a fragment; plate v is Granjon's looped v). build.py: plate letters keep
all their parts (ga italic K's stem was dropped). work/plates_dec11/plate_transplant.py puts the new letters into copies
of the INSTALLED fonts (fonts/_plate_install; italic capital tails overhang), then baseline_pass.py -> fonts/_baseline_candidate
(Parangon italic capitals floated 16-64 u). Proof work/plates_dec11/plate_proof.png. Par italic T = swash T.
INSTALLED Dec 11 (user: "Yes, install"): the 6 fonts in fonts/ + fonts/ttf (checked <= 1.1 u); backup
work/_before_sdf_dec09/before_plates_dec11/. Glyph counts: Parangon roman 79, Parangon italic 80, Garamond italic 62.
Glyph Review data.json rebuilt. Seen, not touched: Garamond italic l reaches -136 below the baseline; Parangon roman E rsb 359.
Dec 11, later: ITALIC CUTTINGS RESCORED with deslant (scripts/vervliet_plates.py now shears italic plate letters upright
before the sheet comparison; VERVLIET_DESLANT=0 for the old way; old outputs in work/plates_dec11/vervliet_before_deslant/).
Cicero italic = 270a Pica Italic A 1548 (0.67-0.70; ties 272a B, beats 274a C 0.63 and Garamont 268a 0.62).
S. Augustin italic = 282a English Italic C couche 1563 (0.745; wins 18-1 / 21-1). Plate letters INSTALLED (user: "Yes, install"):
Cicero italic + K Y ! ( : ) (70 glyphs); S. Augustin italic + B-Z capitals k z 0-9 ( ) ' (77 glyphs). Not taken: Cicero w
(counters close when thickened: a blot), Cicero figures (only on losing cutting 274a), S. Augustin : and ! (split in two on
the plate; 282a punctuation row now labelled ", . ' :a :b ? !a !b ( -"). Backup work/_before_sdf_dec09/before_plates_italics_dec11/.
Book harvest: last usable new letters Nov 24 (mdz2). Munich harvest STOPPED Dec 11 (user: "Yes, stop it"): both mdz_full workers killed; resume_all.ps1's mdz_full block
switched off (foreach over @(); old copy work/plates_dec11/resume_all_before.ps1). Restartable where it left off.
Dec 11: J->I and U->V cmap aliases for every face where the letter is on neither the font nor its Vervliet plate
(user: "use an I for both I and J, and V for U and V"): J in Cicero/S. Augustin/Parangon roman + Garamond italic; U in
Parangon roman + S. Augustin/Garamond/Parangon italic (Garamond roman done earlier). All 16 TTFs rebuilt and checked.
Backup work/_before_sdf_dec09/before_JU_all_dec11/. W/w then SET AS VV / vv (user: "Yes, use VV and vv"): work/plates_dec11/add_vv.py adds W (w) = two copies of the
face's own V (v), advance 2x V, wherever W (w) is missing: all faces except Cicero roman (book W w) and Parangon italic w
(plate). 16 TTFs rebuilt + checked; backup work/_before_sdf_dec09/before_VV_dec11/; proof work/plates_dec11/vv_proof.png.
Dec 11: FIGURES + POINTS FROM THE SAME-BODY PARTNER (user: "swap in the characters that would have been used"):
work/plates_dec11/copy_partner.py copies outline + advance unchanged (each font's 1000 u = its measured body; roman and
italic bodies agree within 3 %). Cicero + Garamond italic got 0-9 ; ' from their romans; S. Augustin italic ; : ! & from
its roman; S. Augustin roman ' from its italic (respaced like the roman comma: the italic one kerned 105 u over the next
letter); Garamond roman - from its italic. Backup work/_before_sdf_dec09/before_partner_dec11/; proof partner_proof.png.
Dec 11: PUSHED (5f22d76, all 16 fonts + scripts + README coverage; work/plates_dec11 scripts force-added) and
INSTALLED on this PC: scripts/install_fonts.ps1 copies fonts/ttf to the per-user Fonts folder on C:, registers them
under HKCU and tells running programs. Run it in a normal PowerShell (the Claude app sees a private copy of that
folder/registry) after every font change; close Word first if a font is in use.
Dec 11: BOOK E REJECTED (Cicero roman). e_cut/e_src/e_redo built an E from 83 book impressions (fonts/_e_candidate),
but the user noticed its middle-arm serif only goes down; the plate (73a, zoom work/plates_dec11/E_plate_zoom.png) shows it
going both up and down, as on the F. At ~50 px the books lose the upward spur. The installed plate E stays.
FOUND: the Cicero/S. Augustin italic cuttings were scored against upright templates without deslanting the plates, so
their 0.50-0.65 scores (why their plate letters were held) are not meaningful: rescore with deslant.

**Dec 9 2026 evening: ALL EIGHT faces installed (user: rebuild TTFs + refresh Glyph Review).** fonts/ = fonts/_baseline_candidate:
S. Augustin roman + Cicero roman now SDF rollout too (sa_roman holds E f_i longs_i longs_longs in holds.json; R g guarded),
baseline pass on all 8 (work/filter_dec08/baseline_pass.py, report baseline_report.json, proof baseline_proof.png),
Cicero roman w respaced like v (fixups.respace: advance 167 -> 618, ink had started at -192; outline unchanged).
hmtx lsb set to ink xMin in all 16 OTFs. Backup of the fonts before: `work/_before_sdf_dec09/before_final/` (with ttf/).
make_ttf.py (_typelib) FIXED: TrueType lsb must equal glyf xMin incl. off-curve points, else clean-font glyphs shifted right
up to 30 u (old TTFs up to 9 u; Caslon/other revivals' TTFs made before Dec 9 likely have the same offset, NOT redone).
TTFs checked: all 16 within 1 u of the OTFs. Glyph Review data.json rebuilt (Garamont: 323 "changed, re-check").
Cicero roman w source survey (w_impressions.png, w_by_book.png): w is only in book harvests (bsb00089206 197, bsb11402011 62
of the same design; bsb11725114 28 of a lighter design; the rest mislabels/capitals). Stack used 90 from bsb00089206 only.
Dec 10: bsb11402011 vetted (core 0.758, added to vet_mdz/SUMMARY.md), packed to work/filter_dec08/w_src/, w re-averaged
from both books (w_redo.py mean/drops/sdf/build -> fonts/_w_candidate). Result practically identical to the installed w
(w_two_books_big.png): the ~50 px scans can't resolve the inner strokes, so NOT installed. No better w in the 28 Cicero books harvested so far; 25 Cicero books are still in the
mdz_full.py queue (same ~300-340 ppi, so only a cleaner printing could help): redo the w survey (w_by_book.png) as they land.
Known still open: Garamond italic v broken; Garamond italic "O" = blotted P.

**Dec 9 2026: SDF averaging + automatic impression drops installed for 6 of 8 faces (user: "should replace the shipped").**
Garamond R/I, Parangon R/I, S. Augustin I, Cicero I (clean + Impression, 12 fonts) are in fonts/, fonts/ttf regenerated.
Backup of the fonts before: `work/_before_sdf_dec09/` (with ttf/). Work and scripts: `work/filter_dec08/` (rollout.py prep/swap,
proof_rollout.py, holds.json). Drops come from the letter-definition structure check + shape check
(N:/Claude Work/Glyph Review/letterdefs, imp_check.run_dir); a letter keeps at least max(3, half) of its impressions.
Shape from SDF of the kept impressions, ink weight (target_area) kept as shipped. Only glyphs that changed were swapped
(shipped advances kept). Kept as shipped: the Dec 3 hand fixes; any glyph whose new version fails its letter definition
where the shipped one passes; holds.json (Garamond roman x and I, Parangon italic f, S. Augustin italic M.swsh: new averages wrong).
average.py now has GARAMONT_COMBINE=sdf and CASLON_DROP_IDS (uncommitted). S. Augustin roman + Cicero roman still to do
(their first run died on a full N: drive Dec 9 morning; redo running). Not yet committed/pushed.
Dec 9 investigation of the four held glyphs: (1) Garamond roman x and I are Vervliet PLATE letters (glyphs.json "plate"),
replacing sheet glyphs judged broken; rollout.py now never touches plate letters (S. Augustin roman ':' and 'X' would have
been hit). (2) Parangon italic f: 4 of its 6 "f" impressions are mislabeled (ei, a blob, &g, a blob); the new average uses the
2 real ones and is better than the shipped mush, BUT the f's advance width is 16 units in the shipped font (pre-existing): f
overprints the next letter. (3) S. Augustin italic swash M: 3 of 4 impressions are junk; the shape check dropped the one real
swash M (#4, 0078.png) as least typical. Typicality fails when most impressions are wrong, and variants have no definition.
FIXED and installed Dec 9 (user: "fix both"): Parangon italic f = new average of the 2 real f's, advance 232 (the long s's,
stem aligned with it: filter_dec08/fixups.py); S. Augustin italic M.swsh = impression #4 alone (filter_dec08/singles.json),
advance from the plain M's right side bearing. Previous versions: work/_before_sdf_dec09/before_fixups/.
Dec 9 (user: "yes"): S. Augustin italic I, M, a, agrave, c, u moved down onto the baseline (14-64 units; their sheet
impressions were registered to a misjudged baseline): filter_dec08/fixups.py baseline(). Q checked: genuine (one sheet
impression, the 2-shaped italic Q). V (+25) and x (+22) still sit a little high (book impressions show the same). Previous: work/_before_sdf_dec09/before_baseline/.

**Dec 4 2026: "diamond" gap fills removed from the clean fonts (user: "Do all six, and they can push immediately").**
Hairline recovery (build.py recover_hairlines, in _typelib and Garamont's own build.py) filled the lens-shaped grey gap
where two strokes nearly touch, capping a stroke with a small diamond or bridging two strokes. `_drop_gap_fills` now drops
an added piece if it is small (<= 4.8 rm^2, <= 4.5 rm long; rm = median half-stroke), touches one part of the letter only,
and more than 35% of its outline touches the letter. Env TYPELIB_HAIRLINE_GAPFILL=1 restores the old behaviour.
Applied by transplanting only the changed glyphs (shipped advances kept) with N:/Claude Work/Glyph Review/gapfix/gapfix.py;
old/new builds reproduced the shipped fonts 100%. Proof: Glyph Review/gapfix/proof_*.png. Backups: work/_before_gapfix_dec04/.
Changed: Garamont1592Cicero-Roman: ampersand Q; Garamont1592Cicero-Italic: ampersand.alt M.swsh a c_t u longs_t longs_longs; Garamont1592S.Augustin-Italic: M.swsh V a u y agrave longs_i; Garamont1592S.Augustin-Roman: M f_f_i p ae; Garamont1592Parangon-Italic: N.swsh n r longs_longs; Garamont1592Garamond-Italic: ampersand.alt O a c_t d; Garamont1592Parangon-Roman: b m.alt ae; Garamont1592Garamond-Roman: nine Q X g n x.

**Git (Nov 17 2026):** this folder is a git repo, pushed to the GitHub repo nathanmsolomon/garamont-1592 (PUBLIC since Dec 15 2026, user: option "code, fonts, specimens"; SOURCES.md lists what stays local)
(user's go-ahead). The whitelist `.gitignore` keeps scans, work files and proofs local. Commit and push after real changes.

## Nov 17 2026: MDZ job sped up; Munich letters now vetted (user's go-ahead for both)
- **`mdz_full.py` runs as TWO workers with batched Kraken** (`_typelib/kraken_batch.py`, 8 pages per launch;
  benchmarked ~3.5x faster, identical output). Worker k takes list positions % 2 == k; status files
  `work/mdz_full_status_w0.json` / `_w1.json`; each ends with "WORKER k DONE" in `work/mdz_full.log`. The old
  single process (PID 14044) was stopped at 15:09 mid-harvest of bsb11926719 (restartable; finished pages kept).
  `resume_all.ps1` now checks and restarts each worker separately. 7 of 170 books were done before the switch.
- **`scripts/vet_mdz.py`** (new): for each finished MDZ harvest (book x face) builds a letter average from ALL crops
  and compares it with the sheet's template average (work/<face>_avg3/_avg3c), with the other size as control and
  the Frankfurt v8 harvests as accepted controls. Outputs `work/vet_mdz/<dir>.json`, `<dir>.png` (sheet | book per
  letter, letters the font lacks in red), `SUMMARY.md`. Rerun any time (finished dirs are kept; `--redo` to recompute).
  First result (bsb11725114 Cicero italic): core lowercase 0.80 vs the sheet, 0.53 vs the S. Augustin italic,
  split-half 0.96, implied 300 ppi: the same fount. Its "found" capitals C D F H L N O P S T are UPRIGHT roman
  capitals set with the italic (as held back before); they are not italic capitals.
- **Nothing feeds the fonts yet.** Next: read SUMMARY.md, eye-check the sheets of the letters the fonts lack
  (k w y z J j figures, Cicero roman g), then pack the accepted books' letters into bk6 as a supplement and rebuild,
  with the user's OK before any swap.

## START HERE: state at Nov 11 2026, 07:00 (supersedes the 06:30 block below where they differ)
**User preference:** machine time is cheap and Claude's time is not. Build unattended, full-coverage pipelines, and don't babysit them.
**Floor for book-only letters is now 3 agreeing impressions, not 5 (user's decision, Nov 11, Garamont only;
Caslon keeps 5).** `average.py` MIN_BOOK (env GARAMONT_MIN_BOOK, default 3); a letter on 3 or 4 must still clear the
agreement bar. From the Nov 6–7 records the expected gains are Cicero roman J (3) and S. Augustin roman 7 (4);
the v7 re-harvest may change that. The v7 rebuilds of sa_roman, sa_italic and cic_italic pick the floor up by
themselves, so `proofs/v7/<face>.png` shows BOTH changes (mis-cut fix and floor). The fourth face is done by
`scripts/floor3_cic_roman.py` (started Nov 11 12:59, in resume_all.ps1): it waits for `work/pipeline_v7_summary.json`,
rebuilds cic_roman into fonts/_v6_candidate (backup `work/_before_floor3_nov11/`), and writes `proofs/v7/cic_roman.png`
and `work/floor3_cic_roman_summary.json` (added / lost letters). Look at each 3–4-impression letter by eye before the swap.
**Nov 12 05:50:** pipeline_v7 had FAILED at 00:35 building sa_roman: `merge_metrics.py` KeyError 'J'. With the floor at 3 the
book J (3 impressions) now exists, and the capital-side code looked a `sheet_drop` letter up in the sheet metrics it had just
been removed from. Fixed (`if c in right_in_1734 and c in a_`, also in `_typelib`), step re-run by hand OK, pipeline restarted
through `resume_all.ps1` (it repacks and rebuilds from the start; `floor3_cic_roman.py` is still waiting behind it).

**Nov 12 evening: v7 proofs reviewed; pipeline_g RUNNING** (started 21:04 via resume_all.ps1, log `work/pipeline_g.log`):
- Good in the v7 proofs: S. Augustin roman g ſi ſt; S. Augustin italic g, period and ſ; Cicero italic ct.
- Still wrong, and what pipeline_g does about each:
  1. **Roman g lost its lower bowl (spotted by the user).** Fludd and Bringer print the bowl as a faint hairline
     (depth/height 0.18–0.45), so the average falls under the outline threshold. g is now rejected in reject_fl_sa_roman
     (Egenolff's g used) and reject_br_cic_roman (the sheet's g used).
  2. **J (S. Augustin roman) and j (Cicero italic):** the book impressions are junk. They are rejected in
     `scripts/reject_glyphs.json` and `_typelib/reject_glyphs.json`.
  3. **Cicero italic h** had a 35 px left side, which came in with the full-Bringer rebuild, so **fonts/ has this
     regression now**. merge_metrics.py (and `_typelib`) now resets a book-only lowercase side that is far out of line to
     the sheet's lowercase median.
  4. Cicero italic fi is gone (no good book fi), so text sets f+i.
- pipeline_g rebuilds sa_roman and cic_roman (cic_roman again after floor3's build) and re-spaces cic_italic.
  Proofs go to `proofs/v8/`, expected around Nov 13 morning. Then the user's OK before the swap.

**Nov 13 05:45: pipeline_g finished; candidates ready for the user's OK** (`fonts/_v6_candidate`, proofs
`proofs/v8/{sa_roman,cic_roman,cic_italic}.png` and `proofs/v7/sa_italic.png`).
- S. Augustin roman: g bowl at 72% of p's depth (was 58%). J dropped.
- Cicero roman: g from the sheet, full depth. The floor3 J (a squiggle) dropped via reject_glyphs.json cic_roman_avgS
  and a re-space.
- Cicero italic: h spacing fixed; fi and j dropped.
**SWAPPED IN (user's go-ahead, Nov 13):** the 8 fonts (S. Augustin and Cicero, roman and italic, clean and Impression)
are in fonts/; fonts/ttf is regenerated; all are verified identical to the candidates, with matching TTF glyph counts.
- The fonts before: `work/_fonts_before_misscut_fix_nov13/` (with ttf/).
- README coverage and defects are updated.
- Still running: mdz_full.py.
- **Cicero roman g, still open (user: keep the current one for now).** The sheet's only g impression lacks the
  link stroke between the bowl and the loop, so the glyph is in two pieces. The Bringer average was joined but had the
  loop open at the bottom (`proofs/cic_g_compare.png`, `proofs/cic_g_source.png`).
  - **The MDZ queue is now Cicero first** (user's OK, Nov 13): 53 Cicero books, then the S. Augustin ones. The old
    order is in `work/mdz_full_list.json.before_cicero_first_nov13`. The S. Augustin book in progress (bsb11439858)
    keeps its finished pages.
  - Next, once a few Cicero MDZ books are harvested: vet their g (and other letters) against the sheet, then rebuild
    cic_roman with them as a supplement.
  - **Nov 13 test (`work/_gtest/`, `proofs/lipsius_g_avg_test.png`):** more books alone will NOT fix the g. 374 Lipsius
    g's (MDZ Cicero, 1590) average to the same broken lower loop; the bottom-left hairline fades under the 0.5 outline threshold.
    - Ruled out: crop truncation (vertical and horizontal), and registration. Variant B, registering g on the whole
      letter including the bowl, looks identical.
    - The g's ink depth equals p's in every book (about 0.3 of the height above the baseline); the earlier "faint bowl"
      diagnosis is right only in that the hairline prints faint and uneven.
    - ~~The fix would be in tracing~~ **CORRECTED the same day: the real cause was the harvest band.**
      - ocr_harvest.py cut each line only 0.28 line pitch below the baseline, which clipped the g's lower loop in most
        crops; the faint clipped bit escaped the Otsu-based crop check. Averaging clipped and whole crops gave the ghost.
      - At 0.45 every g on Lipsius p0090 keeps a closed loop, with no foreign ink (695 vs 694 letters;
        `proofs/g_band_compare.png`, `proofs/g_band_045.png`). The tracing prototype (`work/_gtest/hairline_proto.py`)
        is not needed.
      - `scripts/ocr_harvest.py` now takes `--below` (default **0.45**). `_typelib/ocr_harvest.py` has the option but keeps
        0.28, because Caslon and Colines use it. **When Garamont switches to `_typelib`, its profile needs below 0.45.**
      - The "faint bowl" g rejects (fl_sa_roman, br_cic_roman) were wrong and are lifted by pipeline_v8.
    - **RUNNING (Nov 13, 14:10):**
      - `reharvest_v8.py` fl/eg/br: the 3 Frankfurt books, all four faces, from the existing OCR → `work/book_harvest_v8`.
      - Then `pipeline_v8.py` repacks bk6 from v8 (backups first), rebuilds all four faces, and writes `proofs/v9/` and
        `proofs/v9/g.png` (each face's g beside p).
      - Then the user's OK before the swap.
      - MDZ books harvested from now on get the 0.45 band; the 2 S. Augustin books and Lipsius done earlier still have 0.28.

**Shared library and automatic glyph checks (Nov 11 2026, cross-project audit session).** Read `N:\Claude Work\_typelib\README.md`.
- `N:\Claude Work\_typelib` holds ONE merged copy of the scripts that Caslon, Garamont and Colines each had (63 were identical, 12 had drifted). Each project's differences are settings in `_typelib\profiles\<project>.json`. A/B tests (own scripts against the library, same inputs: align, average, spacing, builds, fidelity) came out identical for all three: Garamont cic_roman 443 of 443 files, Caslon gp_roman 377 of 377, Colines ang_italic 1296 of 1296 (`_typelib\ab\<project>
eport.md`). **This project still runs its own `scripts\`; it is NOT switched.** Switching (`make_stubs.py --switch`) needs the user's go-ahead and no job running here. Until then, a fix made in `scripts\` must also be made in `_typelib` (or the A/B will show it).
- `_typelib\check_glyphs.py <avg dir> --ref=<avg dirs>`: is each averaged glyph the letter its label says (build class, comparison with other faces, agreement). A flag means look at it. Results for every face: `_typelib\reports\SUMMARY.md`; what was real: `_typelib\reports\FINDINGS.md`.
- `_typelib\kraken_batch.py`: many pages per Kraken launch. Benchmark Nov 11 (4 pages, machine loaded): one launch per page 407 s a page, one launch for all 115 s a page, identical output; the graphics card gave no gain in a batch (113 s). Nothing uses it yet.
- `scripts/run_size.py` now runs the glyph checks at the end of every build (result key `glyph_checks`, report in `<averages>/checks/`; it never stops a build), so the v7 and floor-3 rebuilds will carry them.
- **Findings here:** S. Augustin roman **à** (n=78) is a plain a, and Cicero roman **à** (n=134) has a dot for an accent; **Q** in both romans has its tail cut short. All in the v6 fonts now in `fonts/`. The known mis-cuts (g ſi ſt J; g .; fi ct j) were all flagged too.
- `mdz_full.py` reads one page per launch (weeks of pages): switching its `ocr()` to `kraken_batch.read_pages` is the biggest time saving on offer; it needs a restart of that job, so ask the user.

**One command restarts everything (after a reboot, or any time):**
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts\resume_all.ps1`. It starts each job that is neither running nor finished:
1. `reharvest_v7.py` fl/eg/br: the clean-template re-harvest, about Nov 11 evening.
2. `pipeline_v7.py`: waits for those, then frees the mis-cut letters from the reject lists, packs v7 into bk6
   (backup `work/_bk6_before_v7`), backs up the candidates, rebuilds sa_roman, sa_italic and cic_italic, and writes
   `proofs/v7/<face>.png`, `proofs/v7/fixed_letters.png` and `work/pipeline_v7_summary.json`.
   **Then: review the proofs, and swap into fonts/ only with the user's OK** (then make_ttf and the README).
3. `mdz_full.py`: 170 MDZ books, whole volumes (the user's 25 first, then every other unique edition with roman
   ≥ 0.60 in the S. Augustin or Cicero class at 300 ppi). Weeks of machine time. It harvests into `work/book_harvest_mdz/`.
   Whether a book feeds the fonts is decided later, per book, by checking its letters against the sheet.

Each job logs to `work/<job>.log` and writes errors to `work/<job>.err`.
**Auto-restart after reboot (user approved, Nov 11):** a Startup-folder shortcut,
`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Font projects resume_all.lnk`, runs
`N:\Claude Work\_tools\resume_all_fonts.ps1` hidden, 2 min after logon; that runs this project's `scripts\resume_all.ps1`
(and Arrighi's and Colines'). It replaced the Garamont-only shortcut later on Nov 11 (old one kept as
`N:\Claude Work\_tools\Garamont resume_all.lnk.replaced_nov11`).
Its output goes to `work/resume_all_logon.log` (UTF-8). Tested: it found all five jobs running and started none.
- A Task Scheduler logon task was tried first and removed: on this machine, processes it launched (even cmd.exe) stayed
  frozen at creation.
- To turn auto-restart off, delete the shortcut.

## Status at Nov 11 2026, 06:30
**Running:** `scripts/reharvest_v7.py` for fl, eg and br (via `scripts/start_reharvest_v7.ps1`), restarted 06:19 after a
Windows reboot at 01:47 killed them.
- Before starting anything, check they're still alive: python processes with `reharvest_v7.py` in the command line;
  logs in `work/reharvest_v7_<book>.log`.
- If they're dead and unfinished, run `start_reharvest_v7.ps1` again; finished pages are skipped.
- Expected finish: about Nov 11, 22:00. Bringer (607 pages, about 30 an hour) and Fludd's italic are the slow ones.
- Progress at 06:19: Fludd roman 92/209, Fludd italic 0/185, Egenolff roman done, Egenolff italic 53/57, Bringer 155/607.

**Done and in `fonts/`:** the v6 book merge for S. Augustin and Cicero (user approved, swapped in Nov 10).
- TrueType copies regenerated. Pre-merge fonts in `work/_before_v6_merge_nov5/`. README has a coverage table.

**In progress: fixing the old sheet mis-cuts** (user said go ahead):
- S. Augustin roman: g ſi ſt J. S. Augustin italic: g . ſ. Cicero italic: fi ct j.
- Cause: the book harvest matched against these faulty sheet templates, so the books' real letters were rejected.
- Re-harvesting with clean templates (`work/*_avg3c`) into `work/book_harvest_v7/` fixes it. Test page Fludd p0079:
  g 0 → 29 real g's (`proofs/v7_test_g_si_st.png`).
- `sheet_drop` (configs/v6 sa_roman, sa_italic, cic_italic) is implemented in run_size → average.py / merge_metrics.py.

**When the re-harvest finishes:**
1. Review v7 crops of the dropped letters (montage as in `proofs/defect_book_review.png`).
2. Remove those letters from `work/bk6/reject_{fl,eg}_sa_*.json` and `reject_br_cic_italic.json`
   where the new crops are good (g ſi ſt J; . ; ct j were rejected for the old junk).
3. Back up `work/bk6/`, then pack v7 into bk6: `pack_book_v6.py work/book_harvest_v7/<ufm id>_<face> work/bk6/<b>_<face> --reject=...`.
4. Back up `fonts/_v6_candidate`, then rebuild: `start_v6.ps1 -Faces sa_roman,sa_italic,cic_italic` (the full --reuse run; sa_roman takes about 3 h).
5. Proof with `scripts/proof_v6_grid.py fonts/<face>.otf fonts/_v6_candidate/<face>.otf proofs/...`.
6. With the user's OK: copy into `fonts/`, then run make_ttf.py and update the README coverage and defects list.

**Munich (MDZ):** done.
- Sampled: 4,688 Latin Frankfurt books, 6 pages each, in `source/books/mdz`. Screened: `work/screen_mdz_books.json`.
- 88 books score roman ≥ 0.62, 15 score ≥ 0.64; no italic matches.
- **BSB scan ppi (Nov 11):** calibrated on 9 editions held by both UB Frankfurt (400 ppi) and MDZ, by the ratio of
  their line pitches. Most MDZ scans are about 290–300 ppi; the Campanella 1623 copies are 400.
  - JPEGs and IIIF info.json carry no resolution, and format plus page px can't separate the two.
- **Sized at 300 ppi** (`work/mdz_candidates_sized.json`): of the 88 roman ≥ 0.62, 51 are S. Augustin (94–98 mm per 20
  lines) and 16 are Cicero (83–85 mm).
  - About 10 others are S. Augustin if scanned at 400 ppi, e.g. Kepler, Ad Vitellionem Paralipomena 1604 (Wechel heirs).
- **User chose the top 25 (Nov 11):** `work/mdz_full_list.json`, 13 S. Augustin and 12 Cicero, unique editions only,
  the best roman score per size class.
  - Driver: `scripts/mdz_full.py`. For each book it takes up to 250 pages (spread through 5–95% of the volume) into
    source/books/mdz, runs OCR into N:\SimTools\_tmp\ocr\mdz_<id>, and harvests against the clean templates into
    `work/book_harvest_mdz/`. Restartable; a "harvested" marker goes in each book dir.
  - Expect about 6,000 pages, 4–5 days.
  - Being tested on bsb11407876 (Lipsius 1590, Cicero) before launch.

**Vervliet (Nov 7, `Additional Source Materials/`):**
- Confirms our body sizes (20-line mm).
- The sheet's Cicero roman is Garamont's second Pica (open-bowled P). Bringer checked: the same type.
- Still wanted: his no. 68 entry, and the Conspectus.

## Older status: Nov 5 2026, 21:50
- **Round 2 is RUNNING (started 21:48, session local_7ae919be).** All four faces, started by
  `scripts/start_v6.ps1`. The PIDs are in `work/run_<face>_v6.pid`, the logs in `work/run_<face>_v6.log` / `.err`.
  The italics take about 30 min, S. Augustin roman about 3.5 h. They overwrite fonts/_v6_candidate, *_avgS and *_result_v6.json.
  - Round 1 (the fonts, results, avgS and bk6 the proofs were made from) is backed up in `work/_v6_round1_nov5/`.
  - The 20:04 round-2 failure was the stop killing the jobs. spacing.py is fine.
  - run_size.py now uses shutil.rmtree instead of `rm -rf`, because `rm` isn't on PATH for detached processes.
    The original is in `work/_v6_round1_nov5/run_size.py.bak`.
  - bk6 was repacked with the round-2 rejects (book italic A/V/I dropped) and the letterspaced-heading fix.
    The user then chose to keep the book A and V for S. Augustin italic (the sheet has neither), so those two
    are no longer in reject_eg/fl_sa_italic.json.
  - The user's verdicts (Nov 5, 22:05) are applied to the reject lists, and both italics were restarted at about 22:07:
    book Cicero italic ſt and S. Augustin italic h dropped (the sheet's are used); Egenolff N (mostly swash) and
    Fludd à brought back; both romans' z kept; the other upright book italic capitals kept out.
  - **Also running (22:06): the rest of the Bringer book.** overnight.py read only every 3rd of its 607 pages.
    `scripts/bringer_rest.py` (started by `start_bringer_rest.ps1`, PID in `work/bringer_rest.pid`) runs Kraken
    segmentation and ligocr_v6 on the other ~400 pages, then harvests them into book_harvest_v6/ufm_260596_cic_*.
    Progress is in `work/bringer_rest_status.json` and `.log`. Expect about half a day. Afterwards: repack br_cic_* and rebuild both Cicero faces.
  - **Book screening is complete.** All 40 downloaded Frankfurt books are screened. The other 87 Frankfurt
    records were never downloaded (German, with a `skipped` marker), and all 41 e-rara books are screened.
    More sources therefore need new downloads (MDZ ID list, Gallica, a wider Frankfurt search).
  - **Cicero italic round 2 finished at 22:10:** 43 glyphs, fidelity 0.817. Proof: `proofs/v6_round2/cic_italic.png`.
  - **S. Augustin italic round 2 finished at 23:07:** 42 glyphs (N added), fidelity 0.799. Proof: `proofs/v6_round2/sa_italic.png`.
    Two problems for the user: the à came out without its accent (it looks like "aı") now that Fludd's à is back,
    and the swash N has a wide gap after it.
  - **Romans round 2 finished (Nov 6, 00:12 and 00:51).** The Cicero H/D gaps were still there, because merge_metrics.py
    scaled book capital sidebearings by sheet÷book lowercase spacing (about 3 for the Bringer).
    - It now adds the per-side difference instead: Cicero book capitals go from 15/15 px to 7/7.
    - `run_size.py --reuse --respace` redoes only the metrics merge and the builds (about 1–2 min). All four faces were re-spaced this way.
    - Round 2 before the re-spacing is in `work/_v6_round2_nov6/`. Proofs: `proofs/v6_round2/<face>.png`.
    - Left: S. Augustin roman R has a small gap; the italic N's 18 px right gap is the book's own measurement, untouched by the fix.
  - **MDZ sampling RUNNING (started Nov 6, 01:56):** `scripts/mdz_sample.py` (via `start_mdz_sample.ps1`, PID in
    `work/mdz_sample.pid`) downloads 6 pages of each of the 4,688 candidates into `source/books/mdz/<bsb id>/`
    with a survey.json. That's about 23 s a book, so about 30 h and about 16 GB. Then run
    `screen_books.py source/books/mdz --pages 6 --out work/screen_mdz` (tested on 3 books: it works).
    The manifest's "Dimensions" field gives only the format (4°, 12°), not cm.
  - **Nov 7: Vervliet extracts arrived** (`Additional Source Materials/`): "The Young Garamont" (Palaeotypography of the
    French Renaissance, 2008, pp. 161–214) and the body-size tables from "Early Paris Italics" and "The Italics of Robert Granjon".
    - **Scale confirmed independently.** Our bodies in Vervliet's measure (20 lines, mm; working px ÷ 585 ppi) and his
      for the size class:
      - Cicero roman 82.2 (Pica 82)
      - Cicero italic 81.2 (Garamont's Pica italic 80, Granjon's 82)
      - S. Augustin roman 95.4 and italic 97.1 (English 89–98; Granjon's English italic 97/98)
      - Garamond roman 67.3 and italic 69.1 (Long Primer 65–67)
      - Parangon 127–128 (Paragon 130)

      (HANDOFF's earlier "Cicero 11.9 pt" disagrees with the results' own pitch, which gives 11.66 pt; check before using it.)
    - **Which Garamont Pica?** Vervliet tells the "première taille" (1536, R 82; key letters: high-barred A, narrow H,
      narrow one-eared M, wide N, R tail below the line) from the "seconde taille" (c. 1550; smaller capitals; spot
      letters M with sloping left stroke, open-bowled P, T with doubly-bracketed bar). The sheet's Cicero P has an open bowl,
      which points to the seconde taille. The Bringer-dominated P in avgS looks closed, so the Bringer may be another cutting.
      Tentative: these are blurred averages. Key-letter strip: `proofs/cic_roman_keyletters*.png`.
    - **Granjon's early English (S. Augustin) italic was issued with upright capitals** (Table 1 of "Early Paris Italics":
      "Saint-augustin première … with upright capitals", 1545). So the books' upright italic capitals may belong to the type itself.
    - Still not here: Vervliet's no. 68 (Garamont's second Pica) and the rest of the catalogue (his Conspectus).
  - **Bringer read in full (Nov 6, 18:30):** all 607 pages, 310,572 roman and 53,889 italic letters harvested (3× before).
  - **Bringer checked against the sheet (Nov 7):** it is the same Cicero.
    - The lightest Bringer impressions show the open-bowled P and the M with a sloping left stroke, as on the sheet
      (`proofs/bringer_light_P_M.png`, `proofs/bringer_vs_sheet_caps.png`). The "closed" P in avgS was ink spread in the average.
    - The cap/x-height ratio (1.57 Bringer vs 1.52 sheet, from only 11 sheet capitals) is inconclusive:
      Fludd vs Egenolff already differ by 3%.
  - **Nov 10 status:**
    - The Cicero rebuild from the full Bringer finished Nov 7.
      - Roman: 62 glyphs (adds X and ")"), fidelity 0.820. Italic: 43, unchanged, 0.817.
      - Proofs: `proofs/v6_round2/cic_*_fullbringer.png`. There is a slightly wide space before X.
    - MDZ sampling finished Nov 7, 23:31: all 4,688 books, 15,681 pages, 24 GB.
    - **MDZ screening RUNNING** (started Nov 10, 15:30; PID of the cmd wrapper in `work/screen_mdz.pid`), at about 5 pages/s,
      so about 1.5 h. Output: `work/screen_mdz.csv`, `_books.json`, log `screen_mdz.log`.
    - **The user said fix both (S. Augustin italic à and N), Nov 10:**
      - Fludd's à is rejected again, so the round-1 à returns.
      - merge_metrics.py: a book-only capital with fewer than 15 measured pairs now gets the median right side of the
        well-measured capitals, except the diagonal A V W X Y. That fixes the N (18 px); the S. Augustin roman L also
        goes from 36 to 7 px. Nothing changes in the Cicero faces.
      - cic_roman, sa_roman and cic_italic were re-spaced with it; sa_italic is rebuilding in full (about 1 h, started Nov 10, ~15:45).
      - Backup before: `work/_v6_pre_medcap_nov10/`.
    - The S. Augustin italic rebuild finished at 16:27: 42 glyphs, fidelity 0.799, à with its accent, N 5/5 px.
      Proof: `proofs/v6_round2/sa_italic_fixed.png`. All 8 candidates in fonts/_v6_candidate are now final for review.
    - **SWAPPED IN (user's go-ahead, Nov 10):** the 8 v6 fonts are copied into `fonts/`, and `fonts/ttf/` was regenerated with
      make_ttf.py. All 16 OTF/TTF pairs are checked (glyph counts match; v6 files identical to `_v6_candidate`).
      - Pre-merge fonts and TTFs: `work/_before_v6_merge_nov5/`, every file hash-checked as an identical backup.
      - README.md now has a "Fonts and coverage" section.
    - **Sheet-defect fix, started Nov 10 (user said yes), NOT implemented yet.** Book crops reviewed in `proofs/defect_book_review.png`:
      - **Usable from the books:** S. Augustin italic g (about 500 crops, real italic g) and ſ (about 430). The sheet shows them
        4 and 6 times (> RARE 3), so the sheet labels must be dropped for the books to fill them.
      - **No good book source:**
        - S. Augustin roman ſi, ſt, g and J: the Fludd and Egenolff crops are mislabels ("at", "nc", "ta", "mu" …).
        - S. Augustin italic period.
        - Cicero italic fi, ct and j: the Bringer crops are fragments ("fide", "ſid", "lij").

        **Why the books have no good g (Nov 10, user queried it):** ocr_harvest.py aligns each OCR'd line against the
        size's OWN sheet templates (work/sa_roman_avg3) and drops letters that fit below --min-ncc 0.5. The sheet "g"
        template is really "af", so real g's fail the gate and only junk resembling "af" survives. That explains 54 g's in
        168k Fludd letters. ſi, ſt and J (S. Augustin roman) and fi, ct and j (Cicero italic) have the same cause.
        **Fix (not done yet):** copy each faulty sheet template set without those glyphs (so --fill borrows them from the
        other sizes, scaled), re-run the harvest for those books with it, then repack, drop the sheet labels (`sheet_drop`)
        and rebuild. Do NOT drop g.
      - **In progress (Nov 10, 20:43):**
        - Clean templates: `work/{sa_roman,sa_italic,cic_italic}_avg3c` (without sa_roman g ſi ſt J; sa_italic g . ſ;
          cic_italic fi ct j).
        - `scripts/reharvest_v7.py` (via `start_reharvest_v7.ps1`, one process each for fl, eg, br) → `work/book_harvest_v7/`,
          logs in `work/reharvest_v7_<book>.log`. Expect about 10 h.
        - `sheet_drop` is implemented: config key → env GARAMONT_SHEET_DROP → average.py and merge_metrics.py. Set in
          configs/v6 sa_roman, sa_italic, cic_italic.
        - **Test page (Fludd p0079):** g 0 → 29, ſi 2 → 13, ſt 3 → 23; other letters steady (e 255 → 256).
          The crops are real g, ſi and ſt with a few strays (`proofs/v7_test_g_si_st.png`). Diagnosis confirmed.
        - Next:
          1. Review the v7 crops for the dropped letters.
          2. Un-reject them in work/bk6/reject_*.json where they are good.
          3. Pack v7 into bk6 (back up bk6 first).
          4. Rebuild the three faces with --reuse, proof, and get the user's OK to swap.
    - **MDZ screening finished (Nov 10):** 4,676 books.
      - Roman score ≥ 0.62: 88 books; ≥ 0.64: 15 (top: Zetter, Mikrokosmos 1618, 0.662). Italic: none ≥ 0.62.
      - Results: `work/screen_mdz_books.json`.
      - Size is not yet determined, because BSB's scan ppi is unknown: many books give "ppi if Cicero" 361.
      - Plan: a per-face config list `sheet_drop`, passed to average.py (skip those sheet instances in primary_chars/primary_n
        and in averaging) and to merge_metrics.py (exclude them from on_sheet/a_). Rebuild sa_roman, sa_italic and cic_italic
        with --reuse, proof, then swap in with the user's OK.
      - Synth in the configs only builds alignment templates, not font glyphs.
    - MDZ screening was restarted Nov 10 ~16:40 after a crash on an empty crop (screen_books.py guarded). Check
      `work/screen_mdz_books.json`; the wait task may not have reported.
    - Next offered: fix the old sheet defects (S. Augustin roman ſi/ſt/g/J; S. Augustin italic g/period/ſ;
      Cicero italic fi/j/ct), and follow up the MDZ screening results.
  - **Cicero rebuild (started Nov 7):** bk6/br_cic_* repacked from the full harvest (603 / 570 pages, same
    reject lists), then `start_v6.ps1 -Faces cic_italic,cic_roman`. The italic takes about 30 min, the roman about 2.5 h.
    The state before (round 2, re-spaced) is in `work/_v6_round2_respaced_nov6/`.
  - **MDZ sampler stopped Nov 6 at 10:26 (book 2,070):** a 457-byte placeholder image crashed line_pitch.
    Fixed (pages under 200 px skipped, per-book try/except, stderr kept in work/mdz_sample.err) and restarted Nov 7, 12:50.
    The pid file now holds the cmd wrapper's PID; stop the python child (`mdz_sample.py` in its command line) as well.
  - **Munich (MDZ) candidates (Nov 5):** `scripts/mdz_candidates.py` → `work/mdz_candidates.json`: 4,688 Latin
    Frankfurt prints of 1555–1625 (1,142 name the Main; the rest say only Francofurti etc.; Oder imprints dropped).
    It uses MDZ's JSON search (`/api/search`, filters `date_facet`, `language_bib`, `place_publ_facet`).
    - Each IIIF manifest links a MARC record (seeAlso, opacplus). Its field 264 b gives the printer (e.g. "Spies").
    - **Size problem:** MDZ gives no scan ppi, and MARC 300 often gives only the leaf count. Type size (S. Augustin
      vs Cicero) can't be read from line pitch as it can for UB Frankfurt's 400 ppi.
    - Nothing has been downloaded from MDZ yet.
  - Next: new proofs with proof_v6_grid.py (old = fonts/, new = fonts/_v6_candidate), then the user's approval and the swap.
  - The user's verdicts on the doubtful letters are still pending; apply them after this run (italics rebuild in about 30 min).

(The block below dates from 20:15, before round 2.)

- **Two sessions did this merge at once (Nov 5).** Everything below (fonts, work/bk6, configs/v6, *_avgS,
  results) was built by the "Garamont handoff documentation" session (local_6387cc6a). That session says
  fonts/_v6_candidate is its **round 1**, superseded: the book italic A/V/I are more upright than the
  sheet's, and the Cicero roman capitals were spaced from letterspaced headings. Its **round 2** (which
  fixes both) was **stopped part-way**, so *_avgS / *_result_v6.json may be partly round 2. Check the
  file times against fonts/_v6_candidate before trusting them; rerunning round 2 is the safe course.
  The proofs and the doubtful-letter review below were made from round 1.
- **v6 book merge: built, NOT swapped in. Waiting on the user's verdict on the proofs.**
  - All 8 candidate fonts (S. Augustin + Cicero, roman + italic, clean + Impression) are in
    `fonts/_v6_candidate/`. `fonts/` still holds the pre-merge fonts.
  - Backup of the pre-merge fonts (all 16, plus ttf/) and of the four `*_result.json`,
    `*_upright.otf` and `*_avg3_metrics.json`: `work/_before_v6_merge_nov5/`.
  - How it was built: `scripts/pack_book_v6.py` packs `work/book_harvest_v6` into `work/bk6/<book>_<face>/`
    (`fl` = Fludd 11104000 and `eg` = Egenolff 10800759 → S. Augustin; `br` = Bringer 260596 → Cicero),
    leaving out the letters in `work/bk6/reject_*.json`. Then `scripts/run_size.py configs/v6/<face>.json --reuse`
    writes the templates to `work/<face>_avgS`, the results to `work/<face>_result_v6.json` and the logs to `work/run_<face>_v6.log`.
    Book letters are used only for letters the sheet lacks or shows ≤ 3 times (`average.py` RARE = 3).
    `average.py` also drops crops that don't match the median of their letter, and a letter supplied
    only by the books needs ≥ 5 crops that agree.
  - Review sheets for the books: `proofs/v6_review/` (`chunks/` are 10-row slices).
    Notes from the re-check are in the shared notes folder, `v6_merge_review.md`.

  | Face | Glyphs before → v6 | Fidelity before → v6 (imp-vs-imp) | Added |
  |---|---|---|---|
  | S. Augustin roman | 42 → 68 | 0.844 → 0.840 (0.815) | ) 2 ? B C F H L M O P R T U V X f ff fi j y z à œ ſſ ſſi |
  | S. Augustin italic | 32 → 41 | 0.809 → 0.799 (0.697) | ? A V ff y ſi ſt ſſ ſſi |
  | Cicero roman | 34 → 60 | 0.824 → 0.819 (0.774) | 2 7 ; A B D F G H I L O Q R S T V ct ff ffi fi y z ſt ſſ ſſi |
  | Cicero italic | 38 → 43 | 0.819 → 0.815 (0.756) | ff h v y ſſ |

  Fidelity is scored on the sheet text, where the new letters hardly occur, so a small dip is expected.
  - **Proofs:** `proofs/v6_merge_grid/<face>.png`. Each shows the current and v6 glyph sets
    (green = added, red = doubtful) and the same Latin text set in both fonts. Made by
    `scripts/proof_v6_grid.py <old.otf> <new.otf> <out.png> --title= --doubt=`.
    `scripts/proof_v6.py` and `proofs/v6_merge/` belong to another session's proof (rows of changed glyphs
    beside their sheet impressions), which overwrote the first version of proof_v6.py at 20:00.
- **For the user to decide:**
  1. Swap the 8 candidates into `fonts/` (then run `make_ttf.py` for `fonts/ttf/`; build.py already writes the Word metadata).
  2. Doubtful v6 letters:
     - Cicero italic **I**: most of the 44 Bringer crops are the upright roman I; the sheet's I is sloped.
     - Cicero italic **ſt**: a smaller book shape with the sheet's old advance width, so it leaves a gap.
     - S. Augustin italic **I**: scores 0.21, against 0.73 before (a heavier, more upright form).
     - S. Augustin italic **h**: the gap after it is wider than before.
     - Cicero roman **z**: about 10 of the 39 crops are the figure 2.
     - S. Augustin roman **z**: rests on only 6 heavily inked Egenolff crops.
     - Cicero roman capitals **H, D**: wide right sidebearings ("H ieronymus", "D eus").
  3. Letters rejected but perhaps worth keeping:
     - Egenolff italic **N** is mostly the sloped *swash* N, which the sheet lacks. It was rejected together with the upright capitals.
     - Fludd italic **à**: the best crops look right.
  4. Italic capitals in all three books are upright roman forms. They were all held back. Use them or not?
- **Old sheet defects, in the current fonts too (the merge doesn't fix them):**
  - Cicero italic **fi** is a word fragment (advance 3760), **j** is "lij" and **ct** is "un".
    The Bringer book has 25 good italic fi, but they're unused because the sheet shows fi 4× (> RARE 3).
  - S. Augustin roman **ſi** is "di", **ſt** is "ta", **g** is "af" and **J** is "u". The Fludd book's own ſi and ſt
    crops are junk, so they were rightly rejected.
  - S. Augustin italic **g** has no descender (looks like σ), the period is shaped like ı, and ſ has a malformed top.
  - Possible fix: drop these sheet labels (or force book letters for them) and rebuild with `--reuse`.
- **Fonts:** `fonts/` has the 16 pre-merge fonts, from the 1592/1622 Berner sheets only; TrueType copies are in
  `fonts/ttf/`. The Word metadata was fixed Nov 5 (see "Word / TrueType"). Not installed.
- **Scale:** 400 ppi, confirmed by UB Frankfurt (see "UB Frankfurt archival TIFFs").
- **TIFF builds:** only Garamond italic and Parangon italic (see "TIFF rebuild vs JPEG build"). Leave them alone;
  `N:\Claude Work\Garamont_tiff` is reference only.
- **Later steps:**
  1. Gros Texte from the Wechel 1594 (7276286): it has been read but not harvested. It needs a Gros Texte template first.
  2. Vervliet's books, when they arrive.
- **Process gotchas:**
  - Launch long jobs through WMI (`start_*.ps1` in Ligature OCR); their Python is pinned, because the
    PowerShell profile activates miniconda, which has no numpy.
  - Kill only PIDs you started.
  - The v6 builds take about 30 min (italics) to 3.5 h (S. Augustin roman), mostly in average.py.

## UNATTENDED PIPELINE (started Oct 29 2026 20:42): read this first
`N:\Claude Work\Ligature OCR\overnight.py`, started by `start_overnight.ps1`; PID in
`overnight.pid`. Progress is in `overnight_status.json` and `overnight.log`.
- **Phase 1, OCR:** 1605 pages, every page read by Kraken + McCATMuS and then
  ligocr_v5 on the same lines, into `N:\SimTools\_tmp\ocr\<book>\`. About 1.5–4 days.
  - Garamont: Fludd 11104000, Egenolff 10800759, Wechel 7276286, Bringer 260596
    (every 3rd page).
  - Caslon: Caribbeana, Eboracum.
  - Ten e-rara Paris books (every 5th page).
- **Phase 2, Garamont harvest** (ocr_harvest.py with quality gate and roman/italic word
  filter) into `Garamont\work\book_harvest\<book>_<face>\`, with `_contact.png` and
  `_counts.json` per run.
  - Fludd and Egenolff → S. Augustin roman/italic; Bringer → Cicero roman/italic.
  - **The sizes are provisional; review before averaging.**
- **Phase 3:** agreeing lines go to `gt_books2\`; then ligocr_v6 is trained and scored
  against v5 on the Fludd test and the held-out œ book. Verdict in `report.txt`.
- **After a power cut:** run `start_overnight.ps1` again; finished work is skipped.


## Running unattended
1. **Book downloader** `scripts/harvest_ufm.py`
   - Started by `scripts/start_harvest.ps1` as an independent hidden process; its PID is
     in `work/harvest_ufm.pid`. It keeps running after the Claude session ends.
   - Source: 128 Frankfurt imprints of 1555–1625 from UB Frankfurt
     (`work/ufm_candidates.json`). The Egenolff–Berner foundry that issued the specimen
     supplied type to much of Frankfurt's printing trade.
   - Writes full-size pages to `source/books/ufm/<id>/p####.jpg`, with `meta.json` and
     `survey.json`. The survey gives each page's dominant line pitch in px, for finding
     Cicero pages later.
   - Progress: `work/harvest_ufm_status.json` and `work/harvest_ufm.log`.
   - Expect about 10–12 h and about 20 GB. It stops at 120 GB, or if N: drops below
     60 GB free.
   - To stop it: `Stop-Process -Id (Get-Content "N:\Claude Work\Garamont\work\harvest_ufm.pid")`.
     Re-running `start_harvest.ps1` resumes where it left off.
2. **Cicero pilots, rerun on the cleaned blocks:** `scripts/run_size.py configs/cic_roman.json`
   and `configs/cic_italic.json`.
   - These were started inside the Claude session. If they were cut off,
     `work/cic_*_result.json` will be missing; rerun them (about 30–40 min each).

**Roman rerun result (Oct 28, 19:0x):**
- Font vs impression 0.824; impression vs impression 0.774 (it was 0.759 before the
  cleanup, so the labels are cleaner).
- Weak words in the final round fell from 29 to 6. Still weak: 1622 line 2 "iraſcar
  contra te," (probably leftover marks after "te," on that line) and 1592 line 3
  "nec … crepabo".
- Lowest letters: P 0.46 and M 0.48. Each has only 1–2 impressions; book letters will
  fix that.
- Body 94.8 px = 11.38 pt.

**Italic rerun result:**
- Font vs impression 0.820; impression vs impression 0.764.
- 8 weak words in the final round.
- Lowest letters: & 0.54, fi 0.54, j 0.55. Check these first: & may have caught a
  neighbour's ink in the joined "tuas,&" and "eam.&".
- Body 93.2 px = 11.18 pt. That differs from the roman's 11.38 pt, but it is the same
  metal body, so the gap is baseline-fit noise; settle on one value.
- The pilot fonts are in `fonts/`: Garamont1592Cicero(-Impression)-Roman/Italic.otf.
  For Word, make TrueType copies with `Caslon 1734/scripts/make_ttf.py`.

**Later the same evening (22:00–23:00):**
- **Downloader** restarted (PID in `work/harvest_ufm.pid`). It now skips books whose
  record does not list Latin, French or Greek, and manuscripts: German books of the
  period are blackletter. Five German books (about 8 GB) downloaded earlier are still in
  `source/books/ufm` (11073622, 11605574, 6921760, 8895679, 8942391) and can be deleted.
- **Italic ampersands:** there are two sorts. The looped "Et" form is the plain `&`
  (5 of 6 on the sheets); the figure-eight form is `{&.alt}` → `ampersand.alt`
  (1622 line 1). & went from 0.54 to 0.77.
- **Final italic pilot:** 0.819 vs baseline 0.756. **Final roman pilot:** 0.824 vs 0.774.
- **Still unreliable from the sheets alone; take them from books:**
  - italic fi and j: the labels land on the word before ("quoque", "pacem"), so it is a
    word-boundary problem around "filij"/"filiorum", not the composed templates (added
    via `synth`);
  - italic h and swash N: no template, because each occurs only in one or two words;
  - roman P and M: one or two impressions each.
- **Screener** `scripts/screen_books.py` runs in a detached loop
  (`scripts/screen_loop.ps1`, PID in `work/screen_loop.pid`). It rescans every 30 min
  while the downloader runs, then once more. Results go to `work/screen_ufm.csv`, with
  per-book rankings in `work/screen_ufm_books.json`.
  - It uses `work/screen_tpl_roman` and `work/screen_tpl_italic`, which are copies of
    the pilot averages.
  - Pages scoring above about 0.62 roman or italic are candidates. The sheet's own
    blocks score 0.72; blackletter about 0.48–0.55.
  - First pass, 7 books: no candidates (German books plus a Latin herbal and a broadside).

**Candidate books, checked Oct 29 (`scripts/book_letters.py` + `skel_match.py`):**
- Method: book_letters.py builds x-height letter averages without OCR. Each letter is
  labelled by its best IoU with the Cicero templates (IoU ≥ 0.6, margin ≥ 0.05),
  using up to 12 pages scoring above 0.6.
- Controls:

| Source | Distance to sheet Cicero | Distance to Caslon Pica |
|---|---|---|
| 1592 sheet itself | 0.78% | 1.60% |
| 1622 sheet | 1.59% | 2.00% |

- Results (x-height ÷ line pitch is 0.433 on the sheet):

| Book | Year | Sheet Cicero | Caslon Pica | Implied ppi if Cicero | xh ÷ pitch | By eye |
|---|---|---|---|---|---|---|
| 11104000, Fludd *Utriusque Cosmi* | 1617 | **0.98%** | 1.81% | ~474 | 0.42–0.43 | very close |
| 10800759 | 1571 | **1.13%** | 1.96% | ~488 | 0.44 | very close, heavier ink |
| 7276286 | 1594 | 1.63% | 2.44% | ~552 | 0.41 | narrower, larger e eye: probably a neighbouring size |
| 260596, *De Judaeis* | 1613 | 1.83% | 2.47% | ~407 | 0.43 | low-res scan (x-height ~28 px), shapes consistent |

- Comparison image: `proofs/book_vs_sheet_letters.png`.
- **Verdict: the design is confirmed (Garamont-type roman, not Caslon) for all four.
  The size is NOT confirmed.** The library's book-scan ppi is unknown, and one design
  spans several sizes.
- **To settle the size:**
  1. Build sheet-only averages for S. Augustin and Garamond, the sizes either side of
     Cicero.
  2. Rank each book against all three with skel_match.py, as the Caslon No.1/No.2 cuts
     were separated.
  3. Add any physical page size found in a catalogue record.

**Size test (Oct 29):** the S. Augustin and Garamond roman blocks of the 1592 sheet
were prepared (`work/sa_rom_p0.png`, `work/ga_rom_p0.png`; blocks.json). Letter
averages were built with book_letters.py exactly as for the books, so the comparison is
like for like.
- **The sheet sizes are close to each other:** Cicero ↔ S. Augustin 0.76–0.80%,
  Garamond ↔ either 1.16–1.24%. Shape alone separates neighbouring sizes weakly.
- Implied ppi = 600 / skel_match scale.
- **Working assumption:** UB Frankfurt scans books at about 410–420 ppi, as it did the
  specimens. The Fludd agrees both ways.

| Book | Printer | Best shape match | Implied ppi (Cic / S.Aug / Gar) | Provisional size |
|---|---|---|---|---|
| 11104000, Fludd 1617 | de Bry | S. Aug 0.76% (Cic 1.04) | 471 / **412** / 565 | **S. Augustin** |
| 10800759, 1571 | **Egenolff** | tie ~1.11% | 486 / **425** / 583 | **S. Augustin** |
| 260596, 1613 | Bringer | Gar 1.05% (Cic 1.24) | **410** / 357 / 494 | **Cicero** (ppi), shape disagrees (low-res scan) |
| 7276286, 1594 | **Wechel** | Cic 1.12% | 556 / 485 / 657 | at 410 ppi the body is ~15.4 pt: **Gros Texte?** (not tested) |

- **Not confirmed:**
  - the ppi assumption: the records give no page sizes;
  - Gros Texte: no sheet average yet.
- **To confirm:**
  - find any of these books' leaf size in VD16/VD17 or another catalogue;
  - or build the Gros Texte block too;
  - or check the scan ppi on an item with a known size.

## UB Frankfurt archival TIFFs (received Nov 4)

In `UB_Frankfurt_7499387+10875802\` (908 MB, 7 TIFFs):
- `7499387/1_7499396.tif` 1592 sheet, `2_` its back/mount, `3_` the catalogue record
  printout (2015), `4_` an IT8.7/2 colour target from the same scanner session;
- `10875802/1_10865369.tif` 1622 sheet, `2_` back/mount, `3_` IT8 target lying on a
  printed English page.

**Same pixels as the IIIF JPEGs we used** (8150×10734 and 8112×10773), but lossless.
The JPEGs were high quality: they differ from the TIFFs by 2.3 (1592) and 4.0 (1622) grey
levels RMS. Expect a small gain on hairlines and the small italics only.

**Scanner and ppi: 400 ppi, confirmed.** i2S SupraScan Quartz A1, every file tagged 400 ppi,
and UB Frankfurt's reply (Nov 4): "We used to digitize all our item with 400 ppi." That
covers the books too.

- **The sheet pipeline is unaffected.** The per-copy values in blocks.json (410 for 1592,
  420 for 1622) were chosen so that both printings' type lands at the same body in px, and
  that relative match still holds (the 1622 type prints ~2.4% larger: paper shrinkage or
  a later casting). They are now working scale factors, not scan resolutions. The
  "600 ppi" working images are truly 400 × 600/410 = **585 ppi** in the 1592 sheet's frame.
- **Absolute sizes were 2.5% small.** The bodies measured on the 1592 sheet grow by
  410/400: Canon 41.4, Petit Canon 26.5, Parangon 18.5, Gros Texte 16.6, S. Augustin 13.7,
  Cicero 11.9, Garamond 9.7, Petit Texte 8.1, Nonpareil 5.9 pt. The Word/InDesign
  templates (Type Templates/make_cuts.py) were regenerated with these.
- **Book sizes now confirmed by scale.** The implied ppi from the Oct 29 table, rescaled
  by 585/600 into true ppi (a true match reads 400):

| Book | If Cicero | If S. Augustin | If Garamond | Size |
|---|---|---|---|---|
| 11104000, Fludd 1617 | 460 | **402** | 551 | **S. Augustin** (0.5% off) |
| 10800759, Egenolff 1571 | 474 | **415** | 569 | **S. Augustin** (3.7% off: heavier ink; Cicero is 18% off) |
| 260596, Bringer 1613 | **400** | 348 | 482 | **Cicero** (exact) |
| 7276286, Wechel 1594 | 542 | 473 | 641 | none: type 18% larger than S. Augustin, ~16.2 pt → **Gros Texte** (16.6) still to be tested against a Gros Texte average |

- Shape matching had preferred Garamond for the Bringer (a low-resolution scan); the scale
  now decides it as Cicero.

**TIFF rebuild vs JPEG build (Nov 4).** All eight sheet faces were rebuilt from the TIFFs in
N:\Claude Work\Garamont_tiff (same scripts and configs; only blocks.json src changed). Table
in Garamont_tiff\compare.md (compare_tiff_jpeg.py). Both fonts were scored on the same
impressions (TIFF ones, then JPEG ones):

| Face | JPEG font on TIFF / JPEG imp. | TIFF font on TIFF / JPEG imp. | Verdict |
|---|---|---|---|
| Cicero roman | 0.827 / 0.824 | 0.834 / 0.826 | slight gain |
| Cicero italic | 0.823 / 0.819 | 0.823 / 0.815 | same |
| S. Augustin roman | 0.840 / 0.844 | 0.840 / 0.841 | same |
| S. Augustin italic | 0.761 / 0.810 | 0.703 / 0.769 | **worse**: TIFF run's copy-1 alignment failed (imp-vs-imp 0.462 vs 0.697); keep JPEG |
| Garamond roman | 0.790 / 0.790 | 0.796 / 0.794 | slight gain |
| Garamond italic | 0.532 / 0.516 | 0.593 / 0.536 | **real gain**; spacing rms 4.26 → 2.55 px |
| Parangon roman | 0.848 / 0.848 | 0.843 / 0.844 | slightly worse |
| Parangon italic | 0.788 / 0.780 | 0.802 / 0.803 | gain |

- Lossless pixels change little where the build was already good (±0.006 is noise).
- They help the two weakest italics.
- **Swapped in (user's go-ahead, Nov 4):** fonts/Garamont1592{Garamond,Parangon}{,Impression}-Italic.otf
  are now the TIFF builds, as are work/{ga,par}_italic_result.json and _upright.otf. The JPEG
  versions are in work/_jpeg_build_backup_nov4/. Proof: proofs/tiff_italics_swap.png.
  - Garamond italic loses its big spacing gaps.
  - Parangon italic's E is now an E; the JPEG build had a d-like shape there.
  - The TIFF Garamond italic also produced an I. It came from one impression, which was a
    mis-cut hook fragment (Garamont_tiff/work/ga_italic_avg3/inst_0049.png), so I was removed
    from both Garamond italic OTFs. Both still have 29 glyphs, as before.
- **Working files swapped too (Nov 5, after the v6 harvest):** work/{ga,par}_italic_avg1-3,
  _al_p0/1 and {ga,par}_ital_p0/1.png are now the TIFF versions. The JPEG ones are in
  work/_jpeg_build_backup_nov4/.
  - The bad I was moved to _jpeg_build_backup_nov4/tiff_ga_italic_bad_I/ and taken out of
    the three glyphs.json files.
  - A test rebuild of ga_italic_avg3 gives the same 29 glyphs as fonts/.
  - ga_italic_avg0 and _seg_p* are old JPEG leftovers that the build does not use.

**Oct 29 (morning):**
- **Power cut** around 05:12 stopped both jobs; they were restarted at 07:24.
- **Second library: e-rara.** Gallica keeps failing for the user, so Paris printings
  come from e-rara instead.
  - `work/erara_candidates.json`: 41 Paris imprints of 1530–1561 (searched in the
    browser pane with the filter `d100="1500" AND place="Parisiis"`, plus the other
    Latin names for Paris, and printer and imprint words).
  - Downloader: `harvest_ufm.py --lib erara` → `source/books/erara/`, PID in
    `work/harvest_erara.pid`.
  - e-rara records carry no language field, so for e-rara an unknown language is kept.
- **Launching after a reboot:**
  - `start_harvest.ps1 -Lib ufm|erara`.
  - `screen_loop.ps1` screens both libraries into `work/screen_<lib>.csv` and runs while
    either downloader is alive.
- **Munich (MDZ):** its search filters are built in JavaScript, which is awkward to
  drive. Its IIIF works with curl, so its books can be added later from a hand-made
  list of IDs.
- **Waiting on the user:**
  - UB Frankfurt's reply about scan ppi and the specimen TIFFs (email sent Oct 29);
  - Vervliet's books, requested from a university library.

**More sizes (Oct 29, late morning):** S. Augustin and Garamond, roman and italic, both
sheets; configs `sa_*.json`, `ga_*.json`.
- The 1622 blocks tilt 2.7–2.95°. `prep_block.py` now searches ±3.5° automatically.
  Blanks for the 1622 blocks are `blank_post`, placed on gridded views of the
  straightened output (`work/grid_<block>.jpg`).
- 1592 S. Augustin italic: its first line is under a paper repair strip; the copy starts
  at "rem Adoleſcentiæ".
- **Ampersands:**
  - S. Augustin italic 1622: figure-eight form (`{&.alt}`).
  - Garamond italic: looped Et form on 1592, figure-eight on 1622.
- **Garamond italic ("Immortel")** slant is 15.0°, measured on 1592 (Cicero 13.5°). Its
  v is a rounded form, labelled plain v.
- **1622 Garamond roman** is set very tight, so most words are written joined.
- **Left out for now:** its "EPISTOLA AD ROM. VIII" passage (four more lines, running
  in roman across both columns below the italic). It is extra Garamond roman text to add
  later.
- Damaged words blanked: 1592 "ſufflantem", "ad p…" (crease) and the OMNEM small caps.

**Results (Oct 29, afternoon):**
- **S. Augustin italic:** kept the version started from the Cicero italic scaled ×1.167:
  0.809 vs baseline 0.697. The gap-cut start scored 0.805 vs 0.643; its result is in
  `work/sa_italic_result_gapcut.json`. Weakest letters: ſ 0.42, f 0.44 (kerned tails).
- **Garamond italic ("Immortel"): FAILED, three times**:
  - gap-cut start: 0.474 vs 0.361;
  - Cicero italic scaled ×0.858: 0.460 vs 0.300;
  - same, after cleaning blanks: 0.512 vs 0.291.
- The labels slip in both copies. The face is small and tightly fitted, upsampled from
  410 ppi, and the 1622 copy also fails on its whole line 2.
- **Decision:** the Garamond italic needs book sources; do not tune it further from the
  sheets. Its font in `fonts/` must not be used.

- **Parangon italic** (rerun after the segment_align `--variants` regression fix):
  - font 0.782 vs baseline 0.542: it beats the baseline, but the baseline is low;
  - 20 weak words in the final round;
  - f 0.14 is wrong; b 0.36 and E 0.46 are poor;
  - body 147.1 px = 17.65 pt (sheet estimate 18.0);
  - partial: labels need checking, as for the Garamond italic.
- **S. Augustin roman:** font 0.844 vs baseline 0.815, the best face so far (Caslon
  level).
  - 13 weak words; body 109.9 px = 13.19 pt.
  - J 0.00: the single "Jehouah" J, probably mislabelled; q.alt 0.50.
- **Garamond roman:**
  - font 0.791 vs baseline 0.721: passes;
  - 19 weak words;
  - & 0.39: check for two ampersand sorts, as in the italics; I 0.54; x 0.58;
  - body 77.5 px = 9.3 pt.
  - Its sheet lines should be added to the Ligature OCR ground truth at the next
    training round, together with Parangon roman and S. Augustin roman when done
    (`gt_export.py`).
- **segment_align.py `--variants` regression (fixed Oct 29 10:05):** the change briefly
  dropped the "no template → skip word" check, so any word with a missing template
  crashed. The first Parangon italic run died of it and was rerun; the other runs were
  not affected.
- **Ligature OCR:** sheet lines are exported as training data for a Kraken model; see
  `N:\Claude Work\Ligature OCR\README.md`.

**Book harvest with the ligature model (Oct 29 afternoon):**
- `scripts/ocr_harvest.py --diplomatic --fill …` takes Kraken lines read by ligocr_v3
  and aligns them with the size's templates. Letters missing from those templates are
  borrowed from other sizes, or from Caslon Pica for capitals, to locate them.
- Fixes on the way:
  - the ligature code points were not converted to {ſt} tokens (a patch that had not
    applied);
  - line crops took in neighbouring lines, so cuts are now a band at Kraken's baseline
    (−0.75 to +0.28 of the line pitch);
  - Git Bash mangles `N:/…` inside comma lists: set `MSYS_NO_PATHCONV=1`.
- **Test (Fludd p0156 with S. Augustin roman templates):** 2394 letters, including
  ligatures (ſt 19, ſi 16, ct 7, ſſ 6, fi 5) and capitals (S 7, M 5, P 5, A 4, C 3 …).
- **By eye** (`proofs/ocrd_fl156b_sample.png`): common letters, fi, ct, æ, Æ, & and some
  capitals are right. About half of the rare letters are wrong (fragments,
  neighbouring letters, "at" labelled ſt). Italic words (*Mercurii* …) are harvested as
  roman, because OCR does not mark italics.
- **Needed before the harvest feeds any font:**
  1. a quality gate: IoU or NCC against the template, as in Caslon's harvest;
  2. a roman/italic word filter: score each word against both template sets.
- The Fludd's size (S. Augustin) is still provisional, pending the Frankfurt ppi reply.

## Word / TrueType (Nov 5 2026)

- **Fault:** the fonts had no OS/2 code-page bits (`ulCodePageRange1 = 0`), so Word set
  Arial in their place, even from TrueType copies.
- **Fixed in place** with `scripts/fix_win_meta.py`, on all 16 fonts in `fonts/`:
  - Latin-1 code page, fsType 0, OS/2 version 4;
  - macStyle marks the italic;
  - name ID 2 is Regular/Italic, so Ctrl+I links each size's roman and italic.
  - Outlines, metrics and features are untouched. The pre-fix files are in
    `work/_fonts_before_winfix/`.
- `scripts/build.py` now writes the same metadata, so future builds need no fix.
- **TrueType copies:** `fonts/ttf/` (made with Caslon's `make_ttf.py`).
- **Word test:** `scripts/word_test.vbs`, with the fonts loaded for the session only.
  - All eight families embedded, and the italic linked.
  - Cambria fills in only the missing letters.
- **Not installed:** the fonts are far from complete (see README coverage). Install the
  `fonts/ttf` copies per-user, as Caslon's were, when wanted.

## Next steps
1. **Read the pilot results.**
   - Fidelity is in `work/cic_*_result.json`. Before the cleanup, the first roman run
     scored 0.822 font vs 0.759 impression-to-impression.
   - Check the labels: `proofs/cic_roman_avgs.png`, and the per-letter impressions as in
     `proofs/cic_roman_instances_p_e.png`.
   - Look at the "weak alignment" lines in `work/run_cic_*.log`.
2. **Screen the downloaded books for the Cicero founts.**
   - Use `survey.json` to find pages whose line pitch fits a Cicero body. Page px per mm
     can come from the canvas size and the format in `meta.json`.
   - Then run template matching with the pilot averages (Caslon's `skel_match.py` and
     `design_match.py` are in `scripts/`).
3. **Gallica** (Paris printings by Estienne, Colines and Wechel) still needs the user to
   pass Cloudflare's check in the browser pane. On Oct 28 it was refusing connections.
4. **Other sizes:** one config per block, using the method in README.md (blocks.json
   crop/rotate/blank, red channel, per-copy transcriptions).

## Lessons from the pilot (also in README.md)
- **Foxing** on the 1622 sheet binarizes as ink blobs, so read blocks from the red
  channel (`"channel": "red"`).
- **Word splits come from the widest gaps,** so specks, spaced commas (" , ") and stray
  marks shift every later label in the line.
  - Blank all residue.
  - `MIN_AREA = 30` in `segment.py` and `segment_align.py`; i-dots are 41 px and up.
  - Write spaced commas as separate words.
- **Deskew every block.** Rotations were measured by profile correlation (up to 2.8° on
  the 1622 italic).

## Nov 18 2026: first vetting results (work/vet_mdz/SUMMARY.md)
- Vetting run fixed (it ran out of memory on 110k crops of "e"; now max 600 per letter) and finished: 6 Munich books, 12 harvests.
- Pass = core IoU vs sheet within the Frankfurt controls' range (0.669-0.82). All pass except bsb00047165 cic_italic (0.631).
- Eye check, bsb11764429 cic_roman: K Y Z j k W good; w weak (12); J is really ")" (reject); E average carries a "t" (reject); ? blurry (reject).
- Eye check, bsb11764429 cic_italic: real italic capitals B C D F G H L N O P Q R S T U X plus k z j J, all look right. bsb11725114's italic "capitals" are upright roman caps (reject).
- Nothing packed into bk6 or rebuilt; waiting for the user's OK. Munich job: 7-8 of 170 books per worker so far (Nov 18 06:47).
- **Nov 18 06:52: user said "Yes, rebuild". `scripts/pipeline_mdz1.py` RUNNING (in resume_all.ps1; log work/pipeline_mdz1.log).**
  Packs ONLY the eye-checked bsb11764429 letters (whitelist reject lists work/bk6/reject_m29_cic_*.json) into
  work/bk6/m29_cic_{roman,italic}, adds them to "supp" in configs/v6/cic_*.json, rebuilds both Cicero faces into
  fonts/_v6_candidate, and writes proofs/v10/<face>.png (v9 candidate vs new) + work/pipeline_mdz1_summary.json.
  Backups: work/_before_mdz1/ (bk6, _v6_candidate, the two configs). fonts/ is untouched: the v9 candidates
  (pipeline_v8, Nov 14) were never swapped in either. Swap only with the user's OK, after a look at proofs/v10.
- **Nov 18 2026, ~13:30: SWAPPED IN (user's go-ahead; user judged the roman W and italic J fine).** The 4 Cicero fonts
  (roman, italic, clean and Impression) copied from fonts/_v6_candidate into fonts/ (verified identical), fonts/ttf
  regenerated (glyph counts match), README coverage updated (roman 67 glyphs, italic 59). Pre-swap fonts/ and ttf in
  work/_before_mdz1_swap_nov18/. The S. Augustin v9 candidates (Nov 14) are still NOT swapped in.
- **Nov 19 2026: S. Augustin v9 SWAPPED IN (user's go-ahead).** The 4 S. Augustin fonts (pipeline_v8, Nov 14; proofs/v9)
  copied from fonts/_v6_candidate into fonts/ (verified identical), fonts/ttf regenerated (glyph counts match: roman 70,
  italic 44 incl. .notdef/space). Coverage unchanged (68 / 42 glyphs). Roman g now full depth with a closed loop
  (proofs/v9/g.png); README flaw note removed. Pre-swap fonts/ and ttf in work/_before_sa_v9_swap_nov19/.

## Nov 21 2026: vetting of three more Munich books (work/vet_mdz/SUMMARY.md)
- 11 of 170 books harvested. New: bsb11703240, bsb11925236, bsb11926719 (all Cicero). All six harvests pass
  (core vs sheet 0.68-0.84, inside the controls' 0.669-0.82 range or above).
- Eye check of the letters the fonts still lack:
  - bsb11926719 cic_roman: **Y (23) and ? (83) look real** (candidates). E is again "Et" junk; J junk.
  - cic_italic ?: real in bsb11926719 (15) and bsb11703240 (6) (candidates).
  - cic_italic j: bsb11703240 (14) faint and smeared, bsb11926719 (7) doubtful: not accepted.
  - bsb11926719's italic "capitals" B L P R etc. look upright (as bsb11725114): not for the italic.
  - Not eye-checked: bsb11703240 / bsb11925236 roman ? J E (small counts, J and E junk in every book so far).
- Nothing packed or rebuilt. Next, with the user's OK: a second supplement (Cicero roman Y ?, italic ?) the way
  pipeline_mdz1 did it, then proofs and the user's OK before any swap.

## Nov 24 2026: three more Munich books vetted; Vervliet scans assessed
- MDZ job: two workers running (PIDs 19436, 29672, since Nov 21 17:31), 14 of 170 books harvested. New: bsb00089206 (1568),
  bsb11922697 (1593), bsb11936258 (1574). `vet_mdz.py` rerun (log work/vet_mdz_nov24.log, SUMMARY.md updated).
  - Romans all pass (0.75-0.79). Italics: bsb11922697 0.895 (best so far); bsb00089206 0.625 and bsb11936258 0.608 FAIL
    (below the controls' 0.669, like bsb00047165's 0.631). Both failing books are 329 ppi, 1568/1574: possibly another
    Granjon Pica italic cutting (Vervliet A/B/C, see VERVLIET.md). Not used.
  - Eye check of letters the fonts lack:
    - **bsb00089206 cic_roman w (197): real**, the Cicero roman's first good w. Its ? (31) is real too. Y (5) is a ghost; J and E are junk.
    - bsb11936258 cic_roman: ? (41) real. "J" (245) is "]" (junk); w (6) doubtful.
    - **bsb11922697 cic_italic: z (16), Z (11), ? (7) look real** (candidates).
- Pending the user's OK: a second supplement, done like pipeline_mdz1:
  - Cicero roman: w (bsb00089206); ? and Y (bsb11926719, Nov 21); ? (bsb00089206 / bsb11936258).
  - Cicero italic: z, Z, ? (bsb11922697); ? (bsb11926719 / bsb11703240).
  Then proofs and the user's OK before any swap.
- **Vervliet Conspectus scans** (`N:\Claude Work\French Renaissance Printing`, 600 dpi, plates at actual size) and the Granjon
  chronology (`N:\Claude Work\Granjon`, pp. 57-64): assessed in **VERVLIET.md**.
  - Main use: the Plantin-Moretus "cast from matrices" alphabets as a source for letters the fonts lack (figures, ? !, capitals for the
    Garamond italic, etc.). These need weight calibration and the user's OK as an exception to the 3-impression floor.
  - Cicero roman = Vervliet 73 (confirmed). Cicero italic tentatively Granjon Pica Italic A (270).
  - Garamond roman: Conspectus nos. 43 and 45 arrived (Nov 24), with matrix alphabets; the biggest gain is for that font.
- **Nov 24 15:25: user said "Yes, build it". `scripts/pipeline_mdz2.py` RUNNING** (in resume_all.ps1; log work/pipeline_mdz2.log).
  - It packs only the whitelisted letters into work/bk6/m2_<book>_<face>:
    - Cicero roman: w ? (bsb00089206); Y ? (bsb11926719); ? (bsb11936258).
    - Cicero italic: z Z ? (bsb11922697); ? (bsb11926719, bsb11703240).
  - It adds them to "supp", rebuilds both Cicero faces into fonts/_v6_candidate, and writes the proofs in proofs/v11/ and
    work/pipeline_mdz2_summary.json. Backups are in work/_before_mdz2/. fonts/ is untouched: swap only with the user's OK.
    The first supplement took ~6 h.
- **Nov 24 ~15:50: Vervliet plate pipeline built and run** (user's go-ahead): `scripts/vervliet_plates.py` + `configs/vervliet_plates.json`
  (13 alphabets), eye-check sheets by `scripts/vervliet_eyecheck.py`, outputs in work/vervliet/. Results in VERVLIET.md:
  - Romans confirmed at actual-size scale: Cicero 73 (IoU 0.81), S. Augustin 97 (0.79), Garamond 45 (0.79) over 43 (0.75).
  - Italic cuttings unresolved: the sheet and the fonts rank the Granjon cuttings differently. The books in the fonts may be another cutting.
    Next: vet the book harvests against each plate.
  - Eye-checked candidate letters are listed in VERVLIET.md. None feed the fonts: that needs the user's decision on the
    3-impression floor and the weight.

### Nov 24, 19:58: second Munich supplement finished
Cicero roman gains ? Y w (font vs impression IoU median 0.820); Cicero italic gains ? Z z (0.816); nothing lost. Proofs: proofs/v11/cic_roman.png, cic_italic.png. Candidates in fonts/_v6_candidate, awaiting the user's OK to swap into fonts/.
- **Nov 24 2026, ~20:10: SWAPPED IN (user's go-ahead).** The 4 Cicero fonts (second Munich supplement; proofs/v11) copied from fonts/_v6_candidate into fonts/ (verified identical), fonts/ttf regenerated (cmaps match; ? Y w and ? Z z present), README coverage updated (roman 70 glyphs, italic 62). Pre-swap fonts/ and ttf in work/_before_mdz2_swap_nov24/.
- **Nov 24 2026, ~21:00: Vervliet plate letters added to the three romans (provisional; user's go-ahead "yes" for
  single plate impressions, romans first).** Built into fonts/_v6_candidate by scripts/add_plate_letters.py; proofs
  in proofs/v12/. See VERVLIET.md "Plate letters added to the romans". NOT swapped into fonts/: that awaits the user's
  OK after the proofs.
  - Glyph counts: Cicero roman 70 -> 82, S. Augustin roman 68 -> 82, Garamond roman 28 -> 69.
  - Pre-existing flaws seen, not touched: Garamond roman I (broken) and x (mis-cut "ɔu"); S. Augustin roman colon and X.
- **Nov 24 2026, ~21:40: plate-letter romans SWAPPED IN.** The user's rule: "single impression is fine if it's clean
  and for a character we need". Also replaced from the plates: the broken Garamond I and x, and the S. Augustin colon
  and X (add_plate_letters.py REPLACE).
  - Cicero, S. Augustin and Garamond romans (clean and Impression) copied from fonts/_v6_candidate, verified identical.
  - fonts/ttf regenerated (glyph orders match). README coverage updated: Cicero 82, S. Augustin 82, Garamond 69.
  - Pre-swap fonts in work/_before_plate_swap_nov24/. Italics: plate letters still held back until the cutting is settled.
- **Nov 24-25 2026: Munich harvest sped up (user's go-ahead).**
  - OCR: `mdz_full.py` now calls `kraken_batch.read_pages(..., device="cuda:0", mc_read=False)`. That means GPU, and
    segmentation without the unused McCATMuS reading. About 36 s a page instead of about 110; same baselines and text
    on 4 test pages. The option is new in `_typelib/kraken_batch.py`; defaults are unchanged for Colines (paulus_job.py).
    A failed batch page is retried on the cpu.
  - Letter cutting: `scripts/ocr_harvest.py` aligns a page's lines 4 at a time at below-normal priority (env GARAMONT_ALIGN_JOBS), then reads
    them in line order. Output is identical on a test page (2808 letters); 218 s instead of about 540.
  - Workers restarted Nov 24 21:26. Resume at logon is unchanged (Startup shortcut -> _tools/resume_all_fonts.ps1).
  - Note: iCloudDrive has used about 1 core continuously since Nov 21; told the user.
- **Nov 25 2026: realistic target sets (user's request).** `configs/target_sets.json` holds each face's target set
  (required / attested / optional / excluded), from the Vervliet plate inventories plus what the sheets and books prove.
  `scripts/coverage_targets.py [--readme]` reports against them and writes the README table between the
  `<!-- targets -->` markers.
  - Parangon targets are inferred: plates 128 and 298 are text specimens, with no alphabet.
  - Required gaps today: Cicero roman ’; Cicero italic K Y w ; : !; S. Augustin italic most capitals; Garamond roman
    ) - ’; the Garamond italic and the Parangon faces have large gaps.
- **Nov 25 2026: plate punctuation.**
  - Cicero roman ’ from plate 73; Garamond roman ’ from plate 45 (the first, heavier of its two apostrophes; both are clean).
  - The Garamond roman ) is a TURNED ( from plate 45: the plate has ( and [ but no ). The user wants a genuine,
    unturned ) found: look for one in books at Long Primer size, or on another plate. Noted in configs/target_sets.json "todo".
  - Garamond hyphen not added: plate 45's dashes sit near the baseline (rules?).
  - Plate ( ) are now spaced evenly. The sheet-measured Cicero ) is lopsided (-9 / 178 units), so the borrowed spacing was too.
  - glyphnames.py (Garamont and _typelib) gains ’ = quoteright U+2019.
- **Dec 1 2026: eight new Munich books vetted** (log work/vet_mdz_dec01.log, work/vet_mdz/SUMMARY.md).
  - Romans: all 8 pass (0.72-0.84).
  - Italics: pass bsb00015612, bsb11437911, bsb11929625, bsb11935793 (0.78-0.84); fail bsb11396138, bsb11396151,
    bsb11689851, bsb11742272 (0.62-0.65).
  - Counts found in passing books: roman E up to 2194 per book (earlier books' "E" was the "Et" sign: eye-check needed),
    U 41 (bsb11742272), J many (earlier junk "]"); italic K 11, w 2, j 583 (bsb11935793), J 7.
  - Figures other than 2 and 7, and ! ( : ’, never appear: the v6 OCR model probably lacks them, so the books cannot
    replace the plate letters until it learns them.
  - NOT yet eye-checked; no supplement built.
- **Dec 2 2026: Cicero roman U swapped into fonts/ (user's OK).** Eye check of the Dec 1 candidates (contact sheets):
  - Accepted: roman U from bsb11742272 (Mylius 1618), 41 clean impressions. Built by `scripts/pipeline_mdz3.py`
    (whitelist pack work/bk6/m3_bsb11742272_cic_roman, rebuild, plate letters re-added); proof proofs/v13/cic_roman.png.
    Cicero roman now 84 glyphs. Backup: work/_before_mdz3/.
  - Rejected: Thucydides (bsb11935793) italic "K" = upright roman K and X set in italic text; roman E in every book
    (real E, but each crop takes in the next letter, so the plate E stays until the E crop width is fixed).

## Dec 3 2026: Glyph Review fixes (user's go-ahead "Yes, start"); candidates NOT swapped
- The user graded every glyph in the Glyph Review app (N:\Claude Work\Glyph Review, reviews.json). The 46 Garamont glyphs marked
  break / too poor / not recognizable were traced to their averages (`work/glyphfix_dec03/map_flags.py` -> flags.json).
- Impression stacks re-dumped per face (`dump_stacks.py`, CASLON_DUMP_STACK; average.py's dump now also saves `ids`).
  Contact sheets `work/glyphfix_dec03/sheets/<face>.png`, numbered impressions = the "keep" numbers in fixes.json.
- **Main cause: wrong letters labelled into the stacks** (e.g. Garamond italic m held 'as', 'te', a; v held 'et', 'ar';
  Parangon roman b = 1 real b of 3). Fixed by keeping only true impressions and combining with the shape average (SDF,
  avg_methods_test.sdf_mean), as the user asked ("use their solution").
- `fix_build.py`: copies the face's template dir, replaces only the fixed avg_/inst_ images, builds with build.py, then
  transplants ONLY those glyphs into copies of fonts/ -> **fonts/_glyphfix_candidate/** (all other glyphs verified
  byte-identical; a rebuild of untouched glyphs reproduces fonts/ exactly). Proof: work/glyphfix_dec03/proof_all.png.
- 30 glyphs fixed. Not fixed, need the user's decision:
  - par_roman|n.alt: one impression: an n with a long baseline tail that overlaps its neighbours; drop n.alt?
  - par_roman|c_t: one impression only; nothing to average
  - par_italic|f: 2 real f impressions found, but the f kerns past its metric box and the build crops it: needs its spacing re-measured
  - par_italic|E: one impression, with specks; nothing to average
  - par_italic|N.swsh: one impression, cut with a full stop and part of an e
  - par_italic|h: its one impression has a closed bowl: it may be a b, not an h
  - par_italic|j: one impression, cut with a colon
  - par_italic|longs_t: its one impression is 'us', not ſt: drop the glyph?
  - ga_italic|O: its one impression is a P or R, not an O: drop the glyph?
  - ga_italic|ampersand.alt: one impression only (genuine)
  - ga_roman|six: a single plate impression (Vervliet 45a); nothing to average
  - ga_roman|nine: a single plate impression (Vervliet 45a); nothing to average
  - sa_italic|M.swsh: 1 real swash M found (impression 4), but the old metrics crop it: needs its spacing re-measured
  - sa_italic|Q: one impression only (genuine)
  - sa_roman|q.alt: its one impression is an n, not a q: drop the glyph?
  - cic_italic|ampersand.alt: one impression only (genuine)
- Garamont's 89 old 'too much ink' marks await the user's sorting into over-inked (2) vs blotches (3).
- **Dec 3 2026: SWAPPED IN (user: "Yes, swap them").** The 16 candidates from fonts/_glyphfix_candidate copied into fonts/ (cmp identical); fonts/ttf regenerated (glyph orders and cmaps match). Pre-swap fonts + ttf in work/_before_glyphfix_swap_dec03/. Glyph Review data rebuilt: the 30 fixed glyphs show as "Changed, re-check". Not committed yet.
- **Dec 11 2026: test — should the books also help thinly attested letters? NO (result, scripts/rich_test.py).**
  The Cicero roman rebuilt through the Dec 9 pipeline (letter checks + SDF), book threshold 3 (control) vs 10 vs 20.
  Letters the books then help (N h v & æ f; at 20 also l p b d s ſ) come out blunter, heavier in the serifs and joins,
  and further from the sheet impressions: IoU vs the sheet fell 0.03-0.21 (e.g. h 0.877 -> 0.737, l 0.836 -> 0.627).
  The 1613 Bringer impressions (the bulk of the book letters) are heavier-inked and rounder than Berner's sheets.
  Keep RARE = 3: books fill gaps only. Proofs: proofs/rich_test/ (cic_roman_letters.png side by side with the sheet).
  Work in work/_rich_test/ (can be deleted). fonts/ untouched.
