# IPO Watch - lessons (cross-project rows from the F&O study, 10 Dec 2026)
Project history of fixes lives in CLAUDE.md and ROADMAP.md; this file holds rules with guards. Full source: arthurstrikes/nse-data FO_LESSONS.md and docs/RELEASE_CHECKLIST.md.

| ID | Lesson | Guard for IPO Watch |
|---|---|---|
| X1 | A read-back check proves image == data file, not data file == truth | Keep figures coming only from the parsed dataset (already true); never hand-type a figure into a template |
| X2 | No share-ready text before data checks are final | Failure notices say "nothing was guessed"; manual re-runs replace, never patch, a sent report |
| X3 | Ask the delivery channel for every new automation | Do not copy IPO Watch's Telegram path into other projects by default |
| X4 | Every owner correction becomes a lessons row with a guard, same turn | Add rows here; promote repeats to claude-playbook GLOBAL_RULES |
| X5 | Parallel agents in one checkout: commit only named paths | `git add <paths>`, never `git commit -a` |
