# How exposed to AI are US universities?

An interactive map of 698 universities across the 50 states and DC, each treated as the sum of its graduates' fields of study. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 19 more measures of students, research, pay, selectivity and field mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other. THE, ARWU and the Leiden Ranking sit beside the analysis.

**Live: [sthsci.github.io/cooked-whatif/us](https://sthsci.github.io/cooked-whatif/us/)** · part of [cooked-whatif](../README.md), after the [UK](../universities/README.md) and [EU](../eu/README.md) editions

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. That chart placed Chinese universities by fame (名气大 ↔ 谁啊?) and by how “cooked” they are (值 ↔ 凉了). This page is a recreation of that idea for universities in the United States, built with Claude (Opus 5.5) as a test. The scoring follows the [Imperial programmes edition](../imperial/), itself a recreation of “How cooked is your job?” by @Ananth7e. This project is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, the US Department of Education, the Carnegie Foundation, the AAU or the ranking organisations.

## What's on the page

The page works like the EU edition: the same map (1D, 2D, 3D, PCA, UMAP), Bonsai tree, PCA section, UMAP and Bonsai results, rankings section, measure cards, table, figure export and comments. The US changes are:

- **Census regions.** Shapes and the chips above the map show the Census Bureau's four regions (Northeast, Midwest, South, West). A menu filters to one state.
- **More categories.** Colour by Carnegie class (R1, R2, doctoral/professional, master's, liberal arts, specialist), public or private, or membership of the Association of American Universities (AAU, 71 here), roughly the US counterpart of the Russell Group.
- **Pay and selectivity.** The College Scorecard adds measures the EU edition lacks: pay ten years on, pay against the field mix, admission rate, graduation rate and the share of students with a Pell grant.
- **Fields.** Each card lists the university's biggest families of fields (two-digit CIP), with their AI exposure and hands-on share at that university.

## Universities

The universities come from **IPEDS** (the Integrated Postsecondary Education Data System), 2023 directory: four-year, degree-granting, active institutions in the 50 states and DC. A university is included if it is:

- a doctoral university in the 2021 Carnegie Classification (R1, R2 or doctoral/professional) with at least 500 bachelor's, master's and professional graduates a year;
- a larger master's university (M1) with at least 1,500;
- a baccalaureate arts & sciences college with at least 300;
- or placed by THE, ARWU or the Leiden Ranking.

That gives 698. Large online universities (Western Governors, Southern New Hampshire, the University of Maryland Global Campus and others) are kept. Arizona State's online campus, which IPEDS has reported separately since 2023, is left out. Campuses that report to IPEDS on their own count on their own, so Rutgers–New Brunswick, Newark and Camden are separate.

## AI exposure for US fields of study

1. **Fields.** Each four-digit CIP 2020 field (`scripts/cip.py`) gets a mix of typical jobs. Most take the mix of the matching ISCED-F field from the EU edition (`../eu/scripts/fields.py`), via a CIP-to-ISCED mapping at the two- or four-digit level. US-specific fields get their own mixes: law (JD), medicine and other professional doctorates, ministry and religious education, physician assistants, optometry, chiropractic, dental hygiene, athletic training, real estate, insurance, paralegal studies, health information, logistics and more. Each job is scored with Microsoft Research's AI applicability score and physical-task share (Tomlinson et al., *Working with AI*, data v1.1) via its SOC 2018 code.
2. **Universities.** A university's score is the average over its bachelor's, master's and professional doctorate graduates in 2022–23 (first majors, IPEDS completions), by four-digit field. Research doctorates are left out of the mix, as in the other editions, except at graduate-only institutes such as Rockefeller, whose mix comes from their doctorates.
3. **A check.** The same score was rebuilt from the official NCES CIP 2020–SOC 2018 crosswalk instead of the assumed mixes: every occupation linked to a field counted equally, leaving out postsecondary teachers (linked to almost every field). The two agree with Spearman ρ 0.83 across the 698 universities. The page shows the crosswalk version as a separate measure, not used in the analysis.

## The 21 measures

| Measure | Source |
|---|---|
| AI exposure, hands-on work | Microsoft Research AI applicability and physical-task share × field mix (above) |
| Fame | Number of Wikipedia language editions with an article on the university (Wikidata sitelinks, December 2026) |
| Women, international (nonresident) graduates, research doctorates per 100 graduates, size | IPEDS completions 2022–23, bachelor's, master's and professional graduates |
| Field breadth; STEM, health, arts & humanities, business & law shares | IPEDS graduates by field, mapped to the 11 broad ISCED-F fields |
| Pay 10 years on | College Scorecard: median earnings of federally aided students 10 years after entry |
| Pay above the field mix | College Scorecard field of study: bachelor's graduates' median earnings four years after graduating, field by field, against the national median for the same field, averaged over the university's fields |
| Admission rate, graduation rate, Pell grant students, students per faculty | College Scorecard (open-admission universities count as 100% admitted) |
| Research output | Leiden Ranking papers 2021–2024 (full counting); for the 402 universities Leiden does not cover, OpenAlex works 2021–2024 scaled to Leiden by the median ratio of the two (0.22) |
| Highly cited papers | Leiden PP(top 10%), 2021–2024, fractional counting; elsewhere OpenAlex two-year mean citedness calibrated to Leiden with a log-linear fit (r 0.61) |
| Age | Years since the earliest founding year in Wikidata |

The SAT average is shown but not used: many universities are test-optional and no longer report it.

## Analysis

The method is the EU edition's (`scripts/analyse.py`):

- **Standardising.** Each measure is trimmed at its 1st and 99th percentiles. Research output, pay, students per faculty, fame, size and age are logged. Values are then z-scored.
- **Missing values** are filled with the median for PCA and UMAP, and given a 5 SD error bar for Bonsai. Most are admission and graduation rates at graduate-only institutions (35 and 38), College Scorecard figures for institutions it does not report, and research for 11 small colleges with no Leiden or OpenAlex figures.
- **Error bars** for Bonsai: sampling error from the number of graduates or papers behind each share; 75%/√n for pay against the field mix; 0.3 SD for the field-to-job assumptions; 0.5 SD more for citation shares estimated from OpenAlex.
- **Settings.** UMAP uses 15 neighbours, min_dist 0.25 and seed 42. **Bonsai** runs the official code (commit `1b20c6a`) with 15 nearest neighbours, 300 random NNI moves and 4 random trees, about two minutes for 698 leaves.

With the current data:

- **PCA.**
  - PC1 (31%) is selectivity and outcomes: graduation rate, pay, pay against the field mix, fame, and a low admission rate, with less hands-on work.
  - PC2 (16%) runs from specialist health schools to broad, crowded universities with more AI exposure and business.
  - PC3 (13%) runs from small arts and humanities colleges to big research universities.
- **Faithfulness**, over all 243,253 pairs of universities:

  | Picture | Distance correlation (ρ) | Neighbours kept |
  |---|---|---|
  | Bonsai tree | 0.84 | 48% |
  | 2D PCA | 0.81 | 19% |
  | 3D PCA | 0.88 | 30% |
  | 2D UMAP | 0.68 | 43% |
  | 3D UMAP | 0.72 | 48% |

- **AI exposure.**
  - As in the UK and EU, it is mostly field mix: hands-on work ρ −0.86, health share −0.82, STEM 0.52, arts & humanities 0.49.
  - It also goes with selectivity and outcomes: graduation rate 0.44, admission rate −0.42, pay 0.34, Pell share −0.33. Selective universities send more graduates into desk-based professional jobs.
  - The lowest scores are health science centres (MD Anderson 0.121, UT Health San Antonio, LSU Health New Orleans). The highest are business, design and media schools (Bentley 0.276, Full Sail, Baruch, SCAD).
  - Liberal arts colleges average 0.249, R1 universities 0.237, medical schools 0.148.
- **Bonsai families:** health-heavy universities and medical schools (UCSF, Saint Louis); universities with many Pell grant students and lower pay (Alabama State, Jackson State); small colleges heavy in arts and humanities (Notre Dame, Wesleyan, the service academies); young, crowded urban universities (FIU, USF, UCF); selective, high-paying private universities (Brown, Dartmouth, Georgetown, Vanderbilt); large research universities (Harvard, MIT, Stanford, Yale); and business-heavy institutions.

## Rankings against the analysis

`scripts/fetch_rankings.py` reuses the EU fetcher to keep the US entries of THE World University Rankings 2027 (168 ranked, plus three “reporters” with no position), ARWU 2025 (183) and the CWTS Leiden Ranking Open Edition 2026 (288, North America, all fields, 2021–2024). `scripts/build_table.py` matches THE and ARWU by Wikidata identifier (`scripts/fetch_wikidata.py`, by IPEDS ID), then by name, then by a hand-checked list of 22 entries whose names differ (“Penn State (Main campus)”, “Mizzou – University of Missouri”). Every ranked THE and ARWU entry is matched. Leiden matches by ROR ID: 285 of 288. Leiden counts Rutgers as one university, credited to New Brunswick, and the Mayo Clinic as a whole.

- **PCA 1 tracks both:** ρ 0.57 with the world position (216 universities) and 0.55 with Leiden (285).
- **AI exposure.** Both place universities with more AI exposure higher (ρ 0.28 and 0.27).
- **The 21 measures rebuild the rankings.** A ridge regression, scored by 20-fold cross-validation: world position R² 0.87, typically within 17 places; Leiden R² 0.99, within 8 places. Leiden is almost papers × highly cited share, which are two of the measures.
- **What the world rankings reward:** research output, then highly cited papers, graduation rate and fame.
- **Placed higher than their measures predict:** Rockefeller, City College of New York, Illinois Tech, UTHealth Houston. **Lower:** Michigan Tech, North Dakota State, Alabama, Lehigh.

## Make your university #1

The [Make it #1 page](https://sthsci.github.io/cooked-whatif/universities/number-one.html#e=us) has a US edition: press **US** at the top, or type any US university. `scripts/number_one.py` builds it with the UK solver.

- **Rebuilding the tables.** THE gets global profile, papers, highly cited share, doctorates per graduate, international graduates and faculty per student; ARWU gets profile, papers and highly cited share; Leiden gets papers and highly cited share. The rebuilt recipes follow the real tables at Spearman ρ: THE 0.96 (papers 49%, highly cited 23%, doctorates 12%, profile 10%, international 6%), ARWU 0.93 (papers 50%, highly cited 37%, profile 13%), Leiden 0.95 (papers and highly cited 50% each).
- **24 measures:** the nine standard ones (the six above plus graduate pay, graduation rate and selectivity) and fifteen creative ones (pay above the field mix, Pell grant students, low AI exposure, hands-on work, small size or scale, field breadth or focus, gender balance, STEM, arts and humanities, health or business share, age or youth). Standardised across the 698 and capped at 4 SD; a missing value counts as average.
- **351 peer groups:** state, Census region, AAU, HBCUs, land-grant universities, public or private, Carnegie class, size band, profile, founding year, and pairs of a place and a kind.
- **Result** with the least fudge: 9 universities reach #1 by re-weighting a table's own measures, 461 need a measure the tables don't use, 228 need a smaller field (most often outside the AAU, among public universities, or in one region), and none need anything goes. THE is the least-fudge table for 602 universities, ARWU for 85 and Leiden for 11.
- **Believability** (`scripts/believable.py`, the UK model on the three US tables, 21 explaining measures): NUTS in PyMC, 4 chains × 2,000 draws after 3,000 tuning steps; largest R-hat 1.001, smallest bulk ESS about 2,000, no divergences. Table noise: Leiden 0.06, ARWU 0.13, THE 0.93, so the shared standing leans on research volume (+0.44 SD) and highly cited share (+0.11). The rebuilt real recipes score 82% (THE), 78% (ARWU) and 59% (Leiden); across the 698 least-fudge recipes the four grades get 165, 307, 153 and 73 universities. Honest odds of #1 among all US universities: Harvard 36%, Stanford 10%, MIT 4%.

## Caveats

- **AI exposure is not job loss.** The Microsoft score measures how much of a job's work people already do successfully with an AI chatbot. The field-to-job mixes are judgement calls made with Claude; the crosswalk check above gives a sense of how much they matter.
- **Scorecard earnings** cover only students who received federal aid, and pay ten years on counts everyone who started, graduated or not.
- **Research outside Leiden is estimated.** OpenAlex counts every work it links to an institution, so its counts are scaled; 402 universities, mostly small, rely on it.
- **Fame is a rough stand-in.** Language-edition counts reward universities with an international profile and can be inflated by machine-translated stubs.

## Rebuilding

Downloaded files are kept in `data/sources/raw/` (not committed) and read with `python3 -I`.

```
python3 scripts/fetch_sources.py        # IPEDS HD2023, C2023_A, CIP-SOC crosswalk, College Scorecard (data/sources/raw/)
python3 -I scripts/prepare_sources.py   # data/sources/ipeds_*.csv, scorecard_*.csv, cip_soc_crosswalk.csv
python3 scripts/fetch_wikidata.py       # data/sources/wikidata.csv (by IPEDS ID)
python3 scripts/fetch_rankings.py       # data/sources/{the_wur_2027_us,arwu_2025_us,leiden_open_2026_us}.csv
python3 scripts/fetch_openalex.py       # data/sources/openalex.csv (keyless, about 45 requests)
python3 -I scripts/build_table.py       # data/universities.csv, fields.csv
python3 -I scripts/analyse.py prepare   # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh   # data/bonsai_output/ (see the script for setup)
python3 -I scripts/analyse.py finish    # PCA, UMAP, families, rankings; writes data.js and preview.js
python3 -I scripts/number_one.py        # number-one-data.js for the Make it #1 page (US edition)
python3 -I scripts/believable.py        # believable-data.js (PyMC + Numba, about 3 minutes)
```

## Data licences

IPEDS, the College Scorecard and the NCES CIP–SOC crosswalk are US government works in the public domain. Microsoft Research *Working with AI* data v1.1: CC BY 4.0. CWTS Leiden Ranking Open Edition: CC0. OpenAlex and Wikidata: CC0. THE and ARWU: positions only. Bonsai: CC BY-NC 4.0 (de Groot, Morillo Leonardo, Pachkov & van Nimwegen).
