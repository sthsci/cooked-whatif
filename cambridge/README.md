# How exposed to AI is your Cambridge degree?

**Live: [sthsci.github.io/cooked-whatif/cambridge](https://sthsci.github.io/cooked-whatif/cambridge/)**

> **Credit.** This page recreates **“How cooked is your job?” by @Ananth7e**. It was rebuilt with Claude (Opus 5.5) as a test, and is not affiliated with or endorsed by @Ananth7e or the University of Cambridge.

Every course in the University of Cambridge's two public course finders: 394 programmes (32 undergraduate, 192 taught master's and diplomas, 52 research master's, 118 doctoral), filterable by School.

## Courses

`scripts/fetch_cambridge.py` reads [undergraduate.study.cam.ac.uk/courses](https://www.undergraduate.study.cam.ac.uk/courses) and every page of [postgraduate.study.cam.ac.uk/courses](https://www.postgraduate.study.cam.ac.uk/courses), with department names from the postgraduate department directory. It writes `data/sources/cambridge_courses.csv`. Pre-degree courses are left out, and full-time and part-time versions of the same course are merged.

Levels come from the award: PhD, EdD, MD and other doctorates are doctoral; MRes, MLitt and other research master's are research master's; everything else postgraduate is taught.

## Subjects

`scripts/programmes.py` matches each course title to one or more subject groups. Whole-programme rules come first (Natural Sciences, HSPS, Land Economy and similar), then multi-word phrases, then single keywords. 385 courses match on their title; 9 fall back to their department. Each pinned card lists the subjects used.

## Method

Each mark is placed by

- **→ AI exposure**: the Microsoft Research AI applicability score of its graduates' typical jobs. Each subject (one of the 35 CAH2 subject groups) brings a mix of typical jobs, the same mixes used by the [UK universities edition](../universities/README.md). Research degrees add a share of academic jobs: 15% for a research master's, 35% for a doctorate.
- **↑ Typical pay**: the median pay, five years after graduating, of this university's own first-degree graduates in those subjects (DfE LEO 2022-23). Where LEO suppresses a subject, the national figure for that subject is scaled by the university's overall pay premium, and the card says "pay partly estimated".

The job mixes are assumptions, not measured destinations. The AI score measures how much of a job's work people already do successfully with an AI chatbot. Its authors stress that it does not say whether a job will be replaced, so these pages say "AI exposure", not "cooked".

## Rebuild

```
python3 scripts/fetch_cambridge.py
python3 scripts/programmes.py cambridge
python3 scripts/make_programme_pages.py
```

## Licences

Course titles and links: University of Cambridge course finders. Pay: DfE LEO, Open Government Licence v3.0. AI scores: Microsoft Research *Working with AI*, CC BY 4.0. Code: MIT (`../LICENSE`).
