# How exposed to AI are Canadian universities?

An interactive map of 71 universities across the ten provinces, each treated as the sum of its graduates' fields of study. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 14 more measures of students, research, internationalisation and field mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other. THE, ARWU and the Leiden Ranking sit beside the analysis.

**Live: [sthsci.github.io/cooked-whatif/canada](https://sthsci.github.io/cooked-whatif/canada/)** · part of [cooked-whatif](../README.md), after the [UK](../universities/README.md), [EU](../eu/README.md) and [US](../us/README.md) editions

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. That chart placed Chinese universities by fame (名气大 ↔ 谁啊?) and by how “cooked” they are (值 ↔ 凉了). This page is a recreation of that idea for universities in Canada, built with Claude (Opus 5.5) as a test. The scoring follows the [Imperial programmes edition](../imperial/), itself a recreation of “How cooked is your job?” by @Ananth7e. This project is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, Statistics Canada, any university, the U15, the AFMC, Maclean's or the ranking organisations.

## What's on the page

The page works like the US edition: the same map (1D, 2D, 3D, PCA, UMAP), Bonsai tree, PCA section, UMAP and Bonsai results, rankings section, measure cards, table, figure export and comments. The Canadian changes are:

- **Regions.** Shapes and the chips above the map show five regions: Atlantic, Quebec, Ontario, the Prairies, and BC & the North. A menu filters to one province.
- **Categories.** Colour by U15 membership (the U15 Group of Canadian Research Universities, 15 here), main language of instruction (English, French, bilingual), or profile (medical doctoral, comprehensive, primarily undergraduate; see below).
- **No pay or selectivity.** Canada publishes no open earnings, admission or graduation data university by university, so the US edition's pay, pay against the field mix, admission rate, graduation rate and Pell measures have no Canadian counterpart. Students per teaching staff comes from Statistics Canada instead of the College Scorecard.
- **Fields.** Each card lists the university's biggest families of fields (two-digit CIP Canada 2021), with their AI exposure and hands-on share at that university.

## Universities

The universities come from Statistics Canada's **Postsecondary Student Information System** (PSIS), as published in table 37-10-0278 (graduates, universities only). A university is included if it has at least 300 bachelor's, professional and master's degree graduates a year (2022–2024 average), or is placed by THE, ARWU or the Leiden Ranking. That gives 71 of the 86 universities in the table. The graduate-only **INRS** is in through Leiden. Left out: 15 small universities and colleges, among them NSCAD, the Alberta University of the Arts, NOSM University, St. Mary's (Calgary), The King's University and Yukon University.

- **Federated and affiliated schools** count with the university they belong to, because that is how universities report to Statistics Canada. HEC Montréal and Polytechnique Montréal are inside the Université de Montréal (they report teaching staff separately, so their staff are added back; see below). The federated and affiliated colleges of Toronto, Western and others are inside their university.
- **Quebec.** The ten establishments of the Université du Québec network (UQAM, UQTR, UQAC, UQAR, UQO, UQAT, ÉTS, ENAP, INRS, TÉLUQ) report separately and appear separately. THE ranks the network as a whole (501–550), which has no single counterpart here and is left unmatched.
- **Professional degrees.** Several universities report degrees such as medicine, dentistry, law and education as *post-baccalaureate non-graduate programs*. These are counted with bachelor's and master's degrees, like professional degrees in the US edition. Without them the MD graduates of UBC, Queen's, Western and Memorial would be missing.

## AI exposure for Canadian fields of study

1. **Fields.** CIP Canada 2021 follows the US CIP 2020 closely, so each four-digit field takes the US edition's mix of typical jobs (`../us/scripts/cip.py`, via `scripts/cip.py`). One series is Canadian only: 55, French language and literature, which takes the mix for languages and literature. Each job is scored with Microsoft Research's AI applicability score and physical-task share (Tomlinson et al., *Working with AI*, data v1.1) via its SOC 2018 code.
2. **Universities.** A university's score is the average over its bachelor's, professional and master's degree graduates in 2022, 2023 and 2024 (a three-year average), by four-digit field. Research doctorates are left out of the mix, as in the other editions, except at INRS, whose mix includes them. Only four-digit fields are used (their sums match the two-digit totals), and “unclassified” graduates are dropped.
3. Statistics Canada rounds every count at random to a multiple of 3, so small fields are approximate.

## The 16 measures

| Measure | Source |
|---|---|
| AI exposure, hands-on work | Microsoft Research AI applicability and physical-task share × field mix (above) |
| Fame | Number of Wikipedia language editions with an article on the university (Wikidata sitelinks, December 2026) |
| Women, international graduates, research doctorates per 100 graduates, size | Table 37-10-0278, 2022–2024: bachelor's, professional and master's graduates; international = in Canada on a study permit |
| Field breadth; STEM, health, arts & humanities, business & law shares | Graduates by field, mapped to the 11 broad ISCED-F fields; STEM excludes health |
| Students per teaching staff | Full-time enrolment 2024/2025 (table 37-10-0277) ÷ full-time teaching staff of all ranks (table 37-10-0108, 2025/2026 or the latest year reported), counting medical and dental staff where reported. HEC Montréal and Polytechnique Montréal staff are added to the Université de Montréal's. Six small universities are not in the staff survey |
| Research output | Leiden Ranking papers 2021–2024 (full counting); for the 32 universities Leiden does not cover, OpenAlex works 2021–2024 scaled to Leiden by the median ratio of the two (0.24) |
| Highly cited papers | Leiden PP(top 10%), 2021–2024, fractional counting; elsewhere OpenAlex two-year mean citedness calibrated to Leiden with a log-linear fit (r 0.68) |
| Age | Years since the earliest founding year in Wikidata |

**Groups** (not used in the analysis): U15 membership is hand-listed from the group's own member list (u15.ca), because Wikidata's membership statements are incomplete. Language of instruction is hand-coded (French: Laval, Montréal, Sherbrooke, Moncton, the Université du Québec establishments and others; bilingual: Ottawa and Laurentian). The **profile** is in the spirit of Maclean's three categories but computed here: *medical doctoral* universities have a faculty of medicine (the 17 members of the Association of Faculties of Medicine of Canada, 16 of them here) and award at least 100 research doctorates a year; *comprehensive* universities award at least 20; the rest are *primarily undergraduate*. That gives 16, 23 and 32.

## Analysis

The method is the US edition's (`scripts/analyse.py`):

- **Standardising.** Each measure is trimmed at its 1st and 99th percentiles. Research output, students per teaching staff, fame, size and age are logged. Values are then z-scored.
- **Missing values** are filled with the median for PCA and UMAP, and given a 5 SD error bar for Bonsai. Only students per teaching staff is missing, for six small universities (Royal Roads, Concordia Edmonton, St. Thomas, Emily Carr, Algoma, ENAP).
- **Error bars** for Bonsai: sampling error from the number of graduates or papers behind each share; 0.3 SD for the field-to-job assumptions; 0.5 SD more for citation shares estimated from OpenAlex.
- **Settings.** UMAP uses 15 neighbours, min_dist 0.25 and seed 42. **Bonsai** runs the official code (commit `1b20c6a`) with 15 nearest neighbours, 300 random NNI moves and 4 random trees, about 10 seconds for 71 leaves. With only 71 universities the tree is cut into five families of at least 8 (the other editions use seven of at least 15).

With the current data:

- **PCA.**
  - PC1 (28%) is research size and standing: papers, fame, size, highly cited share and STEM.
  - PC2 (21%) runs from health-heavy, hands-on universities with more women to desk-based ones with more AI exposure and more international graduates.
  - PC3 (12%) runs from research-intensive STEM universities to business-heavy ones with more AI exposure and more students per teacher.
- **Faithfulness**, over all 2,485 pairs of universities:

  | Picture | Distance correlation (ρ) | Neighbours kept |
  |---|---|---|
  | Bonsai tree | 0.85 | 62% |
  | 2D PCA | 0.87 | 55% |
  | 3D PCA | 0.91 | 64% |
  | 2D UMAP | 0.63 | 62% |
  | 3D UMAP | 0.63 | 68% |

- **AI exposure.**
  - As in the other editions, it is mostly field mix: health share ρ −0.69, hands-on work −0.60, arts & humanities 0.42, international graduates 0.38, women −0.36, business 0.27. Unlike the US, it has almost nothing to do with research or fame (ρ −0.09 and 0.08).
  - Scores are narrow, 0.19 to 0.28. The lowest are education- and health-heavy small universities (Nipissing 0.192, Brandon, St. FX, UQAT, Athabasca). The highest are public administration, business and design schools (ENAP 0.283, Saint Mary's, Emily Carr, Algoma, TÉLUQ).
  - Profile, language and region make little difference: medical doctoral 0.226, comprehensive 0.229, primarily undergraduate 0.230.
- **Bonsai families** (lowest to highest AI exposure): health-heavy mid-sized universities (Brock, Regina, Trent, UQTR); small undergraduate universities with many women and few students per teacher (Acadia, St. FX, Mount Allison, Moncton); the big research universities (Toronto, McGill, UBC, Alberta, Montréal, McMaster, Queen's); young teaching universities, mostly in BC (Thompson Rivers, Kwantlen, Mount Royal, Emily Carr, OCAD); and big desk-based urban universities (York, Waterloo, SFU, Carleton, TMU, Concordia, UQAM). Six universities sit on small branches (Sherbrooke, Memorial, Lakehead, UPEI, Winnipeg, Cape Breton).

## Rankings against the analysis

`scripts/fetch_rankings.py` reuses the EU fetcher to keep the Canadian entries of THE World University Rankings 2027 (34), ARWU 2025 (28) and the CWTS Leiden Ranking Open Edition 2026 (39, North America, all fields, 2021–2024). `scripts/build_table.py` matches THE and ARWU by name (Statistics Canada's name and the English and French Wikidata labels), with a short hand-checked list for names that differ. Every ARWU entry and 33 of 34 THE entries are matched (not the Université du Québec network). Leiden matches by ROR ID: 39 of 39.

- **PCA 1 tracks both:** ρ 0.94 with the world position (35 universities) and 0.88 with Leiden (39).
- **AI exposure.** Both place universities with a little more AI exposure higher (ρ 0.31 and 0.24).
- **The 16 measures rebuild the rankings.** A ridge regression, scored by 20-fold cross-validation: world position R² 0.88, typically within 3 places; Leiden R² 0.98, within 1 place. With 35 and 39 universities, these fits are rough.
- **What the world rankings reward:** research output, highly cited papers, doctorates, fame and size.
- **Placed higher than their measures predict:** SFU, Victoria, Montréal, Waterloo, Laval. **Lower:** Laurier, UNB, Regina, Concordia, Guelph.

## Caveats

- **AI exposure is not job loss.** The Microsoft score measures how much of a job's work people already do successfully with an AI chatbot. The field-to-job mixes are judgement calls made with Claude, built for US fields and reused here.
- **No pay data.** Statistics Canada publishes graduates' earnings by field (the Education and Labour Market Longitudinal Platform), but not by university, so there is no pay measure.
- **Research outside Leiden is estimated.** OpenAlex counts every work it links to an institution, so its counts are scaled; 32 universities, all small, rely on it.
- **Fame is a rough stand-in.** Language-edition counts reward universities with an international profile and can be inflated by machine-translated stubs: York University has 106 sitelinks, more than Toronto's 83.
- **Table 37-10-0233** (graduates by ISCED level) was downloaded as a cross-check but is not used.

## Rebuilding

Downloaded files are kept in `data/sources/raw/` (not committed, about 1.2 GB zipped; the graduates and enrolment tables are 6.8 GB and 25.8 GB unzipped) and read with `python3 -I` without unzipping.

```
# Statistics Canada full-table downloads (CSV), each into its own folder:
#   https://www150.statcan.gc.ca/n1/tbl/csv/37100278-eng.zip -> data/sources/raw/statcan_37100278/
#   https://www150.statcan.gc.ca/n1/tbl/csv/37100277-eng.zip -> data/sources/raw/statcan_37100277/
#   https://www150.statcan.gc.ca/n1/tbl/csv/37100233-eng.zip -> data/sources/raw/statcan_37100233/
#   https://www150.statcan.gc.ca/n1/tbl/csv/37100108-eng.zip -> data/sources/raw/statcan_37100108/
python3 -I scripts/prepare_sources.py graduates    # data/sources/statcan_graduates.csv (about 40 s)
python3 -I scripts/prepare_sources.py enrolments   # data/sources/statcan_enrolments.csv (about 2.5 min)
python3 -I scripts/prepare_sources.py staff        # data/sources/statcan_staff.csv
python3 scripts/fetch_wikidata.py       # data/sources/wikidata.csv (by name; --fresh to redo every name)
python3 scripts/fetch_rankings.py       # data/sources/{the_wur_2027_ca,arwu_2025_ca,leiden_open_2026_ca}.csv
python3 scripts/fetch_openalex.py       # data/sources/openalex.csv (keyless, 2 requests)
python3 -I scripts/build_table.py       # data/universities.csv, fields.csv
python3 -I scripts/analyse.py prepare   # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh   # data/bonsai_output/ (see the script for setup)
python3 -I scripts/analyse.py finish    # PCA, UMAP, families, rankings; writes data.js and preview.js
```

## Data licences

Adapted from Statistics Canada, tables 37-10-0278-01, 37-10-0277-01 and 37-10-0108-01, under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence). This does not constitute an endorsement by Statistics Canada of this product. Microsoft Research *Working with AI* data v1.1: CC BY 4.0. CWTS Leiden Ranking Open Edition: CC0. OpenAlex and Wikidata: CC0. THE and ARWU: positions only. Bonsai: CC BY-NC 4.0 (de Groot, Morillo Leonardo, Pachkov & van Nimwegen).
