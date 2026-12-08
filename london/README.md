# How exposed to AI is your University of London degree?

**Live: [sthsci.github.io/cooked-whatif/london](https://sthsci.github.io/cooked-whatif/london/)**

> **Credit.** This page recreates **“How cooked is your job?” by @Ananth7e**. It was rebuilt with Claude (Opus 5.5) as a test, and is not affiliated with or endorsed by @Ananth7e or the University of London or any of its member institutions.

The federal University of London has 12 member institutions: UCL, King's College London, LSE, Queen Mary, City St George's, St George's, Royal Holloway, Goldsmiths, Birkbeck, SOAS, the Royal Veterinary College and the Royal Central School of Speech and Drama. The University of London is a federation, not a single university: each member is a university in its own right and awards its own degrees. Their course lists run to thousands of programmes, so this page maps each member by subject instead.

Each member has its own view, linked from the site menu under *UK universities → University of London*: `london/#m=ucl`, `#m=kcl`, `#m=lse`, `#m=qmul`, `#m=city-st-georges`, `#m=st-georges`, `#m=royal-holloway`, `#m=goldsmiths`, `#m=birkbeck`, `#m=soas`, `#m=rvc` and `#m=central`. The heading then names the member ("your UCL degree").

## Marks

Each mark is one subject group at one member (for example "Law at LSE"), kept when it holds at least 2% of that member's graduates in LEO. That gives 133 marks. Colours show the broad field (science & engineering; social sciences, law & business; arts & humanities; medicine & health) and the filter picks a member.

## Method

Each mark is placed by

- **→ AI exposure**: the Microsoft Research AI applicability score of its graduates' typical jobs. Each subject (one of the 35 CAH2 subject groups) brings a mix of typical jobs, the same mixes used by the [UK universities edition](../universities/README.md). Research degrees add a share of academic jobs: 15% for a research master's, 35% for a doctorate.
- **↑ Typical pay**: the median pay, five years after graduating, of this university's own first-degree graduates in those subjects (DfE LEO 2022-23). Where LEO suppresses a subject, the national figure for that subject is scaled by the university's overall pay premium, and the card says "pay partly estimated".

The job mixes are assumptions, not measured destinations. The AI score measures how much of a job's work people already do successfully with an AI chatbot. Its authors stress that it does not say whether a job will be replaced, so these pages say "AI exposure", not "cooked".

Because each mark is a subject rather than a single course, the London page adds no academic-job share for research degrees.

## Rebuild

```
python3 scripts/programmes.py london
python3 scripts/make_programme_pages.py
```

## Licences

Pay and subject shares: DfE LEO, Open Government Licence v3.0. AI scores: Microsoft Research *Working with AI*, CC BY 4.0. Code: MIT (`../LICENSE`).
