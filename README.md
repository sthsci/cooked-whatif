# How exposed to AI is your Imperial degree?

An interactive map of every Imperial College London programme: 57 undergraduate, 122 taught master's, 46 research master's (MRes) and 40 doctoral routes. Each one sits on two axes: how much of its typical graduate jobs' work AI can already do (→ "AI exposure") and what those jobs pay in the UK (↑). The explorer page adds 15 dimensions, a PCA and a comments thread.

**Live: [sthsci.github.io/imperial-cooked-whatif](https://sthsci.github.io/imperial-cooked-whatif/)**

> **Acknowledgement.** The idea, the axes and the look all come from the chart **"How cooked is your job?" by @Ananth7e**. This repository is simply a recreation of that chart for Imperial programmes, built with Claude (Opus 5.5) as a test of what the model could make from a screenshot. It is not affiliated with or endorsed by @Ananth7e, and all credit for the idea belongs to them. It is also not affiliated with or endorsed by Imperial College London.

Open `index.html` (the map) or `explore.html` (the explorer) in a browser, or serve the folder with any static server (`python3 -m http.server`). Both pages load D3 7.9.0 from cdnjs. All the data is in `data.js`.

## What it does

- **Map.** Each mark is a programme. Its colour and shape show the level: undergraduate (blue circle), taught master's (orange square: MSc, MBA, MPH, MA, PG Dip), research master's (berry diamond: MRes) or doctoral (green triangle). The dotted area to the right of the vertical line is where jobs are more exposed to AI than the median occupation.
- **Hover or tap** a mark to see the programme's assumed graduate-job mix, with each job's AI score and pay. Click to pin the card. The URL then gets a shareable `#programme-id`, for example `#physics-bsc`.
- **Filter** by level and faculty, **search** by name or department, and **zoom** (⌘/Ctrl + scroll, pinch, or the buttons).
- **Show jobs from the original chart** adds reference jobs (translator, cashier, hospital doctor and others) on the same axes.
- **Table** of all programmes, sortable by AI exposure or by pay.
- **Comments** at the bottom of both pages (see below).

## Programme explorer (`explore.html`)

**Live: [sthsci.github.io/imperial-cooked-whatif/explore.html](https://sthsci.github.io/imperial-cooked-whatif/explore.html)**

The same 265 programmes across 15 dimensions, plus the first three components of a PCA:

- Pick an **X** axis alone for a distribution (beeswarm with the middle half shaded).
- Add **Y** for a scatter. When one axis is a category you get a strip plot with medians.
- Add **Z** for a 3D cloud you can drag to rotate, with drop lines to the floor for depth.
- **Colour** by any other dimension. Number dimensions take a choice of colour map: viridis, cividis, plasma, reds, or blue–grey–red around the median.

The page also has presets, filters, search, Spearman ρ for each pair of number axes, a profile card for each programme showing its rank on every dimension, a full sortable table, and a shareable URL for every view.

| Dimension | What it measures | Basis |
|---|---|---|
| AI exposure | AI applicability of the graduate jobs (Microsoft Research): how much of their work AI chatbots already do successfully | Data × job mix |
| Typical pay | UK full-time median pay of those jobs (ONS ASHE 2026) | Data × job mix |
| Pay upside | 75th-percentile pay of those jobs | Data × job mix |
| Job market size | UK employee jobs in those occupations (geometric mean, thousands) | Data × job mix |
| Women in those jobs | Share of those UK jobs held by women | Data × job mix |
| Hands-on work | Share of the jobs' O*NET work activities that are physical (Microsoft's physical-task weights) | Data × job mix |
| Career breadth | Effective number of job families graduates spread across (exp of entropy, 16 families) | Job mix |
| Off-curriculum share | Share of graduates in jobs outside their subject's own field (Imperial's subject tags; teaching and academia count as on-curriculum) | Job mix |
| Finance & consulting pull | Share going into finance or management consulting | Job mix |
| Academic track | Share becoming lecturers or academics | Job mix |
| Applied ↔ basic | 0 = curiosity-driven, 100 = vocational | Rule-based rating |
| Maths intensity | How mathematical the curriculum is, 0–100 | Rule-based rating |
| Length | Shortest full-time length in years | Course finder |
| Field | Engineering, Science, Medicine, Business, Communication | Course finder |
| Level | Undergraduate, taught master's, research master's (MRes), doctoral | Course finder |
| PCA 1–3 | The first three principal components of 11 standardised dimensions | PCA |

How the ratings work: each department has a base score, then words in the programme title and the level adjust it. Overrides cover the obvious outliers. The rules, job families and subject-to-family links are all in `scripts/mapping.py`.

**PCA.** The build runs a standardised PCA (numpy SVD) over 11 dimensions: AI exposure, pay, job-market size, women in those jobs, hands-on work, career breadth, off-curriculum share, finance & consulting, academic track, applied↔basic and maths intensity. Pay and market size are logged first. Pay upside is left out because it moves almost in lockstep with pay. With the current mapping:

- **PCA 1 (30% of variance)** runs from maths-heavy desk careers with big job markets and higher AI exposure (computing, maths, finance) to hands-on lab and clinic careers (medicine, biomedical research).
- **PCA 2 (21%)** runs from single, vocational, better-paid professions (medicine, MBAs) to "launch-pad" degrees whose graduates spread widely and often leave their subject (physics, chemistry, maths).
- **PCA 3 (11%)** picks out academic and business-research routes.

The page shows a scree plot, a correlation heatmap, the loadings, the programmes at each end of every component, and a biplot (arrows for each dimension) whenever two components are on the axes.

I left out job-market *growth* on purpose. ONS's SOC 2020 coding issue makes 2021→2026 job-count changes by occupation unreliable. For example, the number of university lecturers appears to grow by 73% while teaching jobs overall shrink.

## Method

| | Source | Notes |
|---|---|---|
| **Programmes** | Imperial's [course finder](https://www.imperial.ac.uk/study/courses/) (2027 entry) and its doctoral *Choose a course* pages, retrieved 29 Nov 2026 | BSc/MSci and BEng/MEng versions of one UG course share a mark. Doctoral routes are each department's PhD, 7 CDTs, 4 DTPs, 3 MD(Res) and the intercalated MBBS/PhD. |
| **Graduate jobs** | `scripts/mapping.py` | A 5–10 job mix per programme. These are **judgement calls** made with Claude, not survey data. PRs welcome. |
| **AI exposure (x)** | Microsoft Research, [*Working with AI*](https://arxiv.org/abs/2507.07935) (Tomlinson et al.), AI applicability scores, [data v1.1](https://github.com/microsoft/working-with-ai) | The share-weighted mean of the mix's job scores (US SOC 2018). The median across all 785 occupations is 0.143 (vertical line). The maximum is 0.49 (interpreters and translators). |
| **Typical pay (y)** | ONS [ASHE 2026 provisional, Table 14.7a](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/occupation4digitsoc2010ashetable14) | The share-weighted mean of the full-time median gross annual pay of the UK equivalent of each job (SOC 2020). The UK median, £40,911, is the horizontal line. Where ONS suppresses a unit group, its parent group is used. Log scale. |

**Caveats.**
- The AI applicability score measures how much of a job's work activities people already do successfully with a chatbot. Its authors warn it is *not* a measure of job replacement.
- The scores come from US Bing Copilot use in 2024, linked to UK jobs by hand.
- Pay is for all ages across the UK, not for Imperial graduates.
- Degree level doesn't change pay here.
- A programme's position depends entirely on its assumed job mix.

## Rebuilding the data

```
python3 scripts/build_data.py
```

This reads `data/sources/` and `scripts/mapping.py`, then writes `data.js` (used by the page) and `data/programmes.json` (the same data, readable). To move a programme, edit its mix in `scripts/mapping.py` and rebuild.

```
index.html                  the AI exposure × pay map
explore.html                the 15-dimension explorer (1D / 2D / 3D)
data.js                     generated data for both pages
data/programmes.json        generated data, pretty-printed
data/sources/               Microsoft scores and physical shares, ONS ASHE pay and job counts,
                            scraped course list and durations
scripts/mapping.py          job catalogue (US SOC ↔ UK SOC), programme → job mixes,
                            job families, subject rules and rating rules
scripts/build_data.py       builds data.js
```

## Wording

The original chart calls high-exposure jobs "cooked". This version uses neutral terms ("AI exposure", "less/more AI exposure") instead. It avoids saying AI will "replace" jobs because the score's authors stress that it does not measure replacement: it measures how much of a job's work people already do successfully with an AI chatbot.

## Comments

Both pages embed [giscus](https://giscus.app), which stores comments and replies as a GitHub Discussion in this repository. People need a GitHub account to comment. The repository owner must install the giscus GitHub App on this repository once (github.com/apps/giscus) before the widget works.

## Licences and credits

- Code: MIT (see `LICENSE`).
- Concept and design: "How cooked is your job?" by @Ananth7e.
- AI applicability scores: Kiran Tomlinson, Sonia Jaffe, Will Wang, Scott Counts and Siddharth Suri, *Working with AI: Measuring the Applicability of Generative AI to Occupations*, CC BY 4.0.
- Pay: Office for National Statistics, Annual Survey of Hours and Earnings, Open Government Licence v3.0.
- Programme names and links: imperial.ac.uk.
