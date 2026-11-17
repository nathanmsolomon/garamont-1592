# Prompt for the next Garamont session (written Nov 11 2026, 07:00)

Paste this into a new Claude Code session opened in `N:\Claude Work\Garamont` (or keep using the current one):

---

Continue the Garamont revival. Read HANDOFF.md's top "START HERE" block first.
Machine time is cheap and your time is not: don't babysit jobs.

1. Run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\resume_all.ps1`. It restarts anything a reboot stopped.
2. If `work/pipeline_v7_summary.json` exists:
   - show me `proofs/v7/*.png` and `proofs/v7/fixed_letters.png`;
   - ask for my OK before copying the three rebuilt fonts from fonts/_v6_candidate into fonts/;
   - after that, run make_ttf.py and update the README coverage and defects list.
3. Report MDZ progress from `work/mdz_full_status.json` in one line. When enough MDZ books are harvested, propose how
   to vet them (their letters against the sheet's) before any feed the fonts.

Leave alone: the Garamond and Parangon italics, which are TIFF builds, and Garamont_tiff/, which is reference only.
Installs and caches go on N:, never C:. Stop only processes you started.
