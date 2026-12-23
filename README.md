# How exposed to AI is your degree?

Interactive maps of higher education in the UK, the EU, the US, Canada, Australia and New Zealand, East Asia, South and Southeast Asia and the Middle East, scored by how much of graduates' typical work AI can already do ("AI exposure"), alongside pay, entry grades, research, fame and more, with national research organisations such as CAS, CNRS, the Max Planck Society and NIH set against the universities on research.

**Live: [sthsci.github.io/cooked-whatif](https://sthsci.github.io/cooked-whatif/)**

## Editions

| Page | What it shows | Folder |
|---|---|---|
| [UK universities](https://sthsci.github.io/cooked-whatif/universities/) | All 149 UK universities as the sum of their courses: AI exposure, fame and 18 more measures, with PCA, UMAP and a Bonsai tree | [`universities/`](universities/README.md) |
| [Make your university #1](https://sthsci.github.io/cooked-whatif/universities/number-one.html) | Pick any UK, EU or US university, or any of 3,304 worldwide: the smallest change to a real league table's recipe that puts it top (six UK tables; THE, ARWU and Leiden for the EU, the US and the world), with a fudge meter, a weights playground and a Bayesian believability score | [`universities/`](universities/README.md), [`eu/`](eu/README.md), [`us/`](us/README.md), [`world/`](world/README.md#make-your-university-1-world-edition) |
| [Design the world's #1](https://sthsci.github.io/cooked-whatif/world/) | Set your own weights on ten measures shared by 3,304 universities in eight regions (the UK, the EU, the US, Canada, Australia and New Zealand, East Asia, South and Southeast Asia, the Middle East), see which comes top, and download its card as a PNG | [`world/`](world/README.md) |
| [Every university on one map](https://sthsci.github.io/cooked-whatif/world/atlas.html) | All 3,304 universities from the regional editions on one map with PCA, UMAP, t-SNE and a Bonsai tree, placed by eleven shared measures (the ten above and the retraction rate) and coloured by region, profile group (two ways, k-means and a mixture model, each with how often a university stays in its group when refitted) or any measure, tuition included, with each university's closest matches at home and abroad; a Research view adds the national research organisations as diamonds, and a Fame & fees view sets each university's tuition against how much better or less known it is than its look-alikes | [`world/`](world/README.md) |
| [EU universities](https://sthsci.github.io/cooked-whatif/eu/) | 766 universities across the 27 EU countries from ETER: AI exposure from each university's graduates by field of study, fame and 18 more measures, with PCA, UMAP, a Bonsai tree and THE, ARWU and Leiden rankings | [`eu/`](eu/README.md) |
| [US universities](https://sthsci.github.io/cooked-whatif/us/) | 698 universities across the 50 states and DC from IPEDS and the College Scorecard: AI exposure from each university's graduates by field of study, fame, pay, selectivity and 16 more measures, with PCA, UMAP, a Bonsai tree and THE, ARWU and Leiden rankings | [`us/`](us/README.md) |
| [Canadian universities](https://sthsci.github.io/cooked-whatif/canada/) | 71 degree-granting universities across the ten provinces from Statistics Canada: AI exposure from each university's graduates by field of study, fame and 14 more measures, with PCA, UMAP, a Bonsai tree and THE, ARWU and Leiden rankings | [`canada/`](canada/README.md) |
| [Australian and New Zealand universities](https://sthsci.github.io/cooked-whatif/anz/) | 50 universities, 42 in Australia and all 8 in New Zealand, from the Australian Department of Education's award completions, TEQSA, Education Counts and the TEC: AI exposure from each university's graduates by field of study, fame and 13 more measures, with PCA, UMAP, a Bonsai tree and THE, ARWU and Leiden rankings | [`anz/`](anz/README.md) |
| [East Asian universities](https://sthsci.github.io/cooked-whatif/east-asia/) | 689 universities in mainland China, Taiwan, South Korea, Hong Kong and Macau: AI exposure from bachelor's graduates by field (Taiwan's and Korea's education ministries, Hong Kong's UGC) or, for mainland China's and Macau's 406 Leiden-ranked universities, a field mix estimated from research output; fame and 11 more measures, with PCA, UMAP, a Bonsai tree and rankings. Japan has no open data by university and field | [`east-asia/`](east-asia/README.md) |
| [South and Southeast Asian universities](https://sthsci.github.io/cooked-whatif/south-asia/) | All 564 Leiden-ranked universities in India, Pakistan, Bangladesh, Sri Lanka, Nepal, Singapore, Malaysia, Indonesia, Thailand, Vietnam, the Philippines, Brunei and Cambodia, with a field mix estimated from research output (no country here publishes graduates by university and field), women's share and size from Malaysia's and Singapore's ministries; PCA, UMAP, a Bonsai tree and rankings | [`south-asia/`](south-asia/README.md) |
| [Middle Eastern universities](https://sthsci.github.io/cooked-whatif/middle-east/) | All 317 Leiden-ranked universities in Turkey, Iran, Israel, Egypt, the Gulf states, Iraq and the Levant: Turkey's 120 from YÖK's bachelor's graduates by faculty, the rest with a field mix estimated from research output; PCA, UMAP, a Bonsai tree and rankings | [`middle-east/`](middle-east/README.md) |
| [Research powerhouses](https://sthsci.github.io/cooked-whatif/research/) | 107 state-level research organisations (national academies, research societies, government agencies, national and intergovernmental laboratories: CAS, CNRS, Max Planck, NIH, RIKEN, CSIRO, CERN and more) set against every university on research volume and highly cited share, from OpenAlex on the Leiden Ranking's scale. They have no graduates, so no AI exposure, and are not in the World #1 pool | [`research/`](research/README.md) |
| [Retraction index](https://sthsci.github.io/cooked-whatif/retractions/) | How many of each university's articles and reviews from 2015–2024 were retracted, per 10,000 published, for 3,046 universities in eight regions, and why: plagiarism and duplication, paper mills and fake review, fake or unreliable data, ethics and authorship, or honest error; with likely ranges, regions and countries. From OpenAlex and the Retraction Watch database; only counts per university are published. It is also one of the atlas's eleven measures | [`retractions/`](retractions/README.md) |
| [How Claude rates the world's students](https://sthsci.github.io/cooked-whatif/students/) | Claude Opus 5.6's impressions of the students at 285 universities in 58 countries and territories, one subject at a time: [computer science](https://sthsci.github.io/cooked-whatif/students/cs/), with four aspects on AI and computing, and [electrical and electronic engineering](https://sthsci.github.io/cooked-whatif/students/eee/). PCA, UMAP and character groups; how far the ratings follow measured facts (OpenAlex, ICPC World Finals, Wikidata) or reputation and region; which universities people now at 121 companies came from (ORCID); and the same university compared across subjects. Opinions of a language model, not measurements of students | [`students/`](students/README.md) |
| [Career paths (pilot)](https://sthsci.github.io/cooked-whatif/careers/) | Where life-science PhDs go: 833 researchers whose first paper came out 1999–2007, followed through OpenAlex from PhD to postdoc to running their own group, by region and for one university per region. The stages are inferred from publications (where people published and where they sit in the author list) and checked against the job titles in ORCID; only counts over groups are published | [`careers/`](careers/README.md) |
| [Imperial programmes](https://sthsci.github.io/cooked-whatif/imperial/) | Every Imperial undergraduate, taught master's, MRes and doctoral programme on AI exposure × pay | [`imperial/`](imperial/README.md) |
| [Imperial explorer](https://sthsci.github.io/cooked-whatif/imperial/explore.html) | The same programmes across 15 dimensions in 1D, 2D or 3D, with PCA | [`imperial/`](imperial/README.md) |
| [Oxford programmes](https://sthsci.github.io/cooked-whatif/oxford/) | All 460 courses in Oxford's undergraduate A-Z and graduate course finder on AI exposure × pay, by division | [`oxford/`](oxford/README.md) |
| [Cambridge programmes](https://sthsci.github.io/cooked-whatif/cambridge/) | All 394 courses in Cambridge's undergraduate and postgraduate course finders on AI exposure × pay, by School | [`cambridge/`](cambridge/README.md) |
| [University of London](https://sthsci.github.io/cooked-whatif/london/) | The 12 member institutions of the federal University, one mark per subject at each member | [`london/`](london/README.md) |

Each folder's README explains its data, method and limits.

The UK universities page also sets every university's league-table position (Complete University Guide, Guardian, Times, QS, THE, ARWU, from Wikipedia's rankings boxes) against the high-dimensional analysis: how far PCA, UMAP and the Bonsai tree recover the tables, which measures carry them, and which universities sit higher or lower than their profile predicts.

## Layout

```
index.html          home page, with a live preview of each edition
assets/             shared by every page: figure style panel and export (figure.js),
                    navigation (nav.js), shared CSS (site.css), engravings (art.js),
                    link-preview images (og/: drawn by cards.html, rendered by scripts/og_cards.py)
universities/       UK universities edition: page, data.js, data and build scripts
eu/                 EU universities edition: page, data.js, preview.js, EU data for the Make it #1 page,
                    ETER and ranking data, build scripts
us/                 US universities edition: page, data.js, preview.js, US data for the Make it #1 page,
                    IPEDS, College Scorecard and ranking data, build scripts
canada/             Canadian universities edition: page, data.js, preview.js, Statistics Canada and ranking data, build scripts
anz/                Australia and New Zealand edition: page, data.js, preview.js, completions, TEQSA, Education Counts,
                    TEC and ranking data, build scripts
east-asia/          mainland China, Taiwan, South Korea, Hong Kong and Macau edition: page, data.js, preview.js,
                    ministry/UGC, ROR and ranking data, build scripts
south-asia/         South and Southeast Asia edition: page, data.js, preview.js, ranking and ministry data, build scripts
middle-east/        Middle East edition: page, data.js, preview.js, YÖK and ranking data, build scripts
world/              Design the world's #1 (index.html) and every university on one map (atlas.html): data.js (the pool
                    of every regional edition), atlas.js (PCA, UMAP and t-SNE), atlas-bonsai.js (the Bonsai tree),
                    data/tuition.csv (tuition for every university, with sources, from data/sources/tuition/),
                    the research-output field estimate (scripts/research_proxy.py) used where there is no graduate
                    data, build scripts
research/           Research powerhouses: page, orgs.js (the organisations), preview.js, the curated list
                    (scripts/orgs.py), Wikidata and OpenAlex fetches, build script
retractions/        Retraction index: page and script; the counts and the index are made by scripts in world/scripts/
                    (retractions.py, link_retractions.py, fetch_papers.py, retraction_index.py)
students/           How Claude rates the world's students: overview page, cs/ and eee/ (page, data, rating brief and every run),
                    the shared university list, ORCID and Wikidata counts, build scripts. cs/ only redirects here
careers/            Career paths pilot: page, paths.js (counts only), aggregate CSVs, OpenAlex and ORCID fetches,
                    stage rules and build script; individual-level data stays in the git-ignored data/raw/
imperial/           Imperial programmes edition: map, explorer, data.js, data and build scripts
oxford/             Oxford programmes: page, data.js, course list and generated data
cambridge/          Cambridge programmes: page, data.js, course list and generated data
london/             University of London members: page, data.js and generated data
scripts/            build scripts shared by the Cambridge, Oxford and London pages:
                    fetch_cambridge.py (course finders), oxford_courses.py (Oxford export to CSV),
                    programmes.py (scores each course),
                    make_programme_pages.py (writes each page from the Imperial map)
```

Rebuild the Oxford, Cambridge and London pages with:

```
python3 scripts/fetch_cambridge.py
python3 scripts/oxford_courses.py      # from the saved Oxford export; see the script for how it was read
python3 scripts/programmes.py all
python3 scripts/make_programme_pages.py
```

**Update sign and button.** Under the menu, every page shows when the site was last updated and has a button that asks for an update. Both are in `assets/nav.js`. **Change `UPDATED` there with every update**: it sets the date shown and starts the count of requests again from zero. Presses are counted by [Abacus](https://abacus.jasoncameron.dev), a free counter that keeps one number per update date; one press per browser, but nothing stops someone pressing from several. After pressing, a visitor can open a prefilled GitHub issue that says what is out of date, which notifies the owner. The current count: `https://abacus.jasoncameron.dev/get/cooked-whatif/update-YYYY-MM-DD` (404 until the first press).

To run it locally, serve the repository root with any static server, for example `python3 -m http.server`, and open `http://localhost:8000/`. Pages load D3 7.9.0 from cdnjs.

## Wording

The original charts call high-exposure jobs "cooked". These pages use neutral terms ("AI exposure", "more/less AI exposure") instead. The Microsoft Research score they rely on measures how much of a job's work people already do successfully with an AI chatbot. Its authors stress that it does not measure whether a job will be replaced.

## History

This repository merges two earlier ones: `imperial-cooked-whatif` (renamed to this repository) and `uk-uni-cooked-whatif`. The full history of both is kept. The old Imperial address, sthsci.github.io/imperial-cooked-whatif, forwards here.

## Licences

Code: MIT (see `LICENSE`). Data licences and the Bonsai citation are listed in each edition's README.

## Acknowledgement

**Credits.** The university maps recreate the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. The programme maps recreate **“How cooked is your job?” by @Ananth7e**. The atlas's Fame & fees view is after **“The most overrated universities :)” by @shokhkarim1212**. All credit for those ideas belongs to them. Everything in this repository was rebuilt with Claude (Opus 5.5) as a test of what the model could make from a screenshot. It is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, @shokhkarim1212, any university, the DfE, the OfS, UKRI, the ETER consortium, Eurostat, the European Commission, the US Department of Education, Statistics Canada, Australia's Department of Education, TEQSA, New Zealand's Ministry of Education, the Tertiary Education Commission, Taiwan's or South Korea's Ministry of Education, KEDI, Hong Kong's University Grants Committee, Turkey's Council of Higher Education (YÖK), Malaysia's Ministry of Higher Education, Singapore's Ministry of Education, the World Bank or the Asian Development Bank.
