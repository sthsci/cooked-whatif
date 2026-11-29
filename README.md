# How cooked is your Imperial degree?

An interactive map of every Imperial College London programme: 57 undergraduate, 168 postgraduate taught and 40 doctoral routes. Each one sits on two axes: how AI-applicable its typical graduate jobs are (→ "cooked") and what those jobs pay in the UK (↑).

**Live: [sthsci.github.io/imperial-cooked-whatif](https://sthsci.github.io/imperial-cooked-whatif/)**

> **Acknowledgement.** The idea, the axes and the look all come from the chart **"How cooked is your job?" by @Ananth7e**. This repository is simply a recreation of that chart for Imperial programmes, built with Claude (Opus 5.5) as a test of what the model could make from a screenshot. It is not affiliated with or endorsed by @Ananth7e, and all credit for the idea belongs to them. It is also not affiliated with or endorsed by Imperial College London.

Open `index.html` in a browser, or serve the folder with any static server (`python3 -m http.server`). The page loads D3 7.9.0 from cdnjs. All the data is in `data.js`.

## What it does

- **Map.** Each mark is a programme. Its colour and shape show the level: undergraduate (blue circle), postgraduate taught (orange square) or doctoral (green triangle). The dotted red area to the right of the vertical line is the "cooked" side.
- **Hover or tap** a mark to see the programme's assumed graduate-job mix, with each job's AI score and pay. Click to pin the card. The URL then gets a shareable `#programme-id`, for example `#physics-bsc`.
- **Filter** by level and faculty, **search** by name or department, and **zoom** (⌘/Ctrl + scroll, pinch, or the buttons).
- **Show jobs from the original chart** adds reference jobs (translator, cashier, hospital doctor and others) on the same axes.
- **Table** of all programmes, sortable by how cooked they are or by pay.

## Method

| | Source | Notes |
|---|---|---|
| **Programmes** | Imperial's [course finder](https://www.imperial.ac.uk/study/courses/) (2027 entry) and its doctoral *Choose a course* pages, retrieved 29 Nov 2026 | BSc/MSci and BEng/MEng versions of one UG course share a mark. Doctoral routes are each department's PhD, 7 CDTs, 4 DTPs, 3 MD(Res) and the intercalated MBBS/PhD. |
| **Graduate jobs** | `scripts/mapping.py` | A 5–10 job mix per programme. These are **judgement calls** made with Claude, not survey data. PRs welcome. |
| **How cooked (x)** | Microsoft Research, [*Working with AI*](https://arxiv.org/abs/2507.07935) (Tomlinson et al.), AI applicability scores, [data v1.1](https://github.com/microsoft/working-with-ai) | The share-weighted mean of the mix's job scores (US SOC 2018). The median across all 785 occupations is 0.143 (vertical line). The maximum is 0.49 (interpreters and translators). |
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
index.html                  the page
data.js                     generated data for the page
data/programmes.json        generated data, pretty-printed
data/sources/               Microsoft scores, ONS ASHE extract, scraped course list
scripts/mapping.py          job catalogue (US SOC ↔ UK SOC) and programme → job mixes
scripts/build_data.py       builds data.js
```

## Licences and credits

- Code: MIT (see `LICENSE`).
- Concept and design: "How cooked is your job?" by @Ananth7e.
- AI applicability scores: Kiran Tomlinson, Sonia Jaffe, Will Wang, Scott Counts and Siddharth Suri, *Working with AI: Measuring the Applicability of Generative AI to Occupations*, CC BY 4.0.
- Pay: Office for National Statistics, Annual Survey of Hours and Earnings, Open Government Licence v3.0.
- Programme names and links: imperial.ac.uk.
