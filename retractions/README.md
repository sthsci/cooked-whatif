# Retraction index

Live: [sthsci.github.io/cooked-whatif/retractions](https://sthsci.github.io/cooked-whatif/retractions/)

How many of each university's papers were retracted, and why, for 3,401 of the 3,793 universities on the [atlas](../world/README.md#every-university-on-one-map). **A retraction names a paper, not a guilty university**: papers have authors at several places, and notices often do not say who was at fault.

## What is counted

| | |
|---|---|
| Papers | Articles and reviews published 2015–2024, from [OpenAlex](https://openalex.org) (CC0), December 2026: 56,610,139 worldwide |
| Retracted | Those OpenAlex marks as retracted: 54,372 (9.6 per 10,000). Where the Retraction Watch database lists more for a university (39 of them), its count is used |
| Reasons | [Retraction Watch database](https://gitlab.com/crossref/retraction-watch-data) (Center for Scientific Integrity, open through Crossref), copy of 22 December 2026: 39,769 papers |
| University | Every university among a paper's affiliations counts it once, with its hospitals and institutes as OpenAlex files them and the universities it replaced |

Left out: conference papers and book chapters; corrections and expressions of concern; for the reasons, also 1,481 papers withdrawn only over a publisher's mistake or replaced by a corrected version. The 176 papers with a false or forged affiliation count for no university.

**No personal data.** The Retraction Watch file names authors, so it is not in this repository. Only its institution, country, publisher, date, type, DOI and reason columns were read, and only counts per university are published. The DOIs were looked up in OpenAlex to find each paper's institutions.

## One group, or all over the place?

A rate says how often a university's papers are withdrawn, not whether they come from one group or from the whole
place. [`world/scripts/retraction_authors.py`](../world/scripts/retraction_authors.py) reads the retracted papers
themselves from OpenAlex and measures, for each university, what share of them have at least one of its five
most-retracted authors on them. 859 universities qualify, and across them the median share is 29%: a quarter to a
third of a university's retractions involve its five busiest names, and the rest are spread across everyone else.

The share falls with size by itself, since the more retractions a university has the harder it is for any five
people to be on many of them, so the page draws the share usual at each size (71.9 - 23.9 x log10 of the papers,
fitted over the 859, residuals about 16 points wide) and what it asks you to read is the distance from that line.
Concentration and the rate itself are barely related (Spearman 0.07): a high rate does not mean one group.

**Still no personal data.** OpenAlex returns author names; they are dropped as each page arrives and only the
pseudonymous author id is kept, inside the build, to tell one author from another while counting. The published
file [`world/data/retraction_authors.csv`](../world/data/retraction_authors.csv) has one row per university and
none for a person: its retracted papers, how many of its authors wrote them, and the shares the busiest one and
the busiest five are on. A university appears only with at least 20 such papers and at least 10 authors, and the
shares are whole numbers, so none of them can be read back to an individual. The cache of pages, which holds those
ids, stays outside the repository. Naming researchers is left to [Retraction
Watch](https://retractionwatch.com), who do that work with an editorial process and a right of reply.

## Reasons

Retraction Watch gives each paper one or more of about a hundred reasons. They are grouped into five (`GROUPS` in [`world/scripts/retractions.py`](../world/scripts/retractions.py)); a paper can be in several.

| Group | Papers |
|---|---|
| Paper mills, computer-made text, fake or doubtful peer review | 22,757 |
| Fake, manipulated or unreliable data and images | 9,316 |
| Plagiarism and duplication, one's own work included | 6,896 |
| Ethics, consent and authorship | 6,581 |
| Honest error | 2,846 |
| Only reasons too general to group | 1,854 |

11,244 of the papers were in Hindawi journals, which withdrew them in bulk after a fake-review scandal; a switch on the page leaves them out.

## The index

One retracted paper at a small university would otherwise put it at the top. So the number retracted is modelled as Poisson with mean papers × rate, and the logs of the rates as normally spread across universities. The middle and width of that spread are fitted to all universities at once (maximum likelihood), for each reason, with and without Hindawi. The index is the posterior median, and the range shown is the middle 90%. The typical rate is 8.3 per 10,000, with a spread of 1.3 in log units. A gamma spread, the usual choice, fits much worse (log-likelihood −12,039 against −11,788). It is the same kind of model as Sanity's for gene counts (Breda, Zavolan & van Nimwegen, *Nature Biotechnology*, 2021), so the log rates and their error bars can go into the atlas's [Bonsai tree](../world/README.md#every-university-on-one-map). Universities with fewer than 500 papers get no rate.

## Checks

- **Are the marked papers really retracted?** In a random sample of 590 papers OpenAlex marks, 72% were in Retraction Watch and 19% more say "retracted" in their title; 5% say "withdrawn", mostly accepted papers pulled before publication, and 3% carry no mark. Of 100 random papers from Retraction Watch, OpenAlex marks all 100.
- **Do the two sources agree?** Retraction Watch lists 67% of the retractions counted here. Its totals put universities in nearly the same order: rank correlation 0.97 for counts, and 0.96 for rates at universities with 5,000 papers or more.
- **Are papers given to the right university?** For 23,377 papers the universities are OpenAlex's. 575 that it lacks, or has without institutions, were matched by name. Where both ways could be used, 89% of the matches by name agreed with OpenAlex, and about 45 read by eye were all right.
- **Does the model fit?** It expects 489 universities with no retraction; 540 have none.

## Read with care

- Publishers differ widely in how hard they look, and fields in how often papers are checked. The rates are not adjusted for a university's mix of fields.
- Reasons are known for about two thirds of the retractions, so the rates by reason are on the low side. For 489 universities (the 369 added on 29 December 2026, and the 120 in Japan and Switzerland added four days earlier) the reasons have not been read yet; the page says so, and leaves them out of the rates by reason.
- At a small university one author can account for most of the retractions.
- Recent papers have had less time to be retracted.
- A low rate can mean careful work, or that nobody has looked. A university that investigates its own papers can end up with more retractions, not fewer.

## Rebuilding

```
python3 -I ../world/scripts/fetch_papers.py ROR_DIR CACHE                        # papers and retracted papers per university (OpenAlex)
python3 -I ../world/scripts/link_retractions.py RETRACTION_WATCH.csv CACHE       # each retracted paper's institutions (OpenAlex)
python3 -I ../world/scripts/retractions.py RETRACTION_WATCH.csv ROR_DIR CACHE/links.json   # reasons per university: world/data/retractions.csv
python3 ../world/scripts/retraction_index.py                                     # world/data/retraction_index.csv, world/retractions-data.js
```

`RETRACTION_WATCH.csv` is the database file, and `ROR_DIR` holds one [ROR](https://ror.org) record (CC0) per university; keep both outside the repository. The page's script (`page.js`) repeats the index's sums in the browser for every reason, with and without Hindawi.

Not affiliated with Retraction Watch, Crossref, OpenAlex or any university. Built with Claude (Opus 5.6) as a test.
