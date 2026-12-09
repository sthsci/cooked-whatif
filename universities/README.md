# How exposed to AI is your university?

An interactive map of all 149 UK universities, each treated as the sum of its courses. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 18 more measures of pay, entry grades, students, research and subject mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other.

**Live: [sthsci.github.io/cooked-whatif/universities](https://sthsci.github.io/cooked-whatif/universities/)** · part of [cooked-whatif](../README.md), with the Imperial programmes edition

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. That chart placed Chinese universities by fame (名气大 ↔ 谁啊?) and by how “cooked” they are (值 ↔ 凉了). This repository is simply a recreation of that idea for UK universities, built with Claude (Opus 5.5) as a test. The scoring follows the earlier [Imperial programmes edition](../imperial/), itself a recreation of “How cooked is your job?” by @Ananth7e. This project is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, the DfE, the OfS or UKRI.

## What's on the page

- **Map.** Start with the original chart: AI exposure (→) against fame (↑), with its quadrant labels. Put any of the 20 measures, the three PCA components or the UMAP axes on X, Y and Z, for a 1D distribution, a 2D scatter (strip plot for categories) or a rotatable 3D cloud. Colour by any other measure, by nation, by Russell Group membership or by Bonsai family.
- **Bonsai tree.** A radial tree of all 149 universities, reconstructed with the official Bonsai code. It is drawn as a circular cladogram, or with Bonsai's real branch lengths. Branches take a colour when every university below them shares a category.
- **PCA section.** A scree plot, a 20 × 20 correlation heatmap, the loadings, the universities at each end of every component, and biplots.
- **UMAP and Bonsai results.** A small UMAP map and Bonsai tree coloured by family, a table showing how faithfully each picture keeps the real distances, a heatmap of each family's profile across all 20 measures, and a card for each family with its members.
- **League tables against the analysis.** Eight league-table measures sit beside the 20: the Complete University Guide, Guardian and Times guides, QS, THE and ARWU, plus a UK average and a UK position in the world tables. They can be used as axes, and a results section compares them with the analysis: predicted against actual position, what the tables reward, over- and under-placed universities, position by Bonsai family, how much of each table each picture holds, and how the tables agree with each other.
- **University cards.** Each card shows the university's rank on every measure, its biggest subjects (with each subject's AI exposure and that university's own 5-year pay), its five closest universities on the Bonsai tree, and its league-table positions next to the position its measures predict. Search also finds new names (e.g. Bolton → University of Greater Manchester).
- **Table, figure style panel and export.** Export any chart, the tree or the results figures as PNG, SVG or PDF. There is also a comments thread.

## The 20 measures

| Measure | Source |
|---|---|
| AI exposure | Each subject's typical graduate jobs, scored with Microsoft Research's AI applicability (data v1.1), weighted by the university's real mix of graduates by subject (LEO) |
| Fame | English Wikipedia page views, Nov 2025 – Oct 2026 |
| Pay after 1 and 5 years, pay growth | DfE LEO graduate outcomes, tax year 2022-23 (median earnings, all subjects) |
| Pay premium | 5-year pay against what the same subject mix earns at national subject medians |
| In work or study (5 y), further study (1 y) | LEO |
| Entry grades | Estimated average A-level points from LEO's prior-attainment bands |
| Women; graduates from low-participation areas (POLAR4 Q1) | LEO characteristics |
| Hands-on work | Microsoft physical-task weights on O*NET, via the same subject-to-job mixes |
| Subject breadth, STEM, health, arts & humanities shares | LEO subject mix (35 CAH2 groups) |
| Student satisfaction | NSS 2026, average positivity of the themes (all undergraduates) |
| Research quality (GPA), research power | REF 2021 quality profiles, staff-weighted |
| Size | Graduates in the latest LEO cohort |

## Analysis

- **PCA** (scikit-learn) on the 20 standardised measures. Pay, research power, fame and size are logged; missing values are filled with the median. With the current data:
  - **PC1 (36%)** is prestige: 5-year pay, research power, early pay, fame and entry grades all load together.
  - **PC2 (17%)** runs from arts and humanities and higher AI exposure to health and STEM.
  - **PC3 (13%)** runs from desk-based, AI-exposed teaching to hands-on subjects.
- **UMAP** (umap-learn; 12 neighbours, min_dist 0.25, seed 42) gives 2D and 3D embeddings.
- **Bonsai.** The official code from [dhdegroot/Bonsai-data-representation](https://github.com/dhdegroot/Bonsai-data-representation) (commit `1b20c6a`) reconstructs the maximum-likelihood tree. Bonsai takes each object's features plus their standard deviations, so every value here carries an error bar in z units:
  - sampling error from the number of graduates or survey responses;
  - an allowance for the subject-to-job assumptions behind AI exposure and hands-on work;
  - a very wide error bar (5 SD) where a value was missing.

  Settings are in `scripts/run_bonsai.sh`: all 20 features kept, no rescaling, 15 nearest neighbours, 300 random NNI moves, 4 random trees. The tree is cut into **Bonsai families** top-down. The biggest clade is split until seven clades of at least six universities remain; smaller side branches form a “Small branches” group. Each family is described by the three measures where its average stands out most.

### How faithful is each picture?

The table compares the drawn distances between universities with the true distances across all 20 standardised measures. Distance correlation is Spearman's ρ over all 11,026 pairs; neighbours kept is the share of each university's 10 true nearest neighbours that stay among its 10 nearest.

| Picture | Distance correlation | Neighbours kept |
|---|---|---|
| Bonsai tree (distance along branches) | 0.88 | 60% |
| PCA, 2 components | 0.83 | 47% |
| PCA, 3 components | 0.92 | 59% |
| UMAP 2D | 0.59 | 60% |
| UMAP 3D | 0.68 | 63% |

Among flat pictures, the tree keeps the overall layout best and the local neighbourhoods as well as UMAP. The three-dimensional views each beat it on one measure. (Bonsai also weights values by their error bars, so plain Euclidean distance is not quite its own yardstick.)

### Some findings

- **AI exposure rises with prestige.** Across universities it correlates with fame (Spearman ρ = 0.44), entry grades (0.43) and REF GPA (0.45). Russell Group universities average 0.234, against 0.221 for the rest. Elite universities teach more economics, politics, maths, languages and humanities, the subjects whose typical jobs are most desk-based. Health-heavy and specialist institutions sit lowest.
- **Lowest AI exposure:** St George's, University of London (0.140); Royal Veterinary College; Writtle; Cumbria; Hartpury; Harper Adams. **Highest:** SOAS (0.271), LSE, Royal Holloway, Birkbeck, Goldsmiths, Durham.
- AI exposure is strongly tied to hands-on work (ρ = −0.66) and health share (−0.54). It is lower where more graduates are women (−0.40) or come from low-participation areas (−0.31).
- The Bonsai families line up with the UMAP clusters. Examples: big civic Russell Group universities with Oxford, Cambridge, Imperial, UCL and KCL; campus research universities; modern professional universities; arts and creative institutions; health, education and land-based universities.

## League tables against the analysis

League tables are compared with the analysis, never fed into it, so PCA, UMAP and Bonsai stay independent of them. Positions come from the rankings box on each university's English Wikipedia article (`scripts/fetch_rankings.py`, retrieved 6 December 2026): Complete University Guide 2027, Guardian University Guide 2027, Times & Sunday Times Good University Guide 2027, QS World 2027, THE World 2026 and ARWU 2026. The **UK average** orders universities by the mean of their positions in at least two of the three UK guides (128 universities). The **world position** orders UK universities by the geometric mean of their QS and THE positions (108 universities). World bands such as 151–200 count as their midpoint.

What comes out (`scripts/analyse.py finish`):

- **PCA 1 is close to a league table.** Spearman ρ between standing and PCA 1 is 0.78 for the UK average and 0.93 for the world position.
- **Higher-placed universities have more AI exposure:** ρ 0.39 (UK) and 0.47 (world). More of their graduates go into desk-based professional jobs, where AI chatbots are most applicable.
- **The 20 measures rebuild most of the tables.** A ridge regression scored leave-one-out gives R² 0.72 for the UK average, typically within 14 places. For the world position it gives R² 0.92, within 6 places. The UK guides reward research quality, student satisfaction and entry grades. The world rankings reward research power above all.
- **Every picture holds about the same share of the table.** We predicted each university's position from its five nearest ranked neighbours. For the UK average, the result scores ρ 0.71 in the full 20 dimensions, 0.70 in 2D PCA, 0.70 in 2D UMAP and 0.73 on the Bonsai tree. AI exposure alone scores 0.21, and entry grades alone 0.62.

The tables use some of the same public data (entry grades, NSS, REF, graduate outcomes), so part of this agreement is built in. Wikipedia editors update the rankings boxes by hand, so a few values may lag.

## Make your university #1

[`number-one.html`](https://sthsci.github.io/cooked-whatif/universities/number-one.html) takes a real league table's recipe and changes it as little as possible until a chosen university comes top. The page has UK, EU, US and world editions, switched at the top or by typing any university; this section covers the UK edition, and the [EU](../eu/README.md#make-your-university-1), [US](../us/README.md#make-your-university-1) and [world](../world/README.md#make-your-university-1-world-edition) READMEs cover the others.

- **Rebuilding the tables.** Each table (CUG, Guardian, Times, QS, THE, ARWU) is rebuilt from our nearest equivalents of what it says it measures, with non-negative weights fitted to its order of the UK universities it ranks and no weight above 50%. Each measure is centred on the universities the table ranks, so that the world tables, which rank only the research-heavy part of the field, are fitted on differences between those universities. The rebuilt recipes follow the real tables at Spearman ρ = 0.64 (Guardian) to 0.96 (QS).
- **The smallest change.** A linear program finds the weights closest to the table's recipe (fewest points of weight moved, L1 distance) under which the university leads everyone in the field. No weight may exceed 50%.
- **Escalation.** 1 Tweak: re-weight the table's own measures. 2 Reframe: bring in any other measure, including creative ones (low AI exposure, small size or scale, gender balance, subject mix). 3 Redraw the field: compare only with a peer group (nation, region, size band, mission group, subject profile, or a pair of these), largest first; inside a size band, size measures are not allowed. 4 Anything goes: single-measure rankings.
- **Result.** With the least fudge across the six tables, 18 universities reach #1 by a tweak, 87 need a reframe, 44 need a smaller field, and none need anything goes.

### How believable is it? (Bayesian)

[`scripts/believable.py`](scripts/believable.py) fits a model, in PyMC, of what the six tables agree on, and the page uses it to score every recipe.

- **Model.** Each university has a hidden standing θ = Xβ + τη, partly explained by 19 of our measures (pay after 1 year is left out, because pay after 5 years and pay growth already carry it). Each table sees the universities it ranks as a noisy, stretched copy, y = a<sub>t</sub> + b<sub>t</sub>(θ + ν<sub>t</sub>ε), where y is the normal score of a university's position among the UK universities that table ranks. CUG fixes the scale. The six noise levels ν<sub>t</sub> share a log-normal prior, and the model is non-centred throughout.
- **Fit.** NUTS, 4 chains × 1,500 draws after 2,500 tuning steps, compiled with Numba. Largest R-hat 1.005, smallest bulk ESS about 1,100, no divergences.
- **What it finds.** Table noise relative to the spread of standings: QS 0.23, THE 0.31, ARWU 0.32, CUG 0.51, Times 0.56, Guardian 0.95. Holding the other measures fixed, standing rises most with research volume (+0.47 SD), arts and humanities share, entry grades and research quality, and falls with size (−0.25).
- **Believability.** A believable league table is a posterior draw of the standings plus noise at the level a new table would have (ν<sub>new</sub> from the shared prior). A recipe's believability is the share of 200 such tables that agree with the standing less than the recipe's ranking does (Spearman ρ, within the field). The rebuilt real recipes score 12% (Guardian) to 61% (CUG). Grades: 25% or more "as believable as a real league table", 5–25% "raises an eyebrow", 1–5% "a stretch", under 1% "nobody would buy it". Across the 149 least-fudge recipes the four grades get 28, 43, 47 and 31 universities.
- **Honest odds.** How often a believable table, of the same field, puts the university first, in the top 3 or in the top 10 (2,000 simulated tables). For all UK universities: Oxford 26%, Cambridge 23%, Imperial 20%, UCL 7%.
- **Caveat.** The tables are used twice, once to learn the standing and once as the yardstick, so real tables look a little more believable than a truly new one would. Believability judges the whole table; honest odds judge the winner.

The page is an illustration of how much a ranking depends on its recipe, not a ranking. Rebuild its data with `python3 scripts/number_one.py` (writes `number-one-data.js`) and then `python3 scripts/believable.py` (writes `believable-data.js`; needs PyMC and Numba, about 1.5 minutes).

## Caveats

- **AI exposure is not job loss.** The Microsoft score measures how much of a job's work people already do successfully with an AI chatbot (US Bing Copilot use, 2024). Its authors stress that it does not measure replacement. The subject-to-job mixes in `scripts/subjects.py` are judgement calls made with Claude, not survey data.
- **The data has gaps.** LEO covers UK-domiciled first-degree graduates and does not include Northern Irish universities. Earnings are for graduates in sustained employment and are not adjusted for region. Pay growth compares cohorts within one tax year.
- **Fame is only a stand-in.** Wikipedia views are a rough proxy for how well known a university is.
- HESA's Discover Uni course data would allow a finer, course-level version, but its download is behind a bot check, so this build uses the DfE's open LEO subject-level data instead.

## Rebuilding

```
python3 scripts/prepare_sources.py <leo_provider_csv> <nss_summary_xlsx> <ref_profiles_xlsx>   # once, from the raw downloads
python3 scripts/build_table.py          # data/universities.csv, university_subjects.csv, subjects.csv
python3 scripts/fetch_wikipedia.py      # data/sources/wikipedia_pageviews.csv (slow, rate-limited)
python3 scripts/fetch_rankings.py       # data/sources/rankings_wikipedia.csv (league tables)
python3 scripts/analyse.py prepare      # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh
python3 scripts/analyse.py finish       # PCA, UMAP, Bonsai families -> data.js
python3 scripts/number_one.py           # number-one-data.js for the "Make your university #1" page
python3 scripts/believable.py           # believable-data.js: Bayesian believability and honest odds (PyMC + Numba)
```

The raw downloads are:

- **LEO:** “Download all data (ZIP)” on the DfE's *LEO Graduate outcomes provider level data*, 2022-23 release.
- **NSS:** OfS `NSS26_Summary_Taught_All_modes.xlsx`.
- **REF:** results2021.ref.ac.uk/profiles/export-all.

## Licences and credits

- Code: MIT (see `../LICENSE`).
- Idea: “你的大学要凉了吗？” by @lesliedqbb; scoring after “How cooked is your job?” by @Ananth7e.
- DfE LEO and OfS NSS: Open Government Licence v3.0. REF 2021: UKRI / Research England.
- Microsoft Research, *Working with AI* (Tomlinson, Jaffe, Wang, Counts & Suri): CC BY 4.0.
- Bonsai: de Groot, Morillo Leonardo, Pachkov & van Nimwegen, *Bonsai: Tree representations for distortion-free visualization and exploratory analysis of single-cell omics data* (bioRxiv 2025; Nature Biotechnology 2026). Code under CC BY-NC 4.0. It is used here only to compute the tree, which is stored in `data/bonsai_output/final_bonsai/`. No Bonsai code is redistributed.
- Page views: Wikimedia Foundation pageviews API. League-table positions: as recorded on English Wikipedia (CC BY-SA 4.0); the tables belong to their publishers.
