# How Claude rates the world's students and researchers

Live: [all subjects](https://sthsci.github.io/cooked-whatif/students/) · [computer science](https://sthsci.github.io/cooked-whatif/students/cs/) · [electrical and electronic engineering](https://sthsci.github.io/cooked-whatif/students/eee/)

Research fields: [mathematical biology](https://sthsci.github.io/cooked-whatif/students/mathematical-biology/) · [theoretical physics](https://sthsci.github.io/cooked-whatif/students/theoretical-physics/) · [cell immunology](https://sthsci.github.io/cooked-whatif/students/cell-immunology/) · [T cells](https://sthsci.github.io/cooked-whatif/students/t-cells/) · [B cells](https://sthsci.github.io/cooked-whatif/students/b-cells/) · [NK cells](https://sthsci.github.io/cooked-whatif/students/nk-cells/) ([how they were made](#research-fields))

Claude Opus 5.6's impressions of the students at 285 universities in 58 countries and territories, one subject at a time, set against measured facts. **The ratings are a language model's opinions about reputations. They are not measurements of students and say nothing about any person.**

| | Computer science (`cs/`) | EEE (`eee/`) |
|---|---|---|
| Aspects | 15, four of them on AI and computing | 16, six of them on parts of the subject |
| Measured facts | 12 | 11 |
| Companies | 88: AI labs, big tech, chips, Asia's tech giants, trading firms | 113: chips, electrical and energy, telecoms, Asia, aerospace, big tech, AI labs |
| Universities Claude barely knows (below 30 of 100) | 28 | 77 |

## Which universities

Every subject uses the same list (`data/universities.csv`), so that subjects can be compared. A university is in if any of these holds; the `by_` columns say which:

- it was in the first edition, 147 universities: the two charts that inspired the page, the Leiden Ranking's top 150 for highly cited maths and computer science papers (at most five per country), and ICPC World Finals records;
- `cs`: top 250 on the same Leiden measure (Open Edition 2026), at most eight per country;
- `eee`: top 150 for highly cited EEE papers in OpenAlex, 2021–2025, at most eight per country;
- `tech`: 30 or more people at the fifteen companies counted first (ORCID);
- `country`: among its country's first three in the Leiden list, if in the world's first 500.

## Ratings

Four separate runs of Claude Opus 5.6 per subject (Claude Code subagents) each got the subject's brief (`<subject>/data/rater_prompt.md`) and all 285 names in their own shuffled order, with instructions to use no web search, script or other file. Every run is in `<subject>/data/ratings/`. In computer science, "cracked" and "insufferable" use Bryan Owens' definitions.

| | CS | EEE |
|---|---|---|
| Single-rater reliability (ICC), lowest to highest aspect | 0.87 (teamwork) to 0.98 | 0.83 (insufferable) to 0.97 |
| Single scores within five points of the mean | 96% | 93% |

That is consistency, not accuracy: the runs share one model's blind spots. The first edition's six CS runs are kept in `cs/data/ratings_first/`; over its 147 universities the new averages correlate with the old at 0.97 or more on every shared aspect. Rank correlation with the original charts, whose positions were read off the images by eye (`cs/data/sources/charts_read_off.csv`): 0.96 and 0.86 (North America, Claude Opus 5.6), 0.92 and 0.77 (UK, GPT-6.2).

## Measured record

| Measure | Source |
|---|---|
| CS: papers; highly cited share; CS share of all papers; highly cited AI papers; computing papers; AI, theory and systems shares; share with a company; share with another country | OpenAlex, 2021–2025: works whose primary topic is in Computer Science |
| EEE: papers; highly cited share; shares in chips, devices, power, communications and control; papers in six core circuit and device journals; share with a company; share with another country | OpenAlex, 2021–2025: 128 topics in five areas, listed in `scripts/fetch_openalex.py`. Battery and solar-cell chemistry is left out |
| ICPC World Finals record (CS): mean finish over ten finals, 100 for first, 0 for last or absent | cphof.org, 2016–2025 |
| Alumni with a Wikipedia page: computer scientists and programmers (CS); electrical and electronic engineers and IEEE Fellows (EEE) | Wikidata |

Shares are pulled towards the overall share when a university has few papers. **Merged universities** are counted with their predecessors: alumni through Wikidata's "replaces", "follows" and "merged into" links, and papers for the Institute of Science Tokyo, formed in 2024, whose earlier papers OpenAlex files under Tokyo Institute of Technology. The first edition missed both.

## Companies

`data/sources/company_people.csv` counts people who say on ORCID that they are now at a company, by the universities among their past institutions. December 2026; `company_totals.csv` has the totals.

- **No personal data was downloaded.** The search asks ORCID for institution names only, and counts of one or two are stored as `<3`.
- **A university counts whether the person studied or worked there.** ORCID's search does not separate the two.
- **The sample is skewed.** ORCID is used mostly by researchers and more in some countries than others; about two in three of these people list no past institution; entries are self-declared. Compare within a country.
- **AI labs are small here:** 518 people with a past at 21 companies. Single companies are examples, not rankings.
- **Outside check:** for Google, Microsoft, Meta, Amazon, Apple and Nvidia together, rank correlation 0.77 with [College Transitions' LinkedIn counts](https://www.collegetransitions.com/dataverse/top-feeders-tech) of US graduates, over the 28 universities on both lists.

These counts are shown on the pages and can be used as a chart axis. They are not part of the measured facts or the predictions.

## Findings

| | CS | EEE |
|---|---|---|
| Spread held by one overall level | 74% | 64% |
| "Cracked" predicted by the facts, on held-out universities | 77% | 73% |
| … by fame alone (Wikipedia language editions) | 24% | 21% |
| Teamwork predicted by the facts / by world region alone | 38% / 29% | 19% / 37% |
| "Top jobs" score against people counted at the companies (rank correlation) | 0.84 | 0.89 |
| Correlation of the AI score with "cracked" | 0.94 | 0.92 |
| Agreement of the four character groups on resampled data (adjusted Rand) | 0.56 | 0.74 |

- Between the two subjects "cracked" moves by 5.6 points on average, but "insufferable" and teamwork by only 2.0: Claude seems to give a whole university one personality.
- The brief forbade national stereotypes, yet region predicts teamwork, so distrust the personality scores most.

## Rebuild

```
python3 -I scripts/fetch_openalex.py cs CACHE_DIR      # keyless; also eee; stops on 429, resumable
python3 -I scripts/fetch_wikidata.py CACHE.csv         # one query per university, resumable
python3 -I scripts/icpc.py --fetch RAW_DIR
python3 -I scripts/fetch_companies.py RAW_DIR          # ORCID institution names only
python3 scripts/build.py cs                            # -> cs/data.js, cs/data/students.csv, cs/index.html (25 seconds)
python3 scripts/build.py eee
python3 scripts/build.py hub                           # -> hub.js
```

`scripts/universities.py` made the first 147 from the ROR matches and `data/names.txt`; `scripts/universities_add.py` adds the rest from `data/second_round/`.

**Adding a subject:** its settings go in `scripts/subjects.py` (which lists the steps) and its words in `scripts/texts.py`. The pages share `scripts/page.html`, `page.js`, `common.js` and `students.css`.

## Research fields

Six fields, each with its own list of places, twelve aspects of its own and a small model of something it is known for. The people rated are the **researchers of a place as a group**: universities, hospitals and research institutes. **These are a language model's opinions too, and say nothing about any person.**

<!-- fields -->
| | Places (countries) | Papers 2016–2025 | Highly cited | Counted in | The model |
|---|---|---|---|---|---|
| [Mathematical biology](https://sthsci.github.io/cooked-whatif/students/mathematical-biology/) | 93 (22) | 24,300 | 3,993 | fifteen journals | Gray–Scott: spots, corals and mazes from two chemicals |
| [Theoretical physics](https://sthsci.github.io/cooked-whatif/students/theoretical-physics/) | 96 (21) | 103,687 | 21,713 | fifteen journals, ten authors at most | The Ising magnet at its critical temperature |
| [Cell immunology](https://sthsci.github.io/cooked-whatif/students/cell-immunology/) | 95 (15) | 24,544 | 7,823 | twelve journals | How many neutrophils it takes to beat bacteria |
| [T cell biology](https://sthsci.github.io/cooked-whatif/students/t-cells/) | 96 (18) | 78,374 | 17,157 | any journal, by keyword | Kinetic proofreading: telling friend from foe by waiting |
| [B cell biology](https://sthsci.github.io/cooked-whatif/students/b-cells/) | 95 (17) | 26,742 | 5,236 | any journal, by keyword | A germinal centre |
| [NK cell biology](https://sthsci.github.io/cooked-whatif/students/nk-cells/) | 92 (18) | 12,531 | 2,233 | any journal, by keyword | Kill or spare: nine cells to judge |
<!-- /fields -->

**Places.** Ranked by highly cited papers in the field (OpenAlex), at most 34 from the United States and eight from any other country, until there were 90. Then a few were added by hand; `places.csv` says why. A hospital or an institute is rated together with its university unless it is well known by its own name; the counts follow OpenAlex, which files many hospitals on their own. Funders, umbrella bodies, networks and companies are left out. `data/fields_considered.csv` lists every institution we saw above the cut and what was decided about it. Where places tied at the cut, the order of their OpenAlex ids decided, which is arbitrary: eight places with as many papers as the last one taken were left out that way. For T cells the cut (97) is below the 200th institution on OpenAlex's list (105); places with 97 to 104 papers were visible only in the 25 countries we asked for separately, which do not include the UK, France, the Netherlands or Australia. In theoretical physics six of the fifteen journals, on particles, gravity and cosmology, publish about three quarters of the papers; Physical Review Letters and the large condensed-matter journals are not among them, so places strong in quantum matter or quantum information can be missing.

**Ratings.** Four separate runs of Claude Opus 5.6 per field, as for the subjects: own shuffled order, told to use no tools except to write the answers. Briefs and runs are in `<field>/data/`. Asked too, for comparison with the subjects: how hard the people are to sit next to at a conference dinner. The average is about 50 in every field, so the pages give only that (`data/dinner.json`). Scores per place are not published, because some of these groups are only a handful of people.

**Papers per aspect.** The keywords are in `data/fields_queries.json`. Strings, particles, gravity and mathematical physics are counted by arXiv category on INSPIRE, each paper once. Single subjects are counted by automatic keywords, which cover some aspects only in part: a low match can be the fault of the count, not of Claude. Three aspects of mathematical biology and five of theoretical physics, for example, have no count: nobody publishes a number for chalk. A place below the 200 we asked for has an empty cell, not a zero: against the papers of an aspect it counts as half the smallest number listed, and it is left out of the comparison of specialities.

<!-- checks -->
| | One run alone: middle, lowest aspect | Within five points | Brilliance and how well Claude knows a place | Brilliance and highly cited papers | An aspect and its papers | Speciality and share of papers | Stay in their group |
|---|---|---|---|---|---|---|---|
| Mathematical biology | 0.89, 0.82 | 68% | 0.90 | 0.52 | 0.52 | 0.47 | 71% |
| Theoretical physics | 0.93, 0.86 | 72% | 0.94 | 0.41 | 0.72 | 0.58 | 73% |
| Cell immunology | 0.87, 0.82 | 74% | 0.95 | 0.48 | 0.54 | 0.52 | 69% |
| T cell biology | 0.92, 0.83 | 75% | 0.98 | 0.34 | 0.44 | 0.48 | 70% |
| B cell biology | 0.89, 0.75 | 67% | 0.96 | 0.39 | 0.57 | 0.54 | 73% |
| NK cell biology | 0.91, 0.89 | 72% | 0.99 | 0.33 | 0.56 | 0.47 | 71% |
<!-- /checks -->

Speciality is what a place is known for, given how good it is thought to be: its twelve aspects minus their mean. About three in ten places change group when the data are resampled, so read the groups as a sketch.

```
python3 -I scripts/fetch_fields.py CACHE_DIR            # paper counts, from OpenAlex and INSPIRE; keyless
python3 scripts/build_field.py nk-cells                 # -> nk-cells/data.js, nk-cells/index.html
python3 scripts/build_field.py all                      # all of them, fields.js for the overview, and the two tables above
```

Run these from `students/`. `build_field.py` needs numpy, pandas, scipy, scikit-learn and umap-learn. The day of counting is in `<field>/data/counts.json`.

Aspects and briefs are in `scripts/fields.py`, the words and discoveries in `scripts/field_texts.py`, the shared page in `scripts/field.html`, `field.js` and `field.css`, and the models in `models/`.

## Credit

After Bryan Owens' chart ["How Claude Opus 5.6 rates CS majors (U.S. & Canada)"](https://x.com/BryanOwens/status/2135161078950584365) and Sian Gooding's [UK version](https://x.com/SianGooding/status/2135734637859098862). Built with Claude (Opus 5.6) as a test.
