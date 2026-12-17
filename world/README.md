# Design the world's #1 university

Set your own weights on ten measures shared by 3,304 universities in the UK, the EU, the US, Canada, Australia and New Zealand, East Asia (mainland China, Taiwan, South Korea, Hong Kong, Macau), South and Southeast Asia and the Middle East, see which comes top, and download a card of your #1 as a PNG.

**Live: [sthsci.github.io/cooked-whatif/world](https://sthsci.github.io/cooked-whatif/world/)** · part of [cooked-whatif](../README.md)

> **Acknowledgement.** After the chart **“你的大学要凉了吗？” by @lesliedqbb** and **“How cooked is your job?” by @Ananth7e**. Built with Claude (Opus 5.5) as a test. It shows how much a ranking depends on its recipe; it is not a ranking of anyone. Not affiliated with or endorsed by either author, any university or any data provider. Both credits are printed on every downloaded card.

## How it works

- **The pool.** Every university in the [UK](../universities/README.md) (149), [EU](../eu/README.md) (766), [US](../us/README.md) (698), [Canada](../canada/README.md) (71), [Australia & New Zealand](../anz/README.md) (50), [East Asia](../east-asia/README.md) (689), [South & Southeast Asia](../south-asia/README.md) (564) and [Middle East](../middle-east/README.md) (317) editions. Each edition chose its universities in its own way. The page reads the editions from the data, so a new edition only needs a `data/universities.csv` and `data/sources/openalex.csv` in the shared layout (see `NEW_EDITIONS` in `scripts/build_world.py`).
- **The measures.** Research volume (papers), highly cited papers, global profile (Wikipedia language editions), low AI exposure, hands-on work, age, gender balance, and the STEM, health and arts & humanities shares of graduates. Each is z-scored across the whole pool and capped at ±3.
- **The score** is the weighted average of a university's standardised measures, with the user's weights (0 to 10 each). A missing value counts as average, and the card says so for any weighted measure.
- **How solid is the #1?** Each weight is shaken at random by up to ±25%, 300 times; the page reports how often the same university stays top.
- **The card** is drawn on a canvas in the browser (1080 px wide, 4:5 or taller) with the ranking's name, the #1, the pool, the recipe with the winner's standing on each weighted measure, the robustness, four runners-up and the credits. Recipes are kept in the page address, so a link reproduces a card.

## Making the editions comparable

`scripts/build_world.py`:

- **Research.** Leiden Ranking Open Edition 2026 papers (full counting) and highly cited share wherever Leiden covers a university (2,374 of the 3,304; every university in the three newest editions). For the rest, OpenAlex works 2021–2024 are scaled to Leiden by the median ratio over universities both cover, and OpenAlex two-year mean citedness is calibrated to Leiden's highly cited share with a log-linear fit. The EU edition's own research figures (from ETER) are not used here, so every edition is on the same footing.
- **UK links.** The UK edition has no Wikidata, ROR or founding years, so `scripts/fetch_uk_wikidata.py` links its universities to Wikidata by UK Provider Reference Number (147 of 149).
- **STEM** leaves out medicine and health in every edition (the UK edition's own STEM share counts them).
- **Left out:** size and international students. The UK data used here (LEO) counts only UK-domiciled graduates, so neither would compare with the other editions' figures.

## Field mix estimated from research output

Mainland China and most countries in the South & Southeast Asia and Middle East editions publish no graduates by university and field, which every other edition uses for AI exposure, hands-on work and the STEM, health and arts shares. For those universities `scripts/research_proxy.py` estimates the field mix from what they publish, and World #1 and the map mark them "est." and †.

- **Input.** Leiden Ranking Open Edition 2026 papers 2021–2024 (fractional counting) in its five main fields, for all 3,048 Leiden universities (`scripts/leiden_fields.py`, six requests, CC0). Every university in these editions is in Leiden.
- **Model.** A fitted matrix spreads each Leiden field over the eleven ISCED-F broad fields of graduates, which absorbs how differently fields publish (medicine publishes far more per graduate than business or teacher training). Words in a university's name add to that: "medical" and "technology" are fitted. "Normal" or "teacher", "finance and economics", "foreign studies", "agricultural", "political science and law", "arts" and "sport" are too rare in the fitting editions to fit, so their graduate mixes were set by judgement, made with Claude like the job mixes in `eu/scripts/fields.py`. Each broad field gets an AI exposure and hands-on score by non-negative least squares on the same universities' graduate-based scores, then a linear fit puts the estimates on the graduate scale.
- **Fitting data.** 946 universities in the EU, US, Canada and East Asia editions that have both graduates by ISCED broad field and a Leiden entry (`data/sources/proxy_validation_graduates.csv`, taken before mainland China joined East Asia).
- **Validation.** Leave one edition out: fit on three editions, test on the fourth. Correlation with the graduate-based figures:

  | | Pearson r | rank correlation |
  |---|---|---|
  | AI exposure | 0.71 | 0.34 |
  | AI exposure, East Asia alone | 0.83 | 0.68 |
  | Hands-on work | 0.72 | |
  | STEM share | 0.77 | |
  | Health share | 0.82 | |
  | Business share | 0.57 | |
  | Arts & humanities share | 0.21 | |

  It tells medical, technical, teacher-training, business and comprehensive universities apart well, but ranks one comprehensive university against another only roughly. Turkey's 120 universities, which have graduate data by faculty but were never used for fitting, are a fair test: AI exposure r 0.66 (rank correlation 0.53), hands-on 0.69, STEM 0.70, health 0.77. The UK and Australia & New Zealand editions, also never used for fitting, do worse on AI exposure (r 0.44 and 0.14): almost all their universities are comprehensive.
- **Not estimated:** the share of women. Where a country publishes it, the edition uses it; otherwise it is missing and counts as average.

## Every university on one map

**[sthsci.github.io/cooked-whatif/world/atlas.html](https://sthsci.github.io/cooked-whatif/world/atlas.html)** puts the same 3,304 universities on one map with PCA, UMAP and t-SNE (`scripts/embed_world.py`, written to `atlas.js`, `atlas-preview.js` and `data/atlas.csv`), and on a Bonsai tree (`scripts/bonsai_world.py` and `scripts/run_bonsai.sh`, written to `atlas-bonsai.js` and `data/atlas_bonsai.csv`). Two more views do no folding: Research, and Fame & fees.

- **Features.** Eleven: the ten measures above, except that the share of women graduates is used as it is (not its distance from 50%), so mostly-women and mostly-men universities land apart, plus tuition (below). Research volume, profile and age are logged, tuition after adding $1,000 so that free counts; each measure is z-scored across the pool and capped at ±3; a missing value counts as average.
- **Maps.** PCA (first four components; PC1 30%, PC2 20%; tuition loads mostly on PC3 and PC4, with age and global profile), UMAP (30 neighbours, minimum distance 0.35) and t-SNE (perplexity 40, PCA start), all seeded. Switching method animates each university from one layout to the other.
- **How faithful.** Of each university's 10 nearest neighbours in the eleven measures, t-SNE keeps 54% among its 10 nearest dots, UMAP 32% and PCA 8% (trustworthiness 0.99, 0.94 and 0.81). The Bonsai tree keeps 43% along its branches (20% straight across the drawing; trustworthiness 0.90). Over all pairs of universities, Spearman's ρ between distances in the eleven measures and on the picture is 0.74 along the Bonsai branches, 0.77 for PCA, 0.55 for UMAP and 0.56 for t-SNE (a sample of 400,000 pairs). Bonsai also weighs values by their error bars and treats gaps as unknown, while this check counts a gap as average, so plain Euclidean distance is not quite its own yardstick.
- **Bonsai tree.** The official [Bonsai](https://github.com/dhdegroot/Bonsai-data-representation) code (de Groot, Morillo Leonardo, Pachkov & van Nimwegen, University of Basel; commit `1b20c6a`, the same as the regional editions' trees) reconstructs the maximum-likelihood tree of all 3,304 universities on the same eleven measures, all kept and not rescaled. Every value carries an error bar in z units: 0.1 where measured (for tuition, a university's own fee or one set by law), 0.5 where estimated (research figures from OpenAlex outside the Leiden Ranking, field shares from the research proxy, or a country's typical fee), and 5 where missing, so a gap carries almost no information instead of counting as average. Settings are in `scripts/run_bonsai.sh` (15 nearest neighbours, 300 random NNI moves, 4 random trees; one thread per process). The tree has 3,304 leaves, one per university, and 2,974 inner nodes; it took about 40 minutes on 4 cores. The atlas draws it with Bonsai-scout's equal-angle and equal-daylight layout; inner nodes are branch points, not universities. Pinning a university traces its neighbours along the branches, and its card lists its three nearest universities along the branches.
- **Profile groups.** k-means with k = 7, named from the centroids: famous research universities, younger comprehensive universities, technical universities, medical and health universities, desk-based teaching universities, arts and humanities colleges, and hands-on teaching universities. Silhouette scores are low (about 0.17 for any k from 5 to 10), so these are a convenient partition, not natural clusters.
- **Neighbours.** Each card lists the three universities most alike in all eleven measures and the most alike in another region; pinning a university draws lines to them, which shows what each map keeps and loses.
- **Regions.** 26% of each university's 10 nearest neighbours are in another region, against about 82% if region made no difference (38% before tuition was added: fees are mostly set country by country). Part of that is real, and part is each edition classifying fields slightly differently, or estimating them from research output.
- **Tuition.** What a home student pays a year in tuition and compulsory fees for a full-time first degree, at sticker price, for the latest year available, in `data/tuition.csv` with its source and basis for every university. Regional files and sources are described in [`data/sources/tuition/README.md`](data/sources/tuition/README.md); `scripts/tuition_world.py` merges them and converts to US dollars at purchasing power for household consumption (World Bank, for the fee's year; Taiwan from the ADB's ICP 2021). 2,506 of the 3,304 universities have a figure: 1,129 their own, 1,097 a fee set by law (430 are free) and 280 a typical figure for their country and sector. Coverage is thinnest in South and Southeast Asia (61 of 564), where fees are mostly neither regulated nor published in one place. In the maps a missing fee counts as average; in the Bonsai tree it gets an error bar of 5, and a country's typical fee one of 0.5.
- **Fame & fees view.** No folding: tuition across (symmetric log scale, so free is on it) and, up, global profile against look-alikes. For each university, its 15 nearest universities in research volume, highly cited share and the STEM, health and arts shares (standardised as above) give an expected fame (log Wikipedia languages, z-scored); the score is its own fame minus that average. Positive means better known than its look-alikes (overrated?), negative less known (underrated?). The look-alikes explain 49% of the spread in fame. Age and fees are left out of the comparison on purpose. 2,490 universities have both a fee and a score; the quadrants split at zero and at their median fee ($3,600). Among the most better known than their look-alikes are Carnegie Mellon, Karolinska, UC San Francisco, TU Berlin and Sharif University of Technology. Written by `scripts/embed_world.py` into `atlas.js` (and `fame_vs_lookalikes` in `data/atlas.csv`).
- **Research view.** No folding: research volume across (log scale) and highly cited share up, the first two of the eleven measures. It adds the state-level research organisations of the [Research powerhouses](../research/README.md) page as diamonds, read from `../research/orgs.js` on the same scale. They have no graduates, so they appear in this view only. The 22 universities with no research figures are left out of it.

## Make your university #1: world edition

The [Make it #1 page](https://sthsci.github.io/cooked-whatif/universities/number-one.html#e=world) has a world edition over the same 3,304 universities, with the method of the [UK edition](../universities/README.md#make-your-university-1): rebuild each table's recipe, then find the smallest change to it (points of weight moved) that puts a chosen university first, escalating only when it has to. `scripts/number_one.py` loads the UK edition's solver and writes `number-one-data.js`; `scripts/believable.py` writes `believable-data.js`.

- **Tables.** THE World University Rankings 2027 and ARWU 2025, at their world positions, the same editions for every region; a banded position counts as the middle of the band. The UK edition's own THE and ARWU figures are earlier editions, so its universities were matched by name to the THE 2027 and ARWU 2025 lists (`data/sources/the_wur_2027_uk.csv`, `arwu_2025_uk.csv`, with aliases for renamed universities such as UCL and the University of Lancashire): 107 in THE, 57 in ARWU. Leiden publishes no single ranking, so its position is by number of highly cited papers among the universities here.
- **Measures.** Twelve, z-scored across all 3,304 and capped at 4 standard deviations; a missing value counts as average. Only three are shared by every region and close to what the world tables measure: global profile, research volume and highly cited share. THE and ARWU are rebuilt on all three, Leiden on the last two. Rebuilt recipes follow the real tables at Spearman ρ = 0.87 (THE, 1,495 ranked here), 0.83 (ARWU, 901) and 0.92 (Leiden, 2,374). The other nine are low AI exposure, hands-on work, gender balance, the STEM, arts and humanities, health and business shares, age and youth (business share is missing for the UK). Size and international students are left out, as on World #1.
- **Peer groups.** Regions, continents (Europe, North America, Asia, and everywhere outside Europe and North America), countries, states, provinces and UK nations, STEM-, arts-, health- or business-led universities, the oldest (before 1800) and the youngest (since 1970, since 2000), universities inside or outside the Leiden Ranking, and a place paired with one of the others: 575 groups of 5 or more. A field picked to suit (level 4) is stored as a rule, a measure and a university, and expanded by the page.
- **Result.** With the least fudge across the three tables, 2 universities reach #1 by a tweak (Harvard is already first in the rebuilt THE recipe), 253 need a reframe, 2,541 a smaller field, and 508 anything goes. About 4 minutes on 12 cores.
- **Believability.** The same Bayesian model as the EU and US editions, on eleven measures, 4 chains × 1,000 draws after 2,000 tuning steps; 100 posterior draws are kept, so the file stays under 2 MB. No divergences. The spread not explained by the measures is close to zero and mixes slowly (largest R-hat 1.03, smallest bulk ESS about 150). Table noise: Leiden 0.09, ARWU 0.28, THE 0.75. The shared standing rests on research volume (+0.61 SD) and highly cited share (+0.16); the rest are close to zero. The rebuilt real recipes score 54% (THE) to 63% (ARWU). Honest odds of #1 among all 3,304: Harvard 33%, Tsinghua 7%, Zhejiang 5%, Shanghai Jiao Tong and Stanford 3.5% each.

## Rebuilding

```
python3 -I scripts/fetch_uk_wikidata.py                                              # data/sources/uk_wikidata.csv
python3 -I ../us/scripts/fetch_openalex.py RORS.txt data/sources/openalex_uk_eu.csv    # RORs of the UK and EU universities
python3 -I scripts/leiden_fields.py --fetch                                         # data/sources/leiden_fields_2026.csv
python3 -I scripts/research_proxy.py --fit                                           # data/research_proxy.json (model and validation)
python3 -I scripts/research_proxy.py --apply RORS.txt OUT.csv                        # field mix for universities with no graduate data
python3 -I scripts/build_world.py                                                    # data/world.csv, data.js
python3 -I scripts/tuition_us_uk.py IC2023_AY.csv                                     # data/sources/tuition/us.csv, uk.csv (IPEDS IC2023_AY file)
python3 -I scripts/tuition_eu.py INPUT RAW; tuition_ca_anz.py; tuition_ea.py; ...     # other regions (see data/sources/tuition/README.md)
python3 -I scripts/tuition_world.py                                                  # data/tuition.csv (US$ at purchasing power)
python3 -I scripts/embed_world.py                                                    # atlas.js, atlas-preview.js, data/atlas.csv
python3 -I scripts/bonsai_world.py prep                                              # data/bonsai_input/
BONSAI_DIR=... PYTHON=... NP=4 scripts/run_bonsai.sh                                 # Bonsai tree, then atlas-bonsai.js, data/atlas_bonsai.csv
python3 -I scripts/number_one.py                                                     # number-one-data.js, world edition of Make it #1
python3 -I scripts/believable.py                                                     # believable-data.js (PyMC and Numba, about 6 minutes)
```

The atlas's Fame & fees view is after the chart “The most overrated universities :)” by @shokhkarim1212, with its own definition of “overrated” (above); not affiliated with or endorsed by its author.
