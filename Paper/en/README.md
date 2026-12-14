# English draft (arXiv / SE conference)

Working English version of the final paper (canonical source: `../../final/PAPER_ReStep_final.md`).

## Build

Use **XeLaTeX** (needed for the Vietnamese author names):

```bash
latexmk -xelatex main.tex
# or:
xelatex main && bibtex main && xelatex main && xelatex main
```

Output: `main.pdf`.

## Status / to finish before submission

- [ ] Fill advisor name and the 7 student IDs on the title page.
- [ ] Verify every entry in `refs.bib` against its source; add the advisor-suggested 2026 works only after checking the originals (see `../../Reference/README.md`).
- [ ] Add figures (engine pipeline, PRISMA flow) — see `../../final/ReStep_Engine_Pipeline.png`.
- [ ] KB11 (other models) has not been run; the paper says so. To add it, run `restep_work/run_kb7_models.sh` and report the measured table (see `../../final/DATA_AVAILABILITY.md`).
- [ ] Optional: switch to the target venue's class (IEEEtran / acmart) once chosen.

All numbers here are transcribed from the verified final version; if you change a number, change it in `final/` first and keep the two in sync.
