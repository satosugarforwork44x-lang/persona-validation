# Journey assumptions and sources

`journey_sim.py` writes this table at the top of every report. Change values in the spec; never delete the "status" column.

| Assumption | Default | Source / status |
|---|---|---|
| Reading speed (Japanese, silent) | 300–1,200 characters/min, mode 653 | Kobayashi & Kawashima 2018 (200 university students) |
| Reading speed (English) | 200–400 words/min, mode 238 | Brysbaert 2019 meta-analysis (190 studies, 18,573 participants) — not in the attached sources; check before relying |
| Readability of text | Flesch Reading Ease for English text | Flesch 1948. Use a language-appropriate measure for other languages |
| Share of a page actually read | 20% typical, at most 28% | Nielsen 2008 (45,237 page views) |
| Share of question text read | 70% | assumption |
| Seconds to answer one question | 6 (desktop) / 8 (phone) | assumption |
| Tolerated questionnaire length | median 20 min upper limit; ideal 10–15 min | Revilla & Höhne 2020 (about 3,900 people, Germany) |
| Drop-out per question | 0.2% per question; × 2.6 on phones | direction: Peytchev 2009; phone factor from a multi-country survey (ESS); size is an assumption |
| Leaving in the first 10 seconds | 30% general visitors, 15–20% people with a stake, 12% professionals; halved if the goal word is visible on the first screen | direction: Liu, White & Dumais 2010 (205,873 pages; negative ageing of dwell time); sizes are assumptions |
| Phone share | 70% | assumption — replace with your own data |
| Auto-translation | reading speed × 0.5, read share × 0.7 | assumption |
| Second-language reading | speed × 0.6, read share × 0.8 | assumption |
| Personality effects | patience × (1 + 0.10·C − 0.10·N), read share × (1 + 0.10·O) | assumption (see `personality.md`) |
| Returning later to resume | 30% | assumption |
| Exploring menus when no link names the goal | 60% follow the shortest menu path | assumption (`explore` in journey_sim.py) |

## How to report

- Put the table first. Say "estimate, not measurement".
- Compare designs with the same assumptions; absolute numbers are less trustworthy than differences.
- Run a sensitivity check: set every "assumption" row to a lower and a higher value and show whether the ranking of designs changes.
- Random draws: use a fixed seed per persona id, so adding personas does not reshuffle the others (see `pitfalls.md`).
