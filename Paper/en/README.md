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

- [x] Title page: the advisor and student IDs are listed only on the essay cover, not in the paper (20/12).
- [ ] Verify every entry in `refs.bib` against its source; add the advisor-suggested 2026 works only after checking the originals (see `../../Reference/README.md`).
- [ ] Add figures (engine pipeline, PRISMA flow) — see `../../final/ReStep_Engine_Pipeline.png`.
- [x] KB11 (other models) was run on 200 Move items, arms Acand and C; numbers come from `restep_work/kb11_table.py` (see `../../final/DATA_AVAILABILITY.md`).
- [ ] Optional: switch to the target venue's class (IEEEtran / acmart) once chosen.

All numbers here are transcribed from the verified final version; if you change a number, change it in `final/` first and keep the two in sync.
