# How exposed to AI is your degree?

Interactive maps of UK higher education, scored by how much of graduates' typical work AI can already do ("AI exposure"), alongside pay, entry grades, research, fame and more.

**Live: [sthsci.github.io/cooked-whatif](https://sthsci.github.io/cooked-whatif/)**

> **Credits.** The university maps recreate the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. The programme maps recreate **“How cooked is your job?” by @Ananth7e**. All credit for those ideas belongs to them. Everything in this repository was rebuilt with Claude (Opus 5.5) as a test of what the model could make from a screenshot. It is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, the DfE, the OfS or UKRI.

## Editions

| Page | What it shows | Folder |
|---|---|---|
| [UK universities](https://sthsci.github.io/cooked-whatif/universities/) | All 149 UK universities as the sum of their courses: AI exposure, fame and 18 more measures, with PCA, UMAP and a Bonsai tree | [`universities/`](universities/README.md) |
| [Imperial programmes](https://sthsci.github.io/cooked-whatif/imperial/) | Every Imperial undergraduate, taught master's, MRes and doctoral programme on AI exposure × pay | [`imperial/`](imperial/README.md) |
| [Imperial explorer](https://sthsci.github.io/cooked-whatif/imperial/explore.html) | The same programmes across 15 dimensions in 1D, 2D or 3D, with PCA | [`imperial/`](imperial/README.md) |

Each folder's README explains its data, method and limits.

## Layout

```
index.html          home page, with a live preview of each edition
assets/             shared by every page: figure style panel and export (figure.js),
                    navigation (nav.js), shared CSS (site.css), engravings (art.js)
universities/       UK universities edition: page, data.js, data and build scripts
imperial/           Imperial programmes edition: map, explorer, data.js, data and build scripts
```

To run it locally, serve the repository root with any static server, for example `python3 -m http.server`, and open `http://localhost:8000/`. Pages load D3 7.9.0 from cdnjs.

## Wording

The original charts call high-exposure jobs "cooked". These pages use neutral terms ("AI exposure", "more/less AI exposure") instead. The Microsoft Research score they rely on measures how much of a job's work people already do successfully with an AI chatbot. Its authors stress that it does not measure whether a job will be replaced.

## History

This repository merges two earlier ones: `imperial-cooked-whatif` (renamed to this repository) and `uk-uni-cooked-whatif`. The full history of both is kept. The old Imperial address, sthsci.github.io/imperial-cooked-whatif, forwards here.

## Licences

Code: MIT (see `LICENSE`). Data licences and the Bonsai citation are listed in each edition's README.
