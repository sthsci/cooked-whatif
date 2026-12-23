# How Claude rates the world's CS students

Live: [sthsci.github.io/cooked-whatif/cs](https://sthsci.github.io/cooked-whatif/cs/)

Claude Opus 5.6's impressions of the computer science students at 147 universities in 38 countries and territories, on twelve aspects, set against ten measured facts. **The ratings are a language model's opinions about reputations. They are not measurements of students and say nothing about any person.**

## Which universities

A university is in if any of these holds (`data/universities.csv` says which):

- it is in one of the two charts that inspired the page (59);
- it is among the top 150 worldwide for highly cited maths and computer science papers in the Leiden Ranking Open Edition 2026, at most five per country, with Hong Kong and Macau counted separately (57);
- it won at least two medals in, or reached at least seven of, the ten ICPC World Finals of 2016–2025 (58).

## Ratings

Six separate runs of Claude Opus 5.6 (Claude Code subagents) each got [the same brief](data/rater_prompt.md) and all 147 names in their own shuffled order, with instructions to use no web search, script or other file. Every run is in `data/ratings/`. "Cracked" and "insufferable" use Bryan Owens' definitions. Single-rater reliability (ICC) runs from 0.90 (teamwork) to 0.98; 96% of single scores are within five points of the mean. That is consistency, not accuracy: the six runs share one model's blind spots.

Rank correlation with the original charts, whose positions were read off the images by eye (`data/sources/charts_read_off.csv`): 0.98 and 0.85 (North America, Claude Opus 5.6), 0.94 and 0.79 (UK, GPT-6.2).

## Measured record

| Measure | Source |
|---|---|
| CS papers; highly cited share; CS share of all papers; AI and vision, theory and systems shares; share with a company; share with another country | OpenAlex, 2021–2025: articles, reviews, conference papers and book chapters whose primary topic is in Computer Science |
| ICPC World Finals record: mean finish over ten finals, 100 for first, 0 for last or absent | cphof.org, 2016–2025 |
| Computer scientists, programmers and software developers educated there who have a Wikipedia page | Wikidata |

Shares are pulled towards the overall share when a university has few papers. Codeforces was tried and dropped: only 30% of active users name an organisation, most of them in India, so counts would measure who fills in the field.

## Findings

- One overall level holds 72% of the spread in the twelve ratings.
- The ten facts predict 77% of the "cracked" score on held-out universities. Fame (Wikipedia language editions) predicts 21% alone and adds nothing to the facts.
- The facts predict 27% of the teamwork score; world region alone predicts 33%. The brief forbade national stereotypes, so this is worth distrusting.
- How well Claude says it knows a place correlates 0.88 with "cracked" and 0.95 with top jobs: a halo.
- With the overall level removed, k-means finds four soft groups (silhouette 0.19, mean refit agreement 0.63 adjusted Rand).

## Rebuild

```
python3 -I scripts/fetch_openalex_cs.py             # five keyless requests per university; stops on 429, resumable
python3 -I scripts/fetch_wikidata_alumni.py         # one query per university, resumable
python3 -I scripts/icpc.py --fetch RAW_DIR
python3 scripts/build.py                            # -> data/cs_students.csv and cs.js, about 15 seconds
```

`scripts/universities.py` turns the ROR matches and `data/names.txt` into `data/universities.csv`.

## Credit

After Bryan Owens' chart ["How Claude Opus 5.6 rates CS majors (U.S. & Canada)"](https://x.com/BryanOwens/status/2135161078950584365) and Sian Gooding's [UK version](https://x.com/SianGooding/status/2135734637859098862). Built with Claude (Opus 5.6) as a test.
