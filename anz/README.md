# How exposed to AI are universities in Australia and New Zealand?

An interactive map of 50 universities, Australia's 42 and New Zealand's eight, each treated as the sum of its graduates' fields of study. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 13 more measures of students, research and field mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other. THE, ARWU and the Leiden Ranking sit beside the analysis.

**Live: [sthsci.github.io/cooked-whatif/anz](https://sthsci.github.io/cooked-whatif/anz/)** · part of [cooked-whatif](../README.md), after the [UK](../universities/README.md), [EU](../eu/README.md) and [US](../us/README.md) editions

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**, which placed Chinese universities by fame (名气大 ↔ 谁啊?) and AI exposure (值 ↔ 凉了). The scoring follows **“How cooked is your job?” by @Ananth7e**, as in the [Imperial programmes edition](../imperial/). This page is a recreation of that idea for universities in Australia and New Zealand, built with Claude (Opus 5.5) as a test. It is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, the Australian Government Department of Education, TEQSA, the New Zealand Ministry of Education, the Tertiary Education Commission (TEC) or the ranking organisations.

## What's on the page

The page is the US edition's: the same map (1D, 2D, 3D, PCA, UMAP), Bonsai tree, PCA section, UMAP and Bonsai results, rankings section, measure cards, table, figure export and comments. The changes are:

- **Country chips.** Shapes and the chips above the map show the country (Australia or New Zealand).
- **States and groups.** Colour by state or territory (New Zealand counts as one), by university group (Group of Eight, Australian Technology Network, Innovative Research Universities, Regional Universities Network, other Australian universities, New Zealand), or by public or private. A menu filters to one state or one group.
- **Fewer measures.** No pay, selectivity or student/staff ratios: there is no comparable source for both countries. 15 measures instead of the US edition's 21.
- **Fields.** Each card lists the university's biggest broad fields of education, with their AI exposure and hands-on share at that university. Australian cards say that only broad fields are known.

## Universities

- **Australia:** every provider in the category “Australian University” on TEQSA's National Register of higher education providers (data.gov.au, December 2026), linked to Wikidata by official website. Two adjustments:
  - **Adelaide University**, registered in 2026 from the merger of the University of Adelaide and the University of South Australia, has no graduates yet. Its two predecessors, still reported separately in the 2025 data, stand in for it.
  - **The Australian University of Theology** is left out: the 2025 completions count it with the non-university providers.
- **New Zealand:** its eight universities.

That gives 50 (NSW 13, Victoria 9, Queensland 8, WA 5, SA 3, ACT 2, Tasmania 1, NT 1, New Zealand 8). A university's state is that of its registered address; most teach on several campuses, some in other states or overseas. University groups are as recorded in Wikidata (member of, P463) in December 2026: Go8 8, ATN 4, IRU 7, RUN 6, unaligned 17.

## Graduates by field

Bachelor's and postgraduate coursework completions in 2025, all citizenships (including offshore and online students). Research degrees are left out of the field mix, as in the other editions.

- **Australia: broad fields only.** The Department of Education's *award course completions 2025* pivot table gives each university's completions by state, citizenship, course level, gender and **broad** field of education (12 ASCED fields), with a second field for combined courses. `scripts/read_au_pivot.py` reads the pivot cache; a combined course (such as arts/law) counts half to each of its two fields. The national Section 14 tables have narrow fields, but not per university. As a check, `scripts/check_au_totals.py` compares the extract with the published Section 14 totals (table 14.8): all 42 universities match within 2.5% (the pivot table's counts are perturbed for privacy), and the totals within 0.01%.
- **New Zealand: narrow fields within broad.** Education Counts' *students gaining qualifications from tertiary education providers 2016–2025* (`scripts/read_nz_com.py`) gives each university's 2025 completions by broad field and level (table COM.25), all students. Each broad field is split into narrow fields in the proportions of the university's own domestic graduates in the TEC's post-study outcomes data (`scripts/read_nz_tec.py`: degree and postgraduate levels, graduates 2020–2023, all ages). Levels used: “Bachelors degrees 7”, “Graduate certificates/diplomas 7”, “Honours & postgrad. cert/dips. 8” and “Masters 9” (which includes research master's). Counts are rounded to 5 (Education Counts) or randomly rounded to 3 (TEC).

## AI exposure for Australian and New Zealand fields

1. **Fields.** ASCED (Australia) and NZSCED (New Zealand) share their broad and narrow codes. Each of the 71 narrow fields (`scripts/asced.py`) is mapped to an ISCED-F 2013 detailed field of the EU edition (`../eu/scripts/fields.py`) and takes its mix of typical jobs; optical science and public health borrow the US edition's mixes. Each job is scored with Microsoft Research's AI applicability score and physical-task share (Tomlinson et al., *Working with AI*, data v1.1) via its SOC 2018 code.
2. **Broad fields.** Where only a broad field is known (all of Australia), it stands for a typical mix of its narrow fields (`asced.BROAD_MIX`, rough shares of Australian university completions). Health, for example, is scored as 38% nursing, 14% rehabilitation therapies, 14% public health, 12% medicine and so on. Differences inside a broad field are therefore invisible in Australia. One exception: the University of Divinity's society-and-culture graduates are scored as philosophy and religious studies (theology), since that is all it teaches.
3. **Universities.** A university's score is the graduate-weighted average over its fields.
4. **How coarse is that? (sanity check, printed by `build_table.py`)**
   - In New Zealand, where narrow fields are known, scoring from broad fields alone moves a university's AI exposure by 0.0035 on average, about a fifth of the spread between universities (SD 0.019), and keeps their order with Spearman ρ 0.90.
   - Field by field, the assumed broad-field mixes give within 0.008 of the AI exposure that New Zealand graduates' real narrow mix gives (Health 0.146 assumed against 0.140 observed; Society and culture 0.236 against 0.244; others closer).
   - So the broad-field version keeps the big picture but blurs universities whose narrow mix is unusual. `analyse.py` gives Bonsai an extra 0.2 SD of error on Australia's AI exposure, hands-on work and field shares to allow for this.

## The 15 measures

| Measure | Source |
|---|---|
| AI exposure, hands-on work | Microsoft Research AI applicability and physical-task share × field mix (above) |
| Fame | Number of Wikipedia language editions with an article on the university (Wikidata sitelinks, December 2026) |
| Women among graduates | Australia: pivot table, female share of bachelor's and coursework completions. New Zealand: COM.24 (gender by level), same levels |
| International graduates | Australia: overseas citizenship in the pivot table. New Zealand: COM.21 (domestic and international by level) |
| Research degrees per 100 graduates | Australia: “postgraduate research” completions (mostly doctorates, some research master's). New Zealand: doctorates (COM.21) |
| Size | Bachelor's and postgraduate coursework completions, 2025 |
| Field breadth | Effective number of the 12 broad fields (exp of entropy) |
| STEM, health, arts & humanities, business & law shares | Fields grouped by ISCED-F broad field, as in the other editions (STEM includes agriculture and veterinary studies; health and welfare includes social work; communication and media count as social sciences) |
| Research output | Leiden Ranking papers 2021–2024 (full counting); for the three universities Leiden does not cover (Avondale, Divinity, Torrens), OpenAlex works 2021–2024 scaled by the median ratio of the two (0.24) |
| Highly cited papers | Leiden PP(top 10%), 2021–2024, fractional counting; for the same three, OpenAlex two-year mean citedness calibrated to Leiden with a log-linear fit (r 0.63) |
| Age | Years since the founding year (inception) in Wikidata |

Nothing is missing, so nothing is imputed: New Zealand's women's share comes from COM.24, which gives gender by provider. **Pay** is left out: the TEC publishes New Zealand graduates' earnings by university and field, but there is no per-university equivalent for Australia, so it is not used (it could be shown for New Zealand alone later). **Student/staff ratios** are left out.

## Analysis

The method is the US edition's (`scripts/analyse.py`), scaled to 50 universities:

- **Standardising.** Each measure is trimmed at its 2nd and 98th percentiles (with 50 universities, this pulls in the single most extreme value at each end, such as the University of Divinity's all-theology field mix, which otherwise dominated PC2). Research output, fame, size and age are logged. Values are then z-scored.
- **Error bars** for Bonsai: sampling error from the number of graduates or papers behind each share; 0.3 SD for the field-to-job assumptions; 0.2 SD more on Australia's field-based measures (above); 0.5 SD more for citation shares estimated from OpenAlex.
- **Settings.** UMAP uses 10 neighbours, min_dist 0.25 and seed 42. **Bonsai** runs the official code (commit `1b20c6a`) with 10 nearest neighbours, 300 random NNI moves and 4 random trees, about 10 seconds for 50 leaves. Families: the tree cut top-down into five clades of at least three universities.

With the current data:

- **PCA.**
  - PC1 (45%) is AI exposure against hands-on work: more AI exposure, STEM and business on one side, more hands-on work, women and health on the other.
  - PC2 (18%) is size and research (size, papers, fame) against arts and humanities.
  - PC3 (13%) is international graduates and highly cited papers against age and research degrees.
- **Faithfulness**, over all 1,225 pairs of universities:

  | Picture | Distance correlation (ρ) | Neighbours kept (5) |
  |---|---|---|
  | Bonsai tree | 0.83 | 65% |
  | 2D PCA | 0.85 | 42% |
  | 3D PCA | 0.94 | 60% |
  | 2D UMAP | 0.66 | 59% |
  | 3D UMAP | 0.68 | 60% |

- **AI exposure.**
  - As elsewhere, it is mostly field mix: hands-on work r −0.96, health share −0.92, women −0.83, business & law 0.73, STEM 0.63.
  - Lowest: Australian Catholic University 0.178, Notre Dame Australia 0.179, Tasmania 0.182 (health and education heavy). Highest: the University of Divinity 0.268 (theology, 245 graduates), then Lincoln 0.245, ANU 0.245 and RMIT 0.244.
  - Group averages: Group of Eight 0.232, ATN 0.227, New Zealand 0.227, unaligned 0.214, IRU 0.213, RUN 0.203. Australia averages 0.217, New Zealand 0.227.
- **Bonsai families:** health-heavy universities with less AI exposure (Tasmania, La Trobe, James Cook, ACU); regional universities (Charles Sturt, UNE, UniSQ, UniSC, Federation); broad older universities (Auckland, Adelaide, RMIT, QUT); a mostly New Zealand family with more arts and humanities (Canterbury, Victoria University of Wellington, Waikato, Massey, with Canberra and UniSA); and large, international, business-heavy research universities (Sydney, Melbourne, ANU, UQ, Monash). Otago and Newcastle form a small side branch. Part of what sets the New Zealand family apart may come from its finer field data.

## Rankings against the analysis

`scripts/fetch_rankings.py` reuses the EU fetcher to keep the Australian and New Zealand entries of THE World University Rankings 2027 (45), ARWU 2025 (36) and the CWTS Leiden Ranking Open Edition 2026 (47, Oceania, all fields, 2021–2024). `scripts/build_table.py` matches THE and ARWU by Wikidata identifier, then by name; Leiden by ROR ID. All are matched except THE's entry for the merged **Adelaide University** (=141): it has no graduates yet, so the University of Adelaide and the University of South Australia carry only their ARWU positions.

- The world position places 46 of the 50 universities, Leiden 47.
- **PCA 1 tracks both:** ρ 0.71 with the world position and 0.74 with Leiden.
- **AI exposure.** Both place universities with more AI exposure higher (ρ 0.48 each).
- **The 15 measures rebuild the rankings.** A ridge regression, scored by 10-fold cross-validation: world position R² 0.85, typically within 4 places; Leiden R² 0.96, within 2 places.
- **What the world rankings reward:** research output, then highly cited papers and fame.
- **Placed higher than their measures predict:** UWA, Swinburne, Melbourne, UTS. **Lower:** Edith Cowan, AUT, ACU, Lincoln.

## Caveats

- **AI exposure measures how much of a job's work people already do successfully with an AI chatbot**, not what will happen to the job. The field-to-job mixes are judgement calls made with Claude.
- **Australian fields are coarse** (broad fields only); see the sanity check above. New Zealand's narrow split comes from domestic graduates of 2020–2023 and is applied to all 2025 graduates, international ones included.
- **Research degrees are not quite comparable:** Australia's include research master's, New Zealand's are doctorates only; New Zealand's “Masters 9” coursework level includes research master's.
- **International graduates** in Australia include students taught offshore and online, which is why some universities with large overseas programmes (Murdoch, Torrens, Victoria University) score high.
- **Small numbers.** With 50 universities, the families, ranking models and nearest neighbours rest on few points.
- **Fame is a rough stand-in.** Language-edition counts reward universities with an international profile.

## Sources and blocked downloads

The three government sites refused scripted downloads: education.gov.au timed out, Education Counts answered with a Cloudflare challenge, and the TEC site with an Imperva bot check. None was bypassed. The files were downloaded by hand in a browser and saved into `data/sources/raw/`:

| Folder | File | Size |
|---|---|---|
| `au_pivot/` | Award Course Completions Pivot Table 2025.xlsx (Department of Education) | 2.47 MB |
| `au_s14/` | 2025_Section14_Award_Course_Completions.xlsx (Department of Education; used only for the check) | 91 kB |
| `nz_com/` | students-gaining-qualifications-from-tertiary-education-providers-2016-2025.xlsx (Education Counts) | 700 kB |
| `nz_tec_areas/` | Post-study-outcomes-Provider-level-data-by-areas-of-study.xlsx (TEC) | 6.37 MB |
| `teqsa/` | providers.csv (TEQSA National Register via data.gov.au, fetched by script) | 108 kB |

`scripts/fetch_sources.py` lists the URLs. It also lists four optional files (Section 2 student data, staff data, TEC demographics, Education Counts provider summaries) that were looked at but are not needed.

## Rebuilding

Downloaded files are kept in `data/sources/raw/` (not committed) and read only with `python3 -I`, with their paths passed as arguments.

```
python3 scripts/fetch_sources.py        # TEQSA register; lists the hand-downloaded files and where they go
python3 scripts/fetch_wikidata.py       # data/sources/wikidata.csv
python3 scripts/fetch_rankings.py       # data/sources/{the_wur_2027_anz,arwu_2025_anz,leiden_open_2026_anz}.csv
python3 scripts/fetch_openalex.py       # data/sources/openalex.csv (keyless, by ROR)
python3 -I scripts/read_au_pivot.py "data/sources/raw/au_pivot/Award Course Completions Pivot Table 2025.xlsx" data/sources/au_completions_2025.csv
python3 -I scripts/read_nz_com.py data/sources/raw/nz_com/students-gaining-qualifications-from-tertiary-education-providers-2016-2025.xlsx   # data/sources/nz_com_universities_2025.csv
python3 -I scripts/read_nz_tec.py data/sources/raw/nz_tec_areas/Post-study-outcomes-Provider-level-data-by-areas-of-study.xlsx data/sources/nz_tec_universities.csv
python3 -I scripts/check_au_totals.py data/sources/raw/au_s14/2025_Section14_Award_Course_Completions.xlsx   # optional check
python3 -I scripts/build_table.py       # data/universities.csv, fields.csv (prints the sanity checks)
python3 -I scripts/analyse.py prepare   # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh   # data/bonsai_output/ (see the script for setup)
python3 -I scripts/analyse.py finish    # PCA, UMAP, families, rankings; writes data.js and preview.js
```

`data/universities.csv` carries the columns the World #1 page reads, including `country` (“Australia” or “New Zealand”) and `where` (state name, or “New Zealand”).

## Data licences

Australian and New Zealand government data (Department of Education, Education Counts, TEC) are generally released under CC BY 4.0; check each publisher's terms before reuse. TEQSA National Register on data.gov.au: CC BY 2.5 AU. Microsoft Research *Working with AI* data v1.1: CC BY 4.0. CWTS Leiden Ranking Open Edition: CC0. OpenAlex and Wikidata: CC0. THE and ARWU: positions only. Bonsai: CC BY-NC 4.0 (de Groot, Morillo Leonardo, Pachkov & van Nimwegen).
