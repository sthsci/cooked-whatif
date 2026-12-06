# How exposed to AI is your Oxford degree?

**Live: [sthsci.github.io/cooked-whatif/oxford](https://sthsci.github.io/cooked-whatif/oxford/)**

> **Credit.** This page recreates **“How cooked is your job?” by @Ananth7e**. It was rebuilt with Claude (Opus 5.5) as a test, and is not affiliated with or endorsed by @Ananth7e or the University of Oxford.

Every course in the University of Oxford's two public listings: 460 programmes (48 undergraduate, 274 taught master's, diplomas and certificates, 20 research master's, 118 doctoral routes), filterable by division (Humanities; Mathematical, Physical & Life Sciences; Medical Sciences; Social Sciences; Continuing Education).

## Courses

Undergraduate courses come from the [undergraduate A-Z](https://www.ox.ac.uk/admissions/undergraduate/courses/undergraduate-course-listing-a-z); the four foundation years are left out. Graduate courses come from the [graduate course finder](https://www.ox.ac.uk/admissions/graduate/courses/find-your-course), read once per department so that every course carries its department(s).

ox.ac.uk sits behind a bot check that turns away scripted clients, so both lists were read in an ordinary browser on 6 December 2026, at one request every 8 seconds. The export is kept unchanged in `data/sources/oxford_listing_export.tsv`, and `scripts/oxford_courses.py` turns it into `data/sources/oxford_courses.csv`. The undergraduate A-Z does not give award names, so undergraduate cards show the level only.

Levels: DPhil, Centres for Doctoral Training, DClinPsych and DM are doctoral; MSc by Research is a research master's; everything else postgraduate is taught. The division comes from the course's department.

## Subjects

`scripts/programmes.py` strips the award from each title ("MSc in …") and matches the rest to one or more subject groups. Whole-course rules come first (PPE, PPL, Human Sciences, PGCE and similar), then multi-word phrases, then single keywords. 453 courses match on their title; 7 fall back to their department. Each pinned card lists the subjects used.

## Method

Each mark is placed by

- **→ AI exposure**: the Microsoft Research AI applicability score of its graduates' typical jobs. Each subject (one of the 35 CAH2 subject groups) brings a mix of typical jobs, the same mixes used by the [UK universities edition](../universities/README.md). Research degrees add a share of academic jobs: 15% for a research master's, 35% for a doctorate.
- **↑ Typical pay**: the median pay, five years after graduating, of this university's own first-degree graduates in those subjects (DfE LEO 2022-23). Where LEO suppresses a subject, the national figure for that subject is scaled by the university's overall pay premium, and the card says "pay partly estimated".

The job mixes are assumptions, not measured destinations. The AI score measures how much of a job's work people already do successfully with an AI chatbot. Its authors stress that it does not say whether a job will be replaced, so these pages say "AI exposure", not "cooked".

## Rebuild

```
python3 scripts/oxford_courses.py
python3 scripts/programmes.py oxford
python3 scripts/make_programme_pages.py
```

## Licences

Course titles and links: University of Oxford course listings. Pay: DfE LEO, Open Government Licence v3.0. AI scores: Microsoft Research *Working with AI*, CC BY 4.0. Code: MIT (`../LICENSE`).
