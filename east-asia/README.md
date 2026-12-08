# How exposed to AI are universities in Taiwan, South Korea and Hong Kong?

An interactive map of 283 universities in Taiwan (118), South Korea (157) and Hong Kong (8), each treated as the sum of its bachelor's graduates' fields of study. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 11 more measures of students, research and field mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other, across borders. THE, ARWU and the Leiden Ranking sit beside the analysis.

**Live: [sthsci.github.io/cooked-whatif/east-asia](https://sthsci.github.io/cooked-whatif/east-asia/)** · part of [cooked-whatif](../README.md), after the [UK](../universities/README.md), [EU](../eu/README.md) and [US](../us/README.md) editions

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. That chart placed universities in mainland China by fame (名气大 ↔ 谁啊?) and by how “cooked” they are (值 ↔ 凉了). This page is a recreation of that idea for their neighbours in Taiwan, South Korea and Hong Kong, built with Claude (Opus 5.5) as a test. **Mainland China is left out** because there is no open data on its graduates by university and field of study. The scoring follows the [Imperial programmes edition](../imperial/), itself a recreation of “How cooked is your job?” by @Ananth7e. This project is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, Taiwan's Ministry of Education, Korea's Ministry of Education, KEDI (the Korean Educational Development Institute), Hong Kong's University Grants Committee or the ranking organisations.

## What's on the page

The page works like the US edition: the same map (1D, 2D, 3D, PCA, UMAP), Bonsai tree, PCA section, UMAP and Bonsai results, rankings section, measure cards, table, figure export and comments. The East Asian changes are:

- **Places.** Shapes and the chips above the map show the place (Taiwan, South Korea, Hong Kong). A menu filters to one city or region (Taipei, Seoul, Gyeonggi…).
- **Categories.** Colour by type (university, university of technology, university of education, industrial university), by national/public or private, or by place.
- **Names.** English names from Wikidata, with the local name on each card and in the table. Search works in English, Chinese (臺 or 台) and Korean.
- **Fields.** Each card lists the university's biggest ISCED-F narrow fields (such as “Business and administration” or “Health”), with their AI exposure and hands-on share at that university. Hong Kong's are marked “(broad)”: see below.
- Not carried over from the US edition: pay, selectivity, the Make it #1 page and believability. There is no open data for them here.

## Universities

- **Taiwan (118).** Universities, universities of technology and universities of education (the Ministry of Education's 體系別 一般, 技職, 師範) with at least 300 bachelor's and master's graduates in 2024/25, plus any placed by THE, ARWU or Leiden. Junior colleges, which give no bachelor's degrees, drop out. The military and police academies (such as the National Defense Medical University) are not in the ministry's open data.
- **South Korea (157).** Four-year universities, universities of education and industrial universities (KEDI's 학제 대학교, 교육대학, 산업대학) with at least 300 bachelor's graduates in KEDI's 2026 survey, plus any placed by a ranking: that brings in POSTECH (296 graduates), GIST and DGIST. Junior colleges (전문대학), cyber universities and graduate-only institutions (such as UST) are left out.
  - **Branch campuses are merged.** Branch campuses (분교: Korea University Sejong, Yonsei Mirae, Hanyang ERICA, Konkuk Glocal, Dongguk WISE) and second campuses (Kyung Hee's Global campus, Hongik Sejong…) are added to their university. Wikidata, THE, ARWU, Leiden and OpenAlex all treat each of these universities as one, so keeping campuses apart would have split one research record and one Wikipedia article across two points. The card says how many campuses were merged.
- **Hong Kong (8).** The eight universities funded by the University Grants Committee (UGC).

## AI exposure for East Asian fields of study

1. **Fields.** Every field is put onto ISCED-F 2013, so that the EU edition's job mixes (`../eu/scripts/fields.py`) can score it. Each job is scored with Microsoft Research's AI applicability score and physical-task share (Tomlinson et al., *Working with AI*, data v1.1) via its SOC 2018 code.
2. **The field level differs by place:**
   - **Taiwan: detailed (four-digit ISCED-F).** The ministry's department codes follow its standard classification of fields of study (學科標準分類, 5th revision), whose first four digits are the ISCED-F detailed field. No mapping is needed; codes without a job mix of their own fall back to their narrow or broad field.
   - **Korea: 121 KEDI standard fields (소계열),** mapped by hand in `scripts/isced_ea.py`, most to one detailed ISCED-F field and some to a weighted mix (aviation splits between aircraft engineering, pilots and cabin crew; finance between accounting and banking; food and nutrition between dietitians and food science; Korean medicine counts as medicine).
   - **Hong Kong: 17 UGC programme categories,** each spread over several ISCED-F fields (“Engineering and Technology” over general, electrical, electronic, mechanical and civil engineering, and so on). This is the coarsest level, so Hong Kong's eight scores sit close together (0.226–0.273).
3. **Universities.** A university's score is the average over its **bachelor's graduates** by field: 2024/25 in Taiwan (bachelor's and two-year top-up degrees, day and evening), KEDI's 2026 survey in Korea (the 2025 school year), and UGC-funded undergraduates in 2024/25 in Hong Kong. Master's and doctoral graduates are left out everywhere, because Korea's open data has none.
4. **A check on field detail.** The score was rebuilt with every field replaced by its narrow (three-digit) and by its broad (two-digit, 11 groups) field. Spearman ρ with the full score: narrow 0.92 overall (Taiwan 0.91, Korea 0.93; Hong Kong's categories are already coarser than narrow fields, 1.00); broad 0.84 overall (Taiwan 0.78, Korea 0.87, Hong Kong 0.91). The broad-field version is shown on the page as a check and not used.

## The 13 measures

| Measure | Source |
|---|---|
| AI exposure, hands-on work | Microsoft Research AI applicability and physical-task share × field mix (above) |
| Fame | Number of Wikipedia language editions with an article on the university (Wikidata sitelinks, December 2026) |
| Women | Taiwan: bachelor's graduates 2024/25. Korea: enrolled students 2026 (data.go.kr university enrolment by department). Hong Kong: undergraduates 2025/26 |
| Field breadth; STEM, health, arts & humanities, business & law shares | Bachelor's graduates by field, on the 11 broad ISCED-F fields. STEM is sciences, ICT, engineering and agriculture; health is counted apart |
| Research output | Leiden Ranking papers 2021–2024 (full counting); for the 174 universities Leiden does not cover, OpenAlex works 2021–2024 scaled to Leiden by the median ratio of the two (0.31) |
| Highly cited papers | Leiden PP(top 10%), 2021–2024, fractional counting; elsewhere OpenAlex two-year mean citedness calibrated to Leiden with a log-linear fit (r 0.82) |
| Size | Bachelor's graduates in one year, all campuses |
| Age | Years since the earliest founding year in Wikidata. For universities formed by a merger or a change of status since 1990, their oldest predecessor's (via “replaces” and “follows”): National Yang Ming Chiao Tung counts from 1896 rather than 2021, Lingnan from 1888, EdUHK from 1939, the University of Taipei from 1895, Pukyong from 1924 |

**Shown but not used in the analysis**, because Korea's open data lacks them: international students (Taiwan: foreign nationals, 2024/25; Hong Kong: non-local students, mostly from mainland China, 2025/26, so the two are not comparable), research degrees per 100 bachelor's and master's graduates (Taiwan doctorates; Hong Kong research postgraduates) and students per full-time teacher (Taiwan only, 2019/20, the latest open release). Korea's open employment-rate file (data.go.kr 15042211) has no university column, so employment is not shown.

## Analysis

The method is the US edition's (`scripts/analyse.py`, adapted from `../us/scripts/analyse.py`):

- **Standardising.** Each measure is trimmed at its 1st and 99th percentiles. Research output, fame, size and age are logged. Values are then z-scored.
- **Missing values** are filled with the median for PCA and UMAP, and given a 5 SD error bar for Bonsai: research for four small institutions without a ROR ID, and five founding years.
- **Error bars** for Bonsai: sampling error from the number of graduates or papers behind each share; 0.3 SD for the field-to-job assumptions; 0.5 SD more for citation shares estimated from OpenAlex.
- **Settings.** UMAP uses 15 neighbours, min_dist 0.25 and seed 42. **Bonsai** runs the official code (commit `1b20c6a`) with 15 nearest neighbours, 300 random NNI moves and 4 random trees, about 35 seconds for 283 leaves.

With the current data:

- **PCA.**
  - PC1 (33%) runs from big, famous, desk-based universities with more AI exposure to hands-on, health-heavy ones.
  - PC2 (19%) is research (papers and highly cited share) against arts, humanities and business.
  - PC3 (15%) runs from STEM-heavy, mostly male universities to large ones with more women and more arts and humanities.
- **Does place drive the picture? Not much.** Place explains 5% of the variation in PC1, 4% in PC2 and 2% in PC3. Only three measures differ much by place: highly cited papers (27% of their variation lies between places, since Hong Kong's eight are all research universities), research output (13%) and field breadth (12%). AI exposure barely differs (2%; means: Hong Kong 0.245, Taiwan 0.235, Korea 0.229). Each university's 10 nearest neighbours across all measures are 68% from its own place, against 48% by chance, and every Bonsai family but the two-member side branch mixes Taiwanese and Korean universities.
- **Faithfulness**, over all 39,903 pairs of universities:

  | Picture | Distance correlation (ρ) | Neighbours kept |
  |---|---|---|
  | Bonsai tree | 0.77 | 57% |
  | 2D PCA | 0.80 | 33% |
  | 3D PCA | 0.91 | 50% |
  | 2D UMAP | 0.73 | 55% |
  | 3D UMAP | 0.75 | 62% |

- **AI exposure.**
  - As in the other editions, it is mostly field mix: hands-on work ρ −0.88, arts & humanities 0.60, business & law 0.57, health −0.54. It goes weakly with fame (0.34) and size (0.24).
  - The lowest scores are nursing and medical universities of technology in Taiwan (Chang Gung University of Science and Technology 0.130, Central Taiwan University of Science and Technology, Fooyin) and Korean health-heavy universities (Kaya, Gimcheon). The highest are language, media and business universities (Wenzao Ursuline University of Languages 0.297, Chungyu University of Film and Arts, Shih Hsin, Takming, Busan University of Foreign Studies).
  - Universities of education average 0.210; universities, universities of technology and industrial universities about 0.23. Public and private universities average the same (0.232).
- **Bonsai families** (numbered by AI exposure): medical and health universities (Taipei Medical, China Medical, Tzu Chi, Konyang); specialist science and technology institutes, mostly male (KAIST, POSTECH, Taiwan Tech, GIST); old, famous research universities (SNU, HKU, NTU, Korea, Yonsei); research universities with more business and law (Sun Yat-sen, Sogang, Ajou, HKBU); younger, smaller universities with little research; big universities with more women (Ewha, HUFS, Chengchi, Tunghai); and language, media and business universities (Busan University of Foreign Studies, Wenzao, Kainan).

## Rankings against the analysis

`scripts/fetch_rankings.py` reuses the EU fetcher to keep the Taiwanese, Korean and Hong Kong entries of THE World University Rankings 2027 (103 entries: Taiwan 50, Korea 45, Hong Kong 8; 99 with a position, the rest “reporters”), ARWU 2025 (50) and the CWTS Leiden Ranking Open Edition 2026 (Asia, all fields, 2021–2024: 107). Leiden lists Hong Kong's universities under China, so they are picked out by ROR ID. `scripts/build_table.py` matches THE and ARWU by Wikidata identifier, then by English name without additions such as “(SKKU)” or “(Seoul campus)”: 98 of 99 THE entries and all 50 ARWU entries are matched (the one left is the National Defense Medical University, not in the ministry's data). Leiden matches by ROR ID: 105 of 107 (the others are the National Defense Medical Center and UST, a graduate-only institution).

- **PCA 1 tracks both, in reverse:** ρ −0.41 with the world position (99 universities) and −0.50 with Leiden (105).
- **AI exposure:** no link with either (ρ −0.02 and −0.03).
- **The 13 measures rebuild the rankings.** A ridge regression, scored by 20-fold cross-validation: world position R² 0.86, typically within 8 places; Leiden R² 0.97, within 4 places. Leiden is almost papers × highly cited share, which are two of the measures.
- **What the world rankings reward:** research output first by far, then AI exposure (that is, desk-based fields, once research is held fixed) and highly cited papers.
- **Placed higher than their measures predict:** Woosong, DGIST, Asia University (Taiwan), Yuan Ze, Yunlin University of Science and Technology. **Lower:** Dankook, EdUHK (its highly cited share, 18%, would put it near the top on its own), Tzu Chi, Changwon National, Kaohsiung University of Science and Technology.

## Caveats

- **AI exposure is not job loss.** The Microsoft score measures how much of a job's work people already do successfully with an AI chatbot. The field-to-job mixes are judgement calls made with Claude, and so are the Korean and Hong Kong field mappings.
- **Bachelor's graduates only.** Universities with large graduate schools (most research universities, and all eight in Hong Kong) are scored on their undergraduate mix.
- **Different field detail.** Taiwan's scores rest on detailed fields, Korea's on 121 fields and Hong Kong's on 17 categories. The broad-field check above shows how much detail moves the scores.
- **Different years and populations** for some measures: women counts graduates in Taiwan but students in Korea and Hong Kong; Korea's graduates are from a 2026 survey, Taiwan's and Hong Kong's from 2024/25.
- **Research outside Leiden is estimated.** OpenAlex counts every work it links to an institution, so its counts are scaled; 174 universities, mostly small, rely on it.
- **Fame is a rough stand-in.** Language-edition counts reward universities with an international profile and can be inflated by machine-translated stubs.

## Rebuilding

Downloaded files are kept in `data/sources/raw/` (not committed) and read with `python3 -I`. The ministry and UGC files were downloaded through each portal's own download button (no account):

- Taiwan, data.gov.tw: graduates (dataset 9619), students (9622), foreign students (26208), students per teacher (26219) → `raw/tw_graduates/`, `raw/tw_students/`, `raw/tw_foreign/`, `raw/tw_ratio/`.
- Korea, data.go.kr: KEDI graduates by university and field 2014–2026 (15053809, zip → `part1.csv`) → `raw/kr_kedi_grads/`; university enrolment by department (15164558) → `raw/kr_enrol/`.
- Hong Kong, data.gov.hk (served from the CSDI portal): `scripts/fetch_hk.py` → `raw/hk_*/rows.json`.

```
python3 -I scripts/fetch_hk.py          # Hong Kong UGC tables (data/sources/raw/hk_*/)
python3 -I scripts/fetch_wikidata.py    # data/sources/wikidata.csv (by country; Hong Kong by ROR ID)
python3 -I scripts/fetch_rankings.py    # data/sources/{the_wur_2027_ea,arwu_2025_ea,leiden_open_2026_ea}.csv
python3 -I scripts/build_table.py       # data/universities.csv, fields.csv, ror_list.txt
python3 -I scripts/fetch_openalex.py    # data/sources/openalex.csv (keyless, 6 requests)
python3 -I scripts/build_table.py       # again, with the OpenAlex figures
python3 -I scripts/analyse.py prepare   # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh   # data/bonsai_output/ (see the script for setup)
python3 -I scripts/analyse.py finish    # PCA, UMAP, families, rankings; writes data.js and preview.js
```

## Data licences

Taiwan's Ministry of Education open data: Open Government Data License, version 1.0. Korea's data.go.kr files: free reuse (KEDI's graduates file, no restriction; the enrolment file, KOGL Type 1, attribution). Hong Kong's data.gov.hk: free reuse under its terms and conditions, with attribution. Microsoft Research *Working with AI* data v1.1: CC BY 4.0. CWTS Leiden Ranking Open Edition: CC0. OpenAlex and Wikidata: CC0. THE and ARWU: positions only. Bonsai: CC BY-NC 4.0 (de Groot, Morillo Leonardo, Pachkov & van Nimwegen).
