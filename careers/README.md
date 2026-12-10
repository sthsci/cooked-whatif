# Career paths: where life-science PhDs go (pilot)

A pilot map of academic careers. It takes researchers whose first life-science paper came out between 1999 and 2008, and guesses from their publications alone where they did their PhD, where they went for a postdoc, and where (if anywhere) they first ran a group of their own. The results are shown by region, for one university in each of eight regions, and as a map of moves between countries and between institutions. The guesses are checked against the job titles that some of the same people list in ORCID.

Part of a site after the chart **“你的大学要凉了吗？” by @lesliedqbb** and **“How cooked is your job?” by @Ananth7e**. Built with Claude (Opus 5.5) as a test. Not affiliated with or endorsed by either author, or by any university or data provider.

## Who is in it

- **Global sample.** 3,600 journal articles were sampled at random from OpenAlex (`sample=200`, seeds 1–18). Each was published 2002–2007, has 2–15 authors, and has a primary topic in OpenAlex's Life Sciences domain (molecular biology, genetics, immunology, microbiology, neuroscience, pharmacology, agricultural and biological sciences).
- **Focus universities.** A further 400 such articles were sampled from each of Imperial, Harvard, Karolinska, Peking, NUS, Toronto, Melbourne and the Hebrew University of Jerusalem, keeping those whose first author was at that university.
- **Who was kept.** The first authors whose first affiliated paper came at most three years before the sampled one, so most were PhD students or new postdocs at the time.

The regional figures use the global sample only.

## Measures

For each person, `fetch.py` collects every journal article and review in OpenAlex with at most 30 authors. Each paper's institutions are mapped to:

- a university of this site, by ROR, or the closest parent in OpenAlex's lineage (so Harvard Medical School counts as Harvard);
- else a research organisation from `../research/` (so every Max Planck institute counts as the Max Planck Society);
- else the top of the lineage.

Universities and organisations win over hospitals and companies on the same paper. `build.py` then infers each stage:

| Stage | Rule |
|---|---|
| PhD | the institution of the first four years of papers, with first-author papers counting double |
| Postdoc | the first institution within eight years that takes over from the PhD one and holds for the next publishing year, up to the PI stage; the PhD institution itself for people who stay |
| PI | the first year, at least 5 years after the first paper (`PI_MIN_GAP`), that opens a three-year window with at least 2 last-author papers (`PI_MIN_L`) and no more first- than last-author papers. The PI institution is the one on those last-author papers. This dates a group's first papers, which trail its start: in the ORCID check, job titles start a median of 2 years earlier |
| Stopped publishing | no paper since 2021, and no PI stage |
| Dropped | people with 2 or more last-author papers in their first three years (already senior), more than 25 papers a year early on (likely merged identities), or no institution on their early papers |

Last author = head of the lab holds in the life sciences. It would not work in fields with alphabetical author lists.

## Statistics

- **Shares** come with 95% Wilson intervals.
- **PhD region by PI region** is compared with independence (row total × column total ÷ all).
- **Return test.** Among PIs whose postdoc was outside their PhD region, it counts how many became PIs back in their PhD region. It compares that with the number the postdoc region alone predicts, taking each person's chance from everyone else with a postdoc in the same region. A permutation test shuffles PI regions within postdoc regions 2,000 times.
- **Time to PI** is cumulative incidence (Aalen–Johansen), with stopping publishing as a competing event.

## University to university

Every person in the pilot counts once for each step: PhD to postdoc, postdoc to PI, and PhD to PI. This includes the eight universities' extra samples, so the eight are over-represented. On the map:

- **Arcs** join institutions, and countries, wherever at least 3 people made the same move.
- **Hospitals** that OpenAlex links (as parent or related institution) to exactly one of the site's universities count as that university. Where it links several, the one in the hospital's own name counts.
- **Locations:** institutions sit at their OpenAlex location (`fetch.py geo`). A country sits at the people-weighted average location of its institutions.
- **Breakdowns:** an explorer shows where each institution's PhDs went, for institutions with at least 10 PhDs.

**What the pilot can't show.** Who each institution hires is left out: the pilot samples people early in their careers, mostly at the eight universities, so it sees few PIs arriving from elsewhere. And in a sample this size most moves between two universities are made by one person, so only a handful of institution pairs reach 3. The full OpenAlex snapshot would fill the map in.

## ORCID check

`orcid.py` reads the public ORCID record of every cohort member that OpenAlex links to an iD. It reads anonymously from pub.orcid.org, about two records a second. `build.py` sorts the job titles into PhD, postdoc and PI by keyword, then reports how far the inferred stages agree, on the page and in `paths.js`.

## Privacy

`data/raw/` holds individual publication histories and ORCID entries. It is git-ignored (it carries its own `.gitignore`), and nothing in it is published. The published files are counts over groups. An institution, or a pair of institutions or countries, is named only where at least 3 people share it (`MIN_NAMED`).

## Files

- `index.html`: the page.
- `paths.js`: everything the page shows (`window.CAREERS`), written by `build.py`.
- `data/region_flows.csv`: people from PhD region to postdoc region, and from postdoc region to PI region or outcome.
- `data/phd_to_pi_regions.csv`: PhD region by PI region, observed and expected if independent.
- `data/focus_universities.csv`: the eight universities' outcomes.
- `paths.js` → `inst`: the map's institutions (with locations), institution and country pairs, and the per-institution breakdowns.
- `scripts/fetch.py`: the OpenAlex fetch (keyless; resumable; `--budget` caps the list requests of one run, and a 429 stops it).
- `scripts/orcid.py`: the ORCID fetch.
- `scripts/build.py`: the stage rules and every aggregate.

## Rebuilding

```bash
python3 -I careers/scripts/fetch.py seed authors --budget 150
python3 -I careers/scripts/fetch.py works --budget 500
python3 -I careers/scripts/fetch.py roots --budget 50
python3 -I careers/scripts/orcid.py
python3 -I careers/scripts/build.py
python3 -I careers/scripts/fetch.py geo --budget 40
python3 -I careers/scripts/build.py
```

**Cost.** About 650 keyless OpenAlex list requests in all. That is most of a day's free allowance, which is about 1,000 requests ($0.10 at $0.0001 each), shared by everyone on the same IP address. OpenAlex wants an API key for cursor paging, so `fetch.py` pages with page numbers instead.

## Next steps

- **All life scientists instead of a sample.** The full OpenAlex snapshot is a free download and can be processed offline.
- **A fitted stage model.** Fit a hidden Markov model of the stages to the ORCID job titles, instead of fixed rules.
- **Institution-level flows.** Use a gravity model (distance, language, field similarity) and a ranking of who trains whom (SpringRank, minimum-violation ranking), following the work on faculty hiring networks by Clauset, Larremore and colleagues.
