# How Claude rates the world's students

Live: [all subjects](https://sthsci.github.io/cooked-whatif/students/) · [computer science](https://sthsci.github.io/cooked-whatif/students/cs/) · [electrical and electronic engineering](https://sthsci.github.io/cooked-whatif/students/eee/)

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

## Credit

After Bryan Owens' chart ["How Claude Opus 5.6 rates CS majors (U.S. & Canada)"](https://x.com/BryanOwens/status/2135161078950584365) and Sian Gooding's [UK version](https://x.com/SianGooding/status/2135734637859098862). Built with Claude (Opus 5.6) as a test.
