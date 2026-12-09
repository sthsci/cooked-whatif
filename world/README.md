# Design the world's #1 university

Set your own weights on ten measures shared by 2,017 universities in the UK, the EU, the US, Canada, Australia, New Zealand and East Asia (Taiwan, South Korea, Hong Kong), see which comes top, and download a card of your #1 as a PNG.

**Live: [sthsci.github.io/cooked-whatif/world](https://sthsci.github.io/cooked-whatif/world/)** · part of [cooked-whatif](../README.md)

> **Acknowledgement.** After the chart **“你的大学要凉了吗？” by @lesliedqbb** and **“How cooked is your job?” by @Ananth7e**. Built with Claude (Opus 5.5) as a test. It shows how much a ranking depends on its recipe; it is not a ranking of anyone. Not affiliated with or endorsed by either author, any university or any data provider. Both credits are printed on every downloaded card.

## How it works

- **The pool.** Every university in the [UK](../universities/README.md) (149), [EU](../eu/README.md) (766), [US](../us/README.md) (698), [Canada](../canada/README.md) (71), [Australia & New Zealand](../anz/README.md) (50) and [East Asia](../east-asia/README.md) (283) editions. Each edition chose its universities in its own way. The page reads the editions from the data, so a new edition only needs a `data/universities.csv` and `data/sources/openalex.csv` in the shared layout (see `NEW_EDITIONS` in `scripts/build_world.py`).
- **The measures.** Research volume (papers), highly cited papers, global profile (Wikipedia language editions), low AI exposure, hands-on work, age, gender balance, and the STEM, health and arts & humanities shares of graduates. Each is z-scored across the whole pool and capped at ±3.
- **The score** is the weighted average of a university's standardised measures, with the user's weights (0 to 10 each). A missing value counts as average, and the card says so for any weighted measure.
- **How solid is the #1?** Each weight is shaken at random by up to ±25%, 300 times; the page reports how often the same university stays top.
- **The card** is drawn on a canvas in the browser (1080 px wide, 4:5 or taller) with the ranking's name, the #1, the pool, the recipe with the winner's standing on each weighted measure, the robustness, four runners-up and the credits. Recipes are kept in the page address, so a link reproduces a card.

## Making the editions comparable

`scripts/build_world.py`:

- **Research.** Leiden Ranking Open Edition 2026 papers (full counting) and highly cited share wherever Leiden covers a university (1,087 of the 2,017). For the rest, OpenAlex works 2021–2024 are scaled to Leiden by the median ratio over universities both cover, and OpenAlex two-year mean citedness is calibrated to Leiden's highly cited share with a log-linear fit. The EU edition's own research figures (from ETER) are not used here, so every edition is on the same footing.
- **UK links.** The UK edition has no Wikidata, ROR or founding years, so `scripts/fetch_uk_wikidata.py` links its universities to Wikidata by UK Provider Reference Number (147 of 149).
- **STEM** leaves out medicine and health in every edition (the UK edition's own STEM share counts them).
- **Left out:** size and international students. The UK data used here (LEO) counts only UK-domiciled graduates, so neither would compare with the other editions' figures.

## Every university on one map

**[sthsci.github.io/cooked-whatif/world/atlas.html](https://sthsci.github.io/cooked-whatif/world/atlas.html)** puts the same 2,017 universities on one map with PCA, UMAP and t-SNE (`scripts/embed_world.py`, written to `atlas.js`, `atlas-preview.js` and `data/atlas.csv`).

- **Features.** The ten measures above, except that the share of women graduates is used as it is (not its distance from 50%), so mostly-women and mostly-men universities land apart. Research volume, profile and age are logged; each measure is z-scored across the pool and capped at ±3; a missing value counts as average.
- **Maps.** PCA (first four components; PC1 33%, PC2 22%), UMAP (30 neighbours, minimum distance 0.35) and t-SNE (perplexity 40, PCA start), all seeded. Switching method animates each university from one layout to the other.
- **How faithful.** Of each university's 10 nearest neighbours in the ten measures, t-SNE keeps 50% among its 10 nearest dots, UMAP 28% and PCA 12% (trustworthiness 0.98, 0.92 and 0.84).
- **Profile groups.** k-means with k = 7, named from the centroids: famous research universities, younger comprehensive universities, technical universities, medical and health universities, desk-based teaching universities, arts and humanities colleges, and hands-on teaching universities. Silhouette scores are low (about 0.17 for any k from 5 to 10), so these are a convenient partition, not natural clusters.
- **Neighbours.** Each card lists the three universities most alike in all ten measures and the most alike in another region; pinning a university draws lines to them, which shows what each map keeps and loses.
- **Regions.** 35% of each university's 10 nearest neighbours are in another region, against about 71% if region made no difference. Part of that is real, and part is each edition classifying fields slightly differently.

## Rebuilding

```
python3 -I scripts/fetch_uk_wikidata.py                                              # data/sources/uk_wikidata.csv
python3 -I ../us/scripts/fetch_openalex.py RORS.txt data/sources/openalex_uk_eu.csv    # RORs of the UK and EU universities
python3 -I scripts/build_world.py                                                    # data/world.csv, data.js
python3 -I scripts/embed_world.py                                                    # atlas.js, atlas-preview.js, data/atlas.csv
```
