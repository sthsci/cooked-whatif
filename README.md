<p align="center"><a href="https://sthsci.github.io/cooked-whatif/"><img src="assets/og/home.png" width="840" alt="High-Dimensional Universities: an open analysis of 3,990 universities. The map of all of them, turned by 120 degrees, is a dodo."></a></p>

<p align="center">
  <a href="https://sthsci.github.io/cooked-whatif/"><img src="https://img.shields.io/badge/site-live-0040c2" alt="Live site"></a>
  <a href="https://sthsci.github.io/cooked-whatif/methods/"><img src="https://img.shields.io/badge/edition-2026.12-1d3350" alt="Edition 2026.12"></a>
  <a href="https://doi.org/10.5281/zenodo.25598877"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25598877.svg" alt="DOI 10.5281/zenodo.25598877"></a>
  <a href="#cite-it"><img src="https://img.shields.io/badge/cite-APA%20%C2%B7%20BibTeX-c9780a" alt="How to cite"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-46536a" alt="Code: MIT licence"></a>
</p>

# High-Dimensional Universities

**How exposed to AI is your degree?** An open analysis of 3,990 universities in eight regions: research, AI exposure, pay, fees, retractions and more, on one map, with no single winner. **Live: [sthsci.github.io/cooked-whatif](https://sthsci.github.io/cooked-whatif/)**

The tags under a page's title say how its figures were made:

| Tag | Meaning |
|---|---|
| **Measured** | Counted or published by someone else: statistics offices, paper databases, registers |
| **Modelled** | Worked out from measured data by a model described here, with a range or an accuracy check where one is possible |
| **AI-rated** | Claude's impressions, averaged over four separate runs: opinions, not measurements |
| **Pilot** | A first try on a small sample |

## What is on the site

**All universities together**

| Page | What it shows | Folder |
|---|---|---|
| [Every university on one map](https://sthsci.github.io/cooked-whatif/world/atlas.html) | 3,990 universities placed by eleven measures with PCA, UMAP, t-SNE and a Bonsai tree; coloured by region, by profile group (k-means or a mixture model) or by any measure; a Research view with national research organisations, and a view of fame against fees | [`world/`](world/README.md) |
| [University profiles](https://sthsci.github.io/cooked-whatif/university/) | A page for each university: every measure against the world and its own region, its closest matches, any two side by side, and the whole table to sort and filter | [`university/`](university/) |
| [Design your own ranking](https://sthsci.github.io/cooked-whatif/world/) | Set your own weights on ten measures, see which university comes top, download its card | [`world/`](world/README.md) |
| [Make any university #1](https://sthsci.github.io/cooked-whatif/universities/number-one.html) | The smallest change to a real league table's recipe that puts a university on top, with a fudge meter and a believability score | [`universities/`](universities/README.md), [`world/`](world/README.md#make-your-university-1-world-edition) |
| [Research powerhouses](https://sthsci.github.io/cooked-whatif/research/) | 107 national research organisations (CAS, CNRS, Max Planck, NIH, RIKEN, CERN…) against every university on research volume and highly cited share | [`research/`](research/README.md) |
| [Research funding](https://sthsci.github.io/cooked-whatif/funding/) | Who wins the grants of 90 funders, one funder at a time: ERC (also by host country), UKRI by council, NIH and NSF, the national funders of Hong Kong, Japan, mainland China, Singapore, South Korea and Taiwan; apart from them, 56 charities, foundations and academies; and what companies pay, drug maker by drug maker in the United States and in total in seven places | [`funding/`](funding/README.md) |
| [Retraction index](https://sthsci.github.io/cooked-whatif/retractions/) | Retracted papers per 10,000 published at 3,401 universities, 2015–2024, and why; only counts per university are published | [`retractions/`](retractions/README.md) |

**By region**

| Page | Universities | Where the mix of subjects comes from | Folder |
|---|---|---|---|
| [Europe](https://sthsci.github.io/cooked-whatif/europe/) | 1,093 in 48 countries, from Iceland to Russia | Graduates by field for the UK (Graduate Outcomes) and for the EU, Switzerland, Norway, Serbia, Kosovo and Montenegro (ETER); estimated from research output elsewhere | [`europe/`](europe/) |
| [North America](https://sthsci.github.io/cooked-whatif/north-america/) | 801 in the US, Canada and Mexico | Graduates by field, from IPEDS and Statistics Canada; estimated from research output for Mexico | [`north-america/`](north-america/) |
| [South America](https://sthsci.github.io/cooked-whatif/south-america/) | 197 in 9 countries, 116 of them in Brazil | Estimated from research output: no country here publishes graduates by university and field in a form this site can use | [`south-america/`](south-america/) |
| [Africa](https://sthsci.github.io/cooked-whatif/africa/) | 202 in 50 countries, Egypt among them | Estimated from research output: no country here publishes graduates by university and field in a form this site can use | [`africa/`](africa/) |
| [Middle East](https://sthsci.github.io/cooked-whatif/middle-east/) | 286 | Graduates by faculty for Turkey, from YÖK; estimated from research output elsewhere | [`middle-east/`](middle-east/README.md) |
| [South and Southeast Asia](https://sthsci.github.io/cooked-whatif/south-asia/) | 564 in 13 countries | Estimated from research output: no country here publishes graduates by university and field | [`south-asia/`](south-asia/README.md) |
| [East Asia](https://sthsci.github.io/cooked-whatif/east-asia/) | 797 | Graduates by field for Taiwan, South Korea and Hong Kong; estimated from research output for mainland China and Macau | [`east-asia/`](east-asia/README.md) |
| [Australia and New Zealand](https://sthsci.github.io/cooked-whatif/anz/) | 42 and 8 | Award completions, from the Department of Education, TEQSA, Education Counts and the TEC | [`anz/`](anz/README.md) |

**A closer look at one country, or a few**

| Page | Universities | Where the mix of subjects comes from | Folder |
|---|---|---|---|
| [United Kingdom](https://sthsci.github.io/cooked-whatif/universities/) | 149 | Graduate outcomes by course and subject; also how six league tables compare with the analysis | [`universities/`](universities/README.md) |
| [EU + Switzerland](https://sthsci.github.io/cooked-whatif/eu/) | 778 in the 27 EU countries and Switzerland | Graduates by field, from ETER | [`eu/`](eu/README.md) |
| [United States](https://sthsci.github.io/cooked-whatif/us/) | 698 | Graduates by field, from IPEDS; pay from the College Scorecard | [`us/`](us/README.md) |
| [Canada](https://sthsci.github.io/cooked-whatif/canada/) | 71 | Graduates by field, from Statistics Canada | [`canada/`](canada/README.md) |

Two countries have a folder of their own, because they were first built apart from their region, from research output alone, and then joined its edition page in full: Switzerland the EU + Switzerland page, Japan the East Asia page. Switzerland's mix of subjects now comes from ETER, as for the EU-27; Japan's is still estimated from research output, as mainland China's is.

| Country | Universities | Where the mix of subjects comes from | Folder |
|---|---|---|---|
| [Switzerland](https://sthsci.github.io/cooked-whatif/eu/), on the EU + Switzerland page | 12 | Graduates by field, from ETER, as for the EU-27; the folder keeps the research-proxy build it joined with | [`switzerland/`](switzerland/README.md) |
| [Japan](https://sthsci.github.io/cooked-whatif/east-asia/), on the East Asia page | 108 | Estimated from research output; every Japanese institution the Leiden Ranking covers | [`japan/`](japan/README.md) |

**Students, research fields, careers and UK programmes**

| Page | What it shows | Folder |
|---|---|---|
| [How Claude rates the world's students](https://sthsci.github.io/cooked-whatif/students/) | Claude Opus 5.6's impressions of the students at 345 universities in 23 subjects: **computing & maths**: [computer science](https://sthsci.github.io/cooked-whatif/students/cs/), [statistics](https://sthsci.github.io/cooked-whatif/students/statistics/), [applied mathematics](https://sthsci.github.io/cooked-whatif/students/applied-maths/), [pure mathematics](https://sthsci.github.io/cooked-whatif/students/pure-maths/); **engineering**: [electrical & electronic engineering](https://sthsci.github.io/cooked-whatif/students/eee/), [mechanical engineering](https://sthsci.github.io/cooked-whatif/students/mechanical/), [aerospace engineering](https://sthsci.github.io/cooked-whatif/students/aerospace/), [civil engineering](https://sthsci.github.io/cooked-whatif/students/civil/), [chemical engineering](https://sthsci.github.io/cooked-whatif/students/chemical-eng/), [biomedical engineering](https://sthsci.github.io/cooked-whatif/students/biomedical-eng/), [industrial engineering](https://sthsci.github.io/cooked-whatif/students/industrial/), [energy & nuclear engineering](https://sthsci.github.io/cooked-whatif/students/energy/), [materials science](https://sthsci.github.io/cooked-whatif/students/materials/); **physical & earth sciences**: [physics](https://sthsci.github.io/cooked-whatif/students/physics/), [astronomy](https://sthsci.github.io/cooked-whatif/students/astronomy/), [chemistry](https://sthsci.github.io/cooked-whatif/students/chemistry/), [earth sciences](https://sthsci.github.io/cooked-whatif/students/earth/), [environmental science](https://sthsci.github.io/cooked-whatif/students/environment/); **life sciences**: [biology](https://sthsci.github.io/cooked-whatif/students/biology/), [biochemistry](https://sthsci.github.io/cooked-whatif/students/biochemistry/), [neuroscience](https://sthsci.github.io/cooked-whatif/students/neuroscience/), [pharmacology & pharmacy](https://sthsci.github.io/cooked-whatif/students/pharmacology/), [agricultural & food science](https://sthsci.github.io/cooked-whatif/students/agriculture/), set against measured facts and against where people at 345 companies studied | [`students/`](students/README.md) |
| [Twenty-three research fields](https://sthsci.github.io/cooked-whatif/students/#fields) | Claude Opus 5.6's impressions of the researchers at 668 universities, hospitals, institutes and a few companies: **life sciences**: [Cell immunology](https://sthsci.github.io/cooked-whatif/students/cell-immunology/), [T cell biology](https://sthsci.github.io/cooked-whatif/students/t-cells/), [B cell biology](https://sthsci.github.io/cooked-whatif/students/b-cells/), [NK cell biology](https://sthsci.github.io/cooked-whatif/students/nk-cells/), [Cell cycle](https://sthsci.github.io/cooked-whatif/students/cell-cycle/), [Developmental biology](https://sthsci.github.io/cooked-whatif/students/developmental-biology/), [Cancer cell plasticity](https://sthsci.github.io/cooked-whatif/students/cancer-plasticity/), [Nanomedicine](https://sthsci.github.io/cooked-whatif/students/nanomedicine/), [Protein folding & design](https://sthsci.github.io/cooked-whatif/students/protein-design/), [Ageing](https://sthsci.github.io/cooked-whatif/students/ageing/); **physics & materials**: [Theoretical physics](https://sthsci.github.io/cooked-whatif/students/theoretical-physics/), [Particle physics](https://sthsci.github.io/cooked-whatif/students/particle-physics/), [Polymer science](https://sthsci.github.io/cooked-whatif/students/polymers/), [Optoelectronic nanomaterials](https://sthsci.github.io/cooked-whatif/students/optoelectronics/), [Nanocatalysis](https://sthsci.github.io/cooked-whatif/students/nanocatalysis/), [Batteries](https://sthsci.github.io/cooked-whatif/students/batteries/), [Quantum computing](https://sthsci.github.io/cooked-whatif/students/quantum-computing/), [Fusion energy](https://sthsci.github.io/cooked-whatif/students/fusion/); **maths & computing**: [Mathematical biology](https://sthsci.github.io/cooked-whatif/students/mathematical-biology/), [Machine learning for science](https://sthsci.github.io/cooked-whatif/students/scientific-ml/), [AI & machine learning](https://sthsci.github.io/cooked-whatif/students/ai-research/), [Robotics](https://sthsci.github.io/cooked-whatif/students/robotics/), [Climate modelling](https://sthsci.github.io/cooked-whatif/students/climate-modelling/). Each has aspects of its own, a small interactive model and paper counts to check the opinions against | [`students/`](students/README.md#research-fields) |
| [Career paths (pilot)](https://sthsci.github.io/cooked-whatif/careers/) | What 4,770 people with a PhD in mathematics, computing, theoretical or experimental physics or the life sciences did next, from public ORCID records, with INSPIRE for physics; and 833 life scientists followed through their papers; only counts over groups are published | [`careers/`](careers/README.md) |
| [Imperial](https://sthsci.github.io/cooked-whatif/imperial/) and its [explorer](https://sthsci.github.io/cooked-whatif/imperial/explore.html) | 265 programmes on AI exposure and pay, and across 15 dimensions | [`imperial/`](imperial/README.md) |
| [Imperial's new logo](https://sthsci.github.io/cooked-whatif/imperial/new-logo.html) | Seven what-if models about the 2024 rebrand: a poll, 44 petitions, applications, rankings and the bill; facts with sources, opinion marked as opinion. The site shows only the old logo |
| [Oxford](https://sthsci.github.io/cooked-whatif/oxford/), [Cambridge](https://sthsci.github.io/cooked-whatif/cambridge/), [University of London](https://sthsci.github.io/cooked-whatif/london/) | 460 courses, 394 courses, and the subjects of 12 member institutions, on the same two axes | [`oxford/`](oxford/README.md), [`cambridge/`](cambridge/README.md), [`london/`](london/README.md) |

[How it works](https://sthsci.github.io/cooked-whatif/methods/) explains the measures, models, sources and known problems for the whole site; each folder's README has the details of its own data.

**The logo is the data.** A UMAP has no up or down. Turned by 120 degrees, this one is a dodo: medical universities make the leg, STEM-leaning ones the head. [`scripts/logo.py`](scripts/logo.py) traces it. Left unturned it is 牛牛 (niúniú), a cow: STEM-leaning universities make the muzzle, medical ones an ear, and the horns, the other ear and the face are drawn by hand.

## Cite it

Use the [project DOI](https://doi.org/10.5281/zenodo.25598877) to cite the project as a whole. It resolves to the latest archived release.

For the December 2026 edition, cite the archived version below.

> Marsian, J. (2026). *High-Dimensional Universities: an open analysis of 3,990 universities* (Version 2026.12) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25598878

```bibtex
@misc{hdu2026,
  author    = {Marsian, Jiggle},
  title     = {High-Dimensional Universities: an open analysis of 3,990 universities},
  year      = {2026},
  version   = {2026.12},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25598878},
  url       = {https://doi.org/10.5281/zenodo.25598878}
}
```

Please also cite the sources behind any figures you use. You can find their DOIs on the [methods page](https://sthsci.github.io/cooked-whatif/methods/#sources) and in [`assets/sources.js`](assets/sources.js). This hobby project has not been peer reviewed.

## Run it, change it

The site is static: no build step, no server. Serve the folder with `python3 -m http.server` and open `http://localhost:8000/`. Pages load D3 7.9.0 from cdnjs.

```
index.html, 404.html     home page and the page for wrong addresses
assets/                  shared by every page
  nav.js                 header, menus, search, tags, citations, update sign, visits, comments, footer; the register of pages
  brand.css, brand/      the look; logo, icons and the logo's map
  motion.js              small effects: tilting cards, ripples, sliding tabs and numbers (all off with "reduce motion")
  sources.js, find.js    every source with its DOI and licence; the list behind the search
  halftone.js            the halftone of the world map, the region cards and the dodo
  figure.js, home.js     style panel and export of figures; the home page's tables
  og/                    link-preview pictures, one per page, drawn by cards.html
university/, methods/, visitors/     profiles; how it works; visits to the site
world/                   the pool of all regions (data.js), the atlas (atlas.js, atlas-bonsai.js), tuition, and the scripts
                         for estimated subject mixes, profile groups and retractions
europe/ north-america/ south-america/ africa/ anz/ east-asia/ south-asia/ middle-east/
                         one regional edition each: page, data.js, source data and build scripts; the first three pages are made
                         from the Middle East's by scripts/region_page.py
universities/ eu/ us/ canada/
                         a closer look at the UK, the EU with Switzerland, the US and Canada, with figures only they publish
research/ funding/ retractions/ students/ careers/ imperial/ oxford/ cambridge/ london/
                         as in the tables above; cs/ only redirects to students/cs/
scripts/                 for the whole site (below), and for the Oxford, Cambridge and London pages
```

Scripts for the whole site, in this order after a change:

```
python3 -I scripts/region_table.py eu prepare   # Europe's table (na: North America, af: Africa); then the tree with
                                   # scripts/run_region_bonsai.sh, then `finish` in place of `prepare`
python3 -I scripts/region_page.py  # the pages of Europe, North America and Africa
python3 -I scripts/region_previews.py   # the halftone maps of the region cards
python3 -I scripts/profiles.py     # the profiles, the search list and the home page's tables, from every edition's data
python3 scripts/og_cards.py        # link-preview pictures, with headless Chrome
python3 -I scripts/visits_snapshot.py   # the visitors page's saved copy of the counts (about a minute); the page asks only for what is newer
python3 scripts/brand_head.py      # every page's head, ?v= stamps on scripts and styles, CITATION.cff, .zenodo.json
python3 -I scripts/logo.py         # only to redraw the logo
```

Rebuild the Oxford, Cambridge and London pages with:

```
python3 scripts/fetch_cambridge.py
python3 scripts/oxford_courses.py      # from the saved Oxford export; see the script for how it was read
python3 scripts/programmes.py all
python3 scripts/make_programme_pages.py
```

**Date of the last update.** Under the menu, every page shows when the site was last updated. Change `UPDATED` in `assets/nav.js` with every update.

**Visits.** The [visitors page](https://sthsci.github.io/cooked-whatif/visitors/) shows visits per day and views per page since `SINCE` in `assets/nav.js`. Both counters use [Abacus](https://abacus.jasoncameron.dev), a free service that only adds one to a number: no cookies, no accounts, nothing about the visitor. To use [GoatCounter](https://www.goatcounter.com) as well, make an account and put its code in `GOATCOUNTER`.

**Where visits come from.** The same page draws a world map of visits by country. The country comes from the time zone the browser reports, turned into a country code *in the browser* with the table in `assets/where.js`, which `scripts/build_where.py` builds from the [IANA time zone database](https://www.iana.org/time-zones) and Natural Earth (both public domain). No address is looked up, nothing about a visitor goes to any other service, and the counter keeps one running total per country, the same kind of number as the visits. A time zone is not an address: travellers, VPNs and clocks set elsewhere land in the wrong country, and a browser that reports no zone is counted as not placed. Abacus cannot be asked which keys it holds, so the page asks about a list of about seventy countries, the likeliest first, stops once the tallies reach the number of placed visits, and says so when they fall short. The coastlines are `visitors/coast.js`, built by `scripts/coarse_land.js` from the same Natural Earth topology as the world map.

**The dodo that asks for a comment.** After a reader has gone past about half the page, or stayed on it for a while, a dodo appears in the corner and offers a comment or a problem report, both on GitHub. Sent away it stays away for three months, after a comment for a year, and that is remembered in the browser only: nothing about it is counted or sent anywhere.

## Wording

The original charts call high-exposure jobs "cooked". These pages use neutral terms ("AI exposure", "more/less AI exposure") instead. The Microsoft Research score they rely on measures how much of a job's work people already do successfully with an AI chatbot. Its authors stress that it does not measure whether a job will be replaced.

## Colours and accessible mode

The page is white, charcoal and grey, so that colour always stands for data. The data colours start from those of the Nature journals, as listed in [ggsci](https://nanx.me/ggsci/), each moved a little so that it has a contrast of 3 to 1 with the page and colour-blind readers can tell every pair of regions apart; the differences are on the [methods page](https://sthsci.github.io/cooked-whatif/methods/#colours). These rules follow the scientific-visualization guide of [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) ([arXiv:2609.00065](https://arxiv.org/abs/2609.00065)). The site has no connection with the journals. The two main colours are still called `--navy` (charcoal) and `--gold` (a coral red) in the code. They live in `assets/paint.js` (scales) and `assets/brand.css` (names); no page has a palette of its own. The switch at the top right of every page, or `?accessible=1` in the address, turns on accessible mode: a shape for every colour, outlines, larger marks, signed numbers in the heat maps, darker text and underlined links. The choice is remembered on the visitor's device.

**Halftone and hatching.** The world map, the region cards, the home page's dodo and the link-preview images are drawn in halftone by `assets/halftone.js`: a screen of dots, bigger where there are more universities. The dodo has the screen only where no university sits, so it never covers a data dot. Hatching (`--hatch` in `assets/brand.css`) has one meaning, a figure that is estimated; do not use it for anything else. Charts keep plain marks.

## History

This repository merges two earlier ones: `imperial-cooked-whatif` (renamed to this repository) and `uk-uni-cooked-whatif`. The full history of both is kept. The old Imperial address, sthsci.github.io/imperial-cooked-whatif, forwards here.

## Licences

Code: MIT (see [`LICENSE`](LICENSE)). Data: each source's own licence, listed in each edition's README and on the methods page. University logos come from Wikimedia Commons under free licences, each listed in [`assets/logos/credits.csv`](assets/logos/credits.csv); they are trademarks of their universities, shown only to tell them apart, and not covered by the MIT licence. Imperial College London appears with its old logo on purpose. Badges with letters are drawn by this site.

## Acknowledgement

This site started from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**, which the university maps recreate; **@Ananth7e's “How cooked is your job?”** inspired the scoring and the programme maps. The atlas's Fame & fees view is after **“The most overrated universities :)” by @shokhkarim1212**. The Students pages follow **“How Claude Opus 5.6 rates CS majors” by Bryan Owens (@BryanOwens)** and **Sian Gooding's (@SianGooding) UK version** of it. The halftone pictures and the hatching follow **the twenty printed textures by @profpicsou**; they are drawn anew here, none of the images is copied. The idea of ranking universities and countries by ERC grants comes from **George J. Pappas's [ERC ranking](https://pappasgj.github.io/erc-ranking/)**; the research funding page counts the grants anew from CORDIS and checks itself against it. All credit for those ideas belongs to them. Everything here was built with Claude (Opus 5.5 and 5.6) as a test, at first of what the model could make from a screenshot. The small effects follow ideas from [Aceternity UI](https://ui.aceternity.com), [Animate UI](https://animate-ui.com), [React Bits](https://reactbits.dev) and [Motion Primitives](https://motion-primitives.com); the code is our own.

It is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, @shokhkarim1212, @BryanOwens, @SianGooding, @profpicsou, George J. Pappas, any university or ranking, any research funder, foundation, charity or academy named on the site, the DfE, the OfS, UKRI, the ETER consortium, Eurostat, the European Commission, the US Department of Education, Statistics Canada, Australia's Department of Education, TEQSA, New Zealand's Ministry of Education, the Tertiary Education Commission, Taiwan's or South Korea's Ministry of Education, KEDI, Hong Kong's University Grants Committee, Turkey's Council of Higher Education (YÖK), Malaysia's Ministry of Higher Education, Singapore's Ministry of Education, the World Bank or the Asian Development Bank.
