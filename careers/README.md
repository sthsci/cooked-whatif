# Career paths: where a PhD leads, in five fields (pilot)

What people did after a PhD in mathematics, computing, theoretical physics, experimental physics or the life sciences: who has a faculty or group-leader post, how long it took, and who works for a company. The page has two parts.

1. **Five fields, one method.** The jobs people state in their public ORCID records, sorted into kinds by rule. Physics has a second source, INSPIRE. Official US figures stand beside both.
2. **A closer look at the life sciences.** 833 researchers followed through their papers in OpenAlex, with the stages inferred from affiliations and author order. That rule needs a last author who heads the lab, so it cannot be used for the other four fields.

Part of a site after the chart **“你的大学要凉了吗？” by @lesliedqbb** and **“How cooked is your job?” by @Ananth7e**. Built with Claude as a test. Not affiliated with or endorsed by either author, or by any university or data provider.

# Part 1: five fields

## Who is in it

- **The frame.** `orcid_fields.py frame` asks ORCID's public search for records with phrases such as “PhD in Mathematics” or “doctorado en matemáticas”: the same patterns for every field, in six languages (English, Spanish, Portuguese, French, Italian, German). Found: mathematics 10,134, computing 16,691, physics 16,134, life sciences 32,345.
- **The sample.** `orcid_fields.py read` goes through the frame in a fixed random order. It reads the education section first and keeps a person if a PhD entry names the field in its title (failing that, its department) and ended 2001–2021. Only then does it read the employment section. Read: mathematics 2,926, computing 3,169, physics 5,930, life sciences 3,070. Kept: mathematics 1,000, computing 1,000, theoretical physics 373, experimental physics 1,197, life sciences 1,200, and 630 physicists who could not be placed.
- **Left out.** Joint degrees that name a second field, education and engineering degrees, and statistics degrees that do not name mathematics.
- **Why the PhD defines the field.** The present job plays no part in the choice, so people who left research are not dropped by the search itself.

**Theory or experiment.** The PhD's own words decide where they name a side. Otherwise words in keywords and paper titles do (`orcid_fields.py evidence`), and the side with more of them wins. Of 2,200 physics PhDs, 399 name a side, 1,171 were placed by words and 630 could not be placed. Where both were known they agreed for 84.4% of 262 people: 149 of 156 experimenters, but only 72 of 106 theorists, so some theorists sit among the experimenters.

**Who is missing.** People without an ORCID record, or with one that names no PhD. ORCID began in 2012 and journals and funders ask for it, so people who stayed in research are covered far better than people who left. Shares in companies are too low and shares in faculty posts too high. PhDs named only in Chinese, Japanese, Russian or other languages are under-represented.

## Rules

| What | Rule (`jobs.py`, `build_fields.py`) |
|---|---|
| Kind of employer | the type in the Research Organization Registry (ROR) where the entry has a ROR id or its name matches exactly; else words in the name |
| Faculty or group-leader post | professor of any rank, lecturer, reader, maître de conférences, chargé de recherche, head of a group or laboratory, principal investigator, at a university, institute or hospital |
| Postdoc or fixed-term research | postdoc, research fellow, research associate, named fellowships, visiting assistant professor, and research assistant after the PhD |
| Left aside | student posts; visiting, adjunct and honorary posts count only if a person lists nothing else |
| The job in a year | the one that covers it; with several, the one that started last, but a side post does not displace a faculty post |
| A post with no end date | counts as still held |
| Ten years on | people whose PhD ended by 2015, among those with a job listed for that year |
| Time to a post | one minus the Kaplan–Meier estimate; people are followed until their listed jobs stop; those who held such a post before the PhD ended are left out; band from 400 bootstrap samples |
| Did a postdoc, years as a postdoc | posts in the first ten years after the PhD and before the first faculty post |
| Went abroad, came back | a job in another country than the PhD within ten years; back means the job at year ten is in the PhD country |
| Shares | 95% Wilson intervals; no share for fewer than 30 people (`MIN_GROUP`); a company is named only where at least 3 people list it (`MIN_NAMED`) |

**How well the titles are sorted.** Claude read 200 randomly drawn jobs a second time, without seeing the rule's answer, from records read after the rules were fixed (`data/title_check.csv`). The two agreed on 93.0% (88.6–95.8%). Of the 56 jobs the rule called faculty or group leader, 56 were read the same way; it missed 5. Of 13 jobs read as company jobs it found 10. After that reading only the names of some public institutes were corrected (an institute whose name ends in GmbH is not a company).

## INSPIRE

`inspire.py` reads the author records of INSPIRE: positions, ranks, years, institutions and arXiv categories. Names and emails are never requested. The page uses people whose PhD ended 2001–2016: 5,788 theorists (hep-th, hep-ph, gr-qc, hep-lat, math-ph, nucl-th) and 3,985 experimenters (hep-ex, nucl-ex, instrumentation, accelerators). People with categories of both kinds, or neither, are left out. INSPIRE covers high-energy physics and its neighbours only. Everyone counts in the denominator, including people with nothing listed after the PhD, so its shares are lower bounds, while ORCID's are shares of people with a job listed.

## Official figures

From the US Survey of Earned Doctorates 2024 (National Center for Science and Engineering Statistics), read on 25 December 2026: [postdoc rate](https://ncses.nsf.gov/pubs/nsf26315/figure/15), [industry](https://ncses.nsf.gov/pubs/nsf26315/figure/14), [academia](https://ncses.nsf.gov/pubs/nsf26315/figure/13), [median expected pay](https://www.ncses.nsf.gov/pubs/nsf26312). They are typed into `build_fields.py` (`OFFICIAL`).

# Part 2: 833 life scientists through their papers

A pilot map of careers from publications alone: where people did their PhD, where they went for a postdoc, and where (if anywhere) they first ran a group. The guesses are checked against the job titles that some of the same people list in ORCID.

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

## Statistics (part 2)

- **Shares** come with 95% Wilson intervals.
- **PhD region by PI region** is compared with independence (row total × column total ÷ all).
- **Return test.** Among PIs whose postdoc was outside their PhD region, it counts how many became PIs back in their PhD region. It compares that with the number the postdoc region alone predicts, taking each person's chance from everyone else with a postdoc in the same region. A permutation test shuffles PI regions within postdoc regions 2,000 times.
- **Going abroad** compares the country of the PhD institution with that of the postdoc institution, for people with a postdoc stage. **Coming back** is becoming a PI in the PhD country after a postdoc elsewhere.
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

# Both parts

## Privacy

`data/raw/` holds individual publication histories, ORCID entries and INSPIRE positions. The new files store people under a one-way hash, except the search results (`frame_*.json`, `evidence_physics.json`), which must hold the iDs to be read. The folder is git-ignored (it carries its own `.gitignore`), and nothing in it is published. The published files are counts over groups. An institution, or a pair of institutions or countries, is named only where at least 3 people share it (`MIN_NAMED`).

## Files

- `index.html`: the page. Its inline script draws part 2.
- `view.js`: the choice of field and every figure of part 1. The address keeps the choice (`#f=maths`, `#f=computing`, `#f=theory`, `#f=experiment`, `#f=life`).
- `fields.js`: everything part 1 shows (`window.FIELDS`), written by `build_fields.py`.
- `data/fields_compare.csv`, `data/fields_by_year.csv`: the same numbers as tables.
- `data/title_check.csv`: the second reading of job titles against the rules, as counts.
- `paths.js`: everything part 2 shows (`window.CAREERS`), written by `build.py`.
- `data/region_flows.csv`: people from PhD region to postdoc region, and from postdoc region to PI region or outcome.
- `data/phd_to_pi_regions.csv`: PhD region by PI region, observed and expected if independent.
- `data/focus_universities.csv`: the eight universities' outcomes.
- `paths.js` → `inst`: the map's institutions (with locations), institution and country pairs, and the per-institution breakdowns.
- `scripts/fetch.py`: the OpenAlex fetch (keyless; resumable; `--budget` caps the list requests of one run, and a 429 stops it).
- `scripts/orcid.py`: the ORCID fetch.
- `scripts/build.py`: the stage rules and every aggregate of part 2.
- `scripts/orcid_fields.py`, `scripts/ror.py`, `scripts/inspire.py`: the fetches of part 1 (keyless, resumable; a 403 or 429 stops them).
- `scripts/jobs.py`: the rules that sort employers and job titles.
- `scripts/build_fields.py`: every aggregate of part 1.

## Rebuilding

Part 1 (a few hours, nearly all of it waiting for ORCID; a single process with little to compute):

```bash
python3 -I careers/scripts/inspire.py people
python3 -I careers/scripts/inspire.py institutions
python3 -I careers/scripts/orcid_fields.py frame
python3 -I careers/scripts/orcid_fields.py evidence
python3 -I careers/scripts/orcid_fields.py read --field maths physics --target 1000 2200
python3 -I careers/scripts/orcid_fields.py read --field computing life --target 1000 1200
python3 -I careers/scripts/ror.py
python3 -I careers/scripts/build_fields.py
```

The two `read` commands may run side by side. The search results change as people edit their records, so a new fetch gives slightly different numbers.

Part 2:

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

- **Everyone in ORCID instead of a sample.** ORCID publishes its public records once a year as one file.
- **How large the missing part is.** Compare with national registers and surveys that follow all PhDs of a country.
- **All life scientists instead of a sample.** The full OpenAlex snapshot is a free download and can be processed offline.
- **A fitted stage model.** Fit a hidden Markov model of the stages to the ORCID job titles, instead of fixed rules.
- **Institution-level flows.** Use a gravity model (distance, language, field similarity) and a ranking of who trains whom (SpringRank, minimum-violation ranking), following the work on faculty hiring networks by Clauset, Larremore and colleagues.
