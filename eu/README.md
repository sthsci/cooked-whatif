# How exposed to AI are EU and Swiss universities?

An interactive map of 778 universities across the 27 EU countries and Switzerland, each treated as the sum of its graduates' fields of study. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 18 more measures of students, research, internationalisation and field mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other, across borders. THE, ARWU and the Leiden Ranking sit beside the analysis.

**Live: [sthsci.github.io/cooked-whatif/eu](https://sthsci.github.io/cooked-whatif/eu/)** · part of [cooked-whatif](../README.md), after the [UK universities edition](../universities/README.md); see also the [US edition](../us/README.md)

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. That chart placed Chinese universities by fame (名气大 ↔ 谁啊?) and by how “cooked” they are (值 ↔ 凉了). This page is a recreation of that idea for universities in the European Union, built with Claude (Opus 5.5) as a test. The scoring follows the [Imperial programmes edition](../imperial/), itself a recreation of “How cooked is your job?” by @Ananth7e. This project is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, the ETER consortium, Eurostat, the European Commission or the ranking organisations.

## What's on the page

The page works like the UK edition: the same map (1D, 2D, 3D, PCA, UMAP), Bonsai tree, PCA section, UMAP and Bonsai results, rankings section, measure cards, table, figure export and comments. The EU changes are:

- **Regions instead of nations.** Shapes and the chips above the map show the UN's regions of Europe: Western, Northern, Southern, and Central & Eastern. A country menu filters to one of the 27 countries.
- **Alliances instead of the Russell Group.** The “Alliance” category marks members of the European Universities alliances (Erasmus+), as recorded in ETER.
- **Fields instead of subjects.** Each card lists the university's biggest broad fields of education, with that country's AI exposure and hands-on share for each field.
- **World rankings instead of league tables.** The rankings are THE World University Rankings 2027, ARWU 2025, and the CWTS Leiden Ranking Open Edition 2026 (highly cited papers).

## Universities

The universities come from **ETER**, the European Tertiary Education Register. The reference year is 2022, with 2023 and then 2021 used where a 2022 value is missing; 2023 has no Polish data. An institution is included if it meets either condition:

- it is a university or awards doctorates, and has at least 500 bachelor's and master's graduates a year or 1,500 papers;
- it is placed by THE, ARWU or the Leiden Ranking.

That gives 766 institutions, from Germany (101) to Luxembourg (1). Institutions in overseas countries and territories outside the EU, such as New Caledonia, are left out. Those in the EU's outermost regions are kept.

**Switzerland (12).** ETER covers Switzerland too (`scripts/fetch_eter.py CH`), so its universities are built exactly like the EU-27, from graduates by field of study, and the same rule keeps its twelve universities while leaving out its universities of applied sciences and teacher-education colleges: 778 in all. `scripts/add_switzerland.py` then gives each Swiss row the ROR-based id the world pages already use (CH-<ror> instead of ETER's CH0001), takes its name, short name and Wikipedia sitelinks from [`../switzerland/`](../switzerland/README.md), where the world pages first built them, and takes its THE and ARWU positions from the world-wide tables, since this page's ranking files were downloaded for the EU-27 only. Switzerland is not in Erasmus+ (it runs the Swiss-European Mobility Programme), so ETER's zero for the two Erasmus measures is left unknown rather than counted; the analysis treats an empty value as unknown (error bar 5 in the tree, imputed to the mean in PCA and UMAP), not as average.

## AI exposure for EU fields of study

Pay and job outcomes by university are not available for EU graduates, so this edition scores fields of study.

1. **Detailed fields.** Each detailed ISCED-F 2013 field Eurostat reports (148 codes, counting “not further defined” ones) gets a mix of typical jobs (`scripts/fields.py`). The mix is either the nearest UK subject's job mix from the UK edition (`../universities/scripts/subjects.py`) or a custom mix for fields the UK coding lacks, such as forestry, fisheries, hotels and tourism, transport, security and hairdressing. Each job is scored with Microsoft Research's AI applicability score and physical-task share (Tomlinson et al., *Working with AI*, data v1.1), via its US SOC code.
2. **Country weighting.** A broad field's score in a country is the average of its detailed fields, weighted by that country's own bachelor's and master's graduates (Eurostat `educ_uoe_grad02`, 2022). “Engineering” in Germany and in Portugal can therefore score differently. Where a country lacks a breakdown, the EU-27 mix is used.
3. **Universities.** A university's AI exposure is its graduates' share in each broad field (ETER) times that country's field scores.

Where ETER has no graduates by field it uses students by field (four institutions). Five French-speaking Belgian universities and IMT Atlantique have neither. For them, papers by field are converted to a graduate mix, calibrated on institutions that have both. These estimates get wider error bars in Bonsai and are marked on the page.

## The 20 measures

| Measure | Source |
|---|---|
| AI exposure, hands-on work | Microsoft Research AI applicability and physical-task share × field mix (above) |
| Fame | Number of Wikipedia language editions with an article on the university (Wikidata sitelinks, December 2026) |
| Women, international graduates, doctorates per 100 graduates, size | ETER, bachelor's and master's graduates (doctoral graduates for the rate) |
| Erasmus students abroad | ETER, outgoing Erasmus+ students per 100 students |
| Field breadth; STEM, health, arts & humanities, business & law shares | ETER graduates by broad field |
| Research output, international and industry co-authorship | ETER bibliometric indicators; Leiden's paper count, scaled to ETER's, where ETER has none (recently merged French universities) |
| Highly cited papers | Leiden PP(top 10%), 2021–2024, fractional counting; ETER's own top-10% share, calibrated to Leiden by linear regression, where Leiden has no entry |
| EU research projects | ETER, EU Framework Programme participations (log scale with +1) |
| Students per academic staff | ETER, students per full-time-equivalent academic staff |
| Age | Years since the founding year in ETER (merged universities count from the merger) |

**Why language editions and not page views?** The UK edition uses English Wikipedia page views. For the EU, page views were to be summed over English and each country's own languages (`scripts/fetch_wikipedia.py`). Wikimedia's API throttled the run to about one university a minute, so it was stopped, and the build uses sitelinks instead. `scripts/analyse.py` switches to page views by itself if `data/sources/wikipedia_pageviews.csv` covers at least 98% of universities. Language editions are cruder: machine-translated stubs can inflate a count. University Niccolò Cusano, an online university, has articles in 134 languages, more than Bologna (91). They do have one advantage across 27 countries: they don't reward the size of a country's own Wikipedia.

## Analysis

The method is the UK edition's (`scripts/analyse.py`, which reuses its tree helpers), adapted for 778 universities:

- **Standardising.** Each measure is trimmed at its 1st and 99th percentiles, so a few extreme ETER values do not dominate. Research output, EU projects, students per staff, fame, size and age are logged. Values are then z-scored.
- **Missing values.** They are filled with the median for PCA and UMAP, and given a 5 SD error bar for Bonsai. Most are students per staff (172 institutions) and doctoral graduates (100).
- **Error bars** for Bonsai:
  - sampling error from the number of graduates, students or papers behind each share;
  - an allowance for the field-to-job assumptions (0.3 SD for AI exposure and hands-on work);
  - 0.5 SD more for estimated field mixes and calibrated citation shares.
- **Settings.** UMAP uses 15 neighbours, min_dist 0.25 and seed 42. **Bonsai** runs the official code (commit `1b20c6a`) with the UK settings: 15 nearest neighbours, 300 random NNI moves and 4 random trees. The 766-leaf tree takes about two minutes.
- **Families.** The tree is cut top-down into seven clades of at least 15 universities. Smaller side branches form a “Small branches” group.

With the current data:

- **PCA.**
  - PC1 (23%) is research intensity: EU projects, fame, papers, doctorates, industry co-authorship and age.
  - PC2 (16%) runs from AI-exposed, business-heavy, crowded universities to hands-on, health-heavy ones.
  - PC3 (12%) runs from broad, large, female-majority universities to specialist STEM ones.
- **Faithfulness**, over all 292,995 pairs of universities:

  | Picture | Distance correlation (ρ) | Neighbours kept |
  |---|---|---|
  | Bonsai tree | 0.77 | 50% |
  | 2D PCA | 0.71 | 16% |
  | 3D PCA | 0.83 | 28% |
  | 2D UMAP | 0.59 | 46% |
  | 3D UMAP | 0.65 | 52% |

- **AI exposure.**
  - It is tied mainly to field mix: hands-on work ρ −0.81, health share −0.59, business & law 0.39, arts & humanities 0.33.
  - It is barely tied to research output (ρ 0.00) or highly cited papers (0.05), and only weakly to fame (0.23).
  - By country, it runs from Sweden (0.210), Slovenia, Poland and Spain to Germany (0.241) and Denmark (0.249).
  - The lowest scores are Polish medical universities (about 0.140). The highest are the IT University of Copenhagen (0.288), the University of Economics in Bratislava, INALCO, L'Orientale in Naples and Sorbonne Nouvelle.
- **Bonsai families.**
  - large comprehensive universities with medical schools, from Bologna, Leiden and Sapienza to many Spanish and Swedish universities;
  - German research universities (Tübingen, Heidelberg, Göttingen, HU Berlin, LMU);
  - technical universities and grandes écoles;
  - old broad universities (Vienna, Charles, Paris-Saclay, Copenhagen, Uppsala);
  - smaller universities heavy in arts, humanities and education, many in Poland;
  - business, law and humanities institutions, with the highest AI exposure.

## Rankings against the analysis

Rankings are compared with the analysis, never fed into it. `scripts/fetch_rankings.py` keeps only position, name, country and an identifier from:

- **THE World University Rankings 2027** (from its ranking table JSON);
- **ARWU 2025** (from its public API);
- **CWTS Leiden Ranking Open Edition 2026**: Europe, all fields, 2021–2024, fractional counting, core publications.

`scripts/build_table.py` matches them to ETER institutions in this order:

1. Wikidata's THE and ARWU identifiers (`scripts/fetch_wikidata.py`, by ROR ID);
2. a hand-checked alias list for renamed, merged and translated names;
3. exact names;
4. a strict fuzzy match.

Leiden matches by ROR ID. Match rates are 484 of 502 THE entries in the EU (the rest are mostly “reporter” institutions THE does not rank), all 253 ARWU entries and 535 of 553 Leiden entries. Eight recently merged French universities, whose ETER ROR ID differs from Wikidata's, are linked by hand.

Two positions are built from these:

- **World position:** the universities here ordered by the geometric mean of their THE and ARWU positions, or whichever one places them (478 universities).
- **Leiden position:** ordered by number of highly cited papers (521).

Bands are drawn at their middle.

What comes out:

- **PCA 1 tracks both:** ρ 0.82 with the world position and 0.76 with Leiden.
- **AI exposure.** The world rankings place universities with more AI exposure slightly higher (ρ 0.21). Leiden shows no link (−0.02), because it rewards research volume, where universities with big health faculties do well.
- **The 20 measures rebuild the rankings.** A ridge regression, scored by 20-fold cross-validation, gives:
  - world position: R² 0.84, typically within 41 places;
  - Leiden: R² 0.98, typically within 18 places. Leiden is almost a paper count.
- **What the world rankings reward:** research output, then AI exposure (via field mix), highly cited papers, fame and health share.
- **Over- and under-placed universities** stand out. Placed higher than their measures predict: IMT Atlantique, Franche-Comté, Toulouse Capitole, the Bucharest University of Economic Studies. Placed lower: Iași, Salento, Bratislava, Carlos III Madrid.

The rankings use the same kind of bibliometric data as several measures here, so part of this agreement is built in.

## Make your university #1

The [Make it #1 page](https://sthsci.github.io/cooked-whatif/universities/number-one.html#e=eu) has an EU edition next to the UK one: press **EU** at the top, or type any EU university. It takes a real table's recipe and changes it as little as possible until the chosen university comes top, with the same method as the UK edition ([UK README](../universities/README.md#make-your-university-1)). `scripts/number_one.py` builds it, reusing the UK solver.

- **Rebuilding the tables.** THE 2027, ARWU 2025 and Leiden 2026 are rebuilt from our nearest equivalents of what each says it measures:
  - THE gets nine measures: global profile, papers, highly cited share, international and industry co-authorship, EU research projects, doctorates per graduate, international graduates and staff per student;
  - ARWU, which counts prizes, highly cited researchers and papers, gets profile, papers and highly cited share;
  - Leiden gets papers, highly cited share and the two co-authorship measures.

  Non-negative weights, none above 50%, are fitted to each table's order of the universities on this page that it ranks (THE 459, ARWU 258, Leiden 533). Banded positions count as the middle of the band. Each measure is centred on the universities the table ranks, because the world tables rank only the research-heavy part of the 766. The rebuilt recipes follow the real tables at Spearman ρ:
  - THE 0.92: papers 25%, highly cited share 20%, industry co-authorship 12%, profile 11%, the rest under 10% each;
  - ARWU 0.84: papers 50%, profile 30%, highly cited share 20%;
  - Leiden 0.91: papers 50%, highly cited share 31%, industry co-authorship 14%, international co-authorship 6%.
- **23 measures.**
  - The nine above.
  - Fourteen creative ones a table might add: Erasmus exchange, low AI exposure, hands-on work, small size or scale, field breadth or specialist focus, gender balance, STEM, arts and humanities, health or business and law share, age or youth.

  They are standardised across the 778 and capped at 4 standard deviations, so one extreme value (a doctoral school's doctorates per graduate, say) cannot carry a ranking alone. A missing value counts as average.
- **293 peer groups**, for when no recipe works across the whole page:
  - country and region;
  - membership of a European Universities alliance, and each alliance with at least five members here;
  - size band (thirds by graduates);
  - profile (specialist, multi-field, STEM-, arts-, health- or business-led, universities of applied sciences);
  - founding year (before 1800, since 1970);
  - pairs of a place and a kind.
- **Result.** With the least fudge across the three tables:
  - 41 universities reach #1 by re-weighting a table's own measures;
  - 417 need a measure the tables don't use;
  - 306 need a smaller field, most often multi-field universities, universities founded since 1970, or Central and Eastern Europe;
  - 2 need anything goes. Bergamo comes first only on arts and humanities share, among universities with less of it; Vistula University needs a recipe that is mostly youth, among multi-field universities in Poland.

  THE is the most pliable starting point: it is the least-fudge table for 611 universities, against 101 for ARWU and 54 for Leiden.

### How believable is it? (Bayesian)

`scripts/believable.py` fits the UK edition's model to the three EU tables: a hidden standing per university, partly explained by 20 of the measures (one of each opposite pair), seen by each table as a noisy, stretched copy, with the tables' noise levels sharing a log-normal prior.

- **Fit.** NUTS in PyMC, 4 chains × 2,000 draws after 3,000 tuning steps, compiled with Numba. Largest R-hat 1.008, smallest bulk ESS about 330 (the scale of the university-level deviations, which is close to zero), no divergences.
- **What it finds.** Table noise relative to the spread of standings: Leiden 0.08, ARWU 0.28, THE 0.76. Leiden is close to a count of highly cited papers, which our measures capture almost exactly, so the model trusts it most. The shared standing therefore leans on research volume (+0.67 SD) and highly cited share (+0.13); every other measure is within ±0.03.
- **Believability.**
  - With only three tables, the noise of a new table is loosely pinned down, so believable tables vary widely: they follow the shared standing at ρ 0.92 (90% between 0.55 and 1.00).
  - The rebuilt real recipes score 37% (THE), 68% (ARWU) and 60% (Leiden).
  - Across the 778 least-fudge recipes, the four grades (as for the UK) get 36, 426, 314 and 2 universities.
- **Honest odds** of #1 among all 778: ETH Zurich 27%, Copenhagen 11%, KU Leuven 6%, Utrecht 5%.

Rebuild with `python3 scripts/number_one.py` (writes `number-one-data.js`) and then `python3 scripts/believable.py` (writes `believable-data.js`; needs PyMC and Numba, about 4 minutes).

## Caveats

- **AI exposure is not job loss.** The Microsoft score measures how much of a job's work people already do successfully with an AI chatbot (US Bing Copilot use, 2024). The field-to-job mixes are judgement calls made with Claude, built on US occupations, and are not EU survey data.
- **ETER is a register of national statistics.** Countries report staff, international students and Erasmus mobility in slightly different ways, and a few institutions have gaps or odd values. Compare within a country where you can.
- **Mergers move the data.** Several French universities merged between 2018 and 2022, so their founding year, bibliometrics and ROR IDs are recent. Some old institutions therefore look young.
- **Fame is a rough stand-in**, and language-edition counts can be gamed (see above).
- **Not covered.** There are no pay or employment outcomes, which ETER does not have by institution.

## Rebuilding

```
python3 scripts/fetch_eter.py           # data/sources/eter/<year>_<country>.json (ETER API, 4 s between calls)
python3 scripts/fetch_wikidata.py       # data/sources/wikidata.csv (Wikidata Query Service + API)
python3 scripts/fetch_rankings.py       # data/sources/{the_wur_2027_eu,arwu_2025_eu,leiden_open_2026_europe}.csv
python3 scripts/build_table.py          # data/universities.csv, fields.csv, detailed_fields.csv
python3 scripts/analyse.py prepare      # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh   # data/bonsai_output/ (see the script for setup)
python3 scripts/analyse.py finish       # PCA, UMAP, families, rankings; writes data.js and preview.js
python3 scripts/number_one.py           # number-one-data.js for the Make it #1 page (EU edition)
python3 scripts/believable.py           # believable-data.js: Bayesian believability and honest odds (PyMC + Numba)
```

The Eurostat table (`data/sources/eurostat_educ_uoe_grad02_2022.json`) is the JSON-stat download of `educ_uoe_grad02` for 2022, ISCED 6 and 7, all detailed fields. The UK edition's Microsoft score files in `../universities/data/sources/` are reused.

## Data and licences

- **ETER project**, European Tertiary Education Register: CC BY 4.0. Data source: ETER project, downloaded December 2026.
- **Eurostat**, `educ_uoe_grad02`: reuse permitted with acknowledgement.
- **Microsoft Research, Working with AI**, data v1.1: CC BY 4.0.
- **CWTS Leiden Ranking Open Edition 2026**: CC0.
- **THE World University Rankings 2027 and ARWU 2025**: positions only, for comparison. The rankings belong to their publishers.
- **Wikidata**: CC0.
- **Bonsai**, de Groot, Morillo Leonardo, Pachkov & van Nimwegen, [github.com/dhdegroot/Bonsai-data-representation](https://github.com/dhdegroot/Bonsai-data-representation): CC BY-NC 4.0. Please cite their paper if you reuse the tree.
- **Code**: MIT, as for the rest of the repository.
