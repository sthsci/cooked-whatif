# How exposed to AI are universities in mainland China, Japan, Taiwan, South Korea and Hong Kong?

An interactive map of 797 universities in mainland China (402), South Korea (157), Taiwan (118), Japan (108), Hong Kong (8) and Macau (4). In Taiwan, South Korea and Hong Kong each university is treated as the sum of its bachelor's graduates' fields of study. Mainland China, Japan and Macau publish no such data by university, so their field mix is **estimated from research output** (a research proxy, below) and drawn with hollow marks. Every university is placed by how much of its graduates' typical work AI can already do, how famous it is, and 11 more measures of students, research and field mix. PCA, UMAP and a **Bonsai** tree then show which universities really resemble each other, across borders. THE, ARWU and the Leiden Ranking sit beside the analysis.

**Live: [sthsci.github.io/cooked-whatif/east-asia](https://sthsci.github.io/cooked-whatif/east-asia/)** · part of [cooked-whatif](../README.md), after the [UK](../universities/README.md), [EU](../eu/README.md) and [US](../us/README.md) editions

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**. That chart placed universities in mainland China by fame (名气大 ↔ 谁啊?) and by how “cooked” they are (值 ↔ 凉了). This page is a recreation of that idea for mainland China and its neighbours in Taiwan, South Korea, Hong Kong and Macau, built with Claude (Opus 5.5) as a test. **Mainland China's field mix is estimated**, because there is no open data on its graduates by university and field of study. The scoring follows the [Imperial programmes edition](../imperial/), itself a recreation of “How cooked is your job?” by @Ananth7e. This project is not affiliated with or endorsed by @lesliedqbb, @Ananth7e, any university, China's Ministry of Education, Taiwan's Ministry of Education, Korea's Ministry of Education, KEDI (the Korean Educational Development Institute), Hong Kong's University Grants Committee or the ranking organisations.

## What's on the page

The page works like the US edition: the same map (1D, 2D, 3D, PCA, UMAP), Bonsai tree, PCA section, UMAP and Bonsai results, rankings section, measure cards, table, figure export and comments. The East Asian changes are:

- **Places.** Shapes and the chips above the map show the place (mainland China ▲, Taiwan ●, South Korea ■, Hong Kong ◆, Macau ✚). A menu filters to one city, province or region (Taipei, Seoul, Gyeonggi, Zhejiang…).
- **Field data.** Universities whose field mix is estimated from research (mainland China, Macau) have **hollow marks** on every chart, “estimated” in the table and a note on their card. A second menu shows only one kind, and you can colour by it (“Field data”) or use the presets “AI exposure by field data” and “UMAP by field data”. Measures missing for whole places (women, size, international students, doctorates, students per teacher) leave those universities off charts that use them rather than drawing them at the median.
- **Categories.** Colour by type (university, university of technology, university of education, industrial university, and for mainland China science and engineering, medical, and agriculture and forestry universities), by national/public or private, by place or by field data.
- **Names.** English names from Wikidata, with the local name on each card and in the table. Search works in English, Chinese (traditional or simplified, 臺 or 台) and Korean.
- **Fields.** Each card lists the university's biggest ISCED-F narrow fields (such as “Business and administration” or “Health”), with their AI exposure and hands-on share at that university. Hong Kong's are marked “(broad)”, and mainland China's and Macau's, which are the 11 broad fields, “(estimated)”: see below.
- Not carried over from the US edition: pay, selectivity, the Make it #1 page and believability. There is no open data for them here.

## Universities

- **Taiwan (118).** Universities, universities of technology and universities of education (the Ministry of Education's 體系別 一般, 技職, 師範) with at least 300 bachelor's and master's graduates in 2024/25, plus any placed by THE, ARWU or Leiden. Junior colleges, which give no bachelor's degrees, drop out. The military and police academies (such as the National Defense Medical University) are not in the ministry's open data.
- **South Korea (157).** Four-year universities, universities of education and industrial universities (KEDI's 학제 대학교, 교육대학, 산업대학) with at least 300 bachelor's graduates in KEDI's 2026 survey, plus any placed by a ranking: that brings in POSTECH (296 graduates), GIST and DGIST. Junior colleges (전문대학), cyber universities and graduate-only institutions (such as UST) are left out.
  - **Branch campuses are merged.** Branch campuses (분교: Korea University Sejong, Yonsei Mirae, Hanyang ERICA, Konkuk Glocal, Dongguk WISE) and second campuses (Kyung Hee's Global campus, Hongik Sejong…) are added to their university. Wikidata, THE, ARWU, Leiden and OpenAlex all treat each of these universities as one, so keeping campuses apart would have split one research record and one Wikipedia article across two points. The card says how many campuses were merged.
- **Hong Kong (8).** The eight universities funded by the University Grants Committee (UGC).
- **Japan (108).** Every Japanese institution in the CWTS Leiden Ranking Open Edition 2026, built in [`../japan/`](../japan/README.md) with `../world/scripts/leiden_edition.py` and copied in by `scripts/add_japan.py`. Japan publishes no graduates by university and field in a form this site can use, so the field mix is the same research proxy as mainland China's, and the marks are hollow. Women students and size are empty for these rows, as they are for most of the edition.
- **Mainland China (402) and Macau (4).** Every university in the CWTS Leiden Ranking Open Edition 2026 (Leiden lists all of them, and Hong Kong's, under China; Hong Kong's eight are counted above, with seven in Leiden). Leiden includes universities by research output, so these are China's research universities: smaller teaching universities and all vocational colleges are left out, which matters when comparing places (below). Also in: the University of Chinese Academy of Sciences, the University Town of Shenzhen and the China Academy of Chinese Medical Sciences, which Leiden lists as universities. English names from ROR (Wikidata for the rest of the edition), simplified Chinese names, city and province from ROR, founding years from Wikidata (ROR where Wikidata has none). The type is read from the English name (normal → university of education; medical, pharmaceutical or traditional Chinese medicine → medical; agriculture, forestry, ocean → agriculture and forestry; technology, polytechnic, engineering and similar → science and engineering; otherwise university), because China's own classification is not open data. All are public except Westlake University; in Macau, MUST and City University of Macau are private.

## Mainland China and Macau: the research proxy

**No open graduate data.** China's Ministry of Education publishes national and provincial totals of graduates by discipline, and each university publishes its own employment-quality report (就业质量年度报告) as a PDF, but there is no open dataset of graduates by university and field of study. A 20-minute search found nothing usable; Macau has none either. So their field mix is estimated from research output by `../world/scripts/research_proxy.py`, shared with the world edition:

- **Input.** Each university's papers in 2021–2024 in the Leiden Ranking's five main fields (biomedical and health sciences; life and earth sciences; mathematics and computer science; physical sciences and engineering; social sciences and humanities), all 3,048 Leiden universities, CC0. No OpenAlex calls.
- **Model.** A matrix fitted on universities that have both research and graduate data spreads those papers over the 11 ISCED-F broad fields. Words in the name add to that: medicine and technology (fitted), and normal/teacher, finance/economics, foreign studies/languages, agriculture/forestry, political science/law, arts/music and sport (set by judgement).
- **Scores.** AI exposure and hands-on work then follow from the broad fields' generic job mixes, calibrated to the graduate scale. STEM, health, arts & humanities and business & law shares are estimated graduate shares, defined as elsewhere (`data/sources/proxy_cn.csv`).
- **Validation.** Leaving each edition out in turn (946 universities in the EU, US, Canada and East Asia editions), the estimate's Pearson r with real graduate data is 0.71 for AI exposure (0.83 within East Asia), 0.72 for hands-on work, 0.77 for STEM share, 0.82 for health share, 0.57 for business share and only 0.21 for arts & humanities. Its rank correlation for AI exposure is 0.34 overall and 0.68 within East Asia. So it tells medical, technical, teacher-training and comprehensive universities apart, but ranks similar comprehensive universities only roughly. All medical universities, for example, come out at about 0.164.
- **Not available:** women's share and size (graduates), so these are blank in `data/universities.csv` for mainland China and Macau (no official data found), and international students, doctorates and students per teacher.

## AI exposure for East Asian fields of study

1. **Fields.** Every field is put onto ISCED-F 2013, so that the EU edition's job mixes (`../eu/scripts/fields.py`) can score it. Each job is scored with Microsoft Research's AI applicability score and physical-task share (Tomlinson et al., *Working with AI*, data v1.1) via its SOC 2018 code.
2. **The field level differs by place:**
   - **Taiwan: detailed (four-digit ISCED-F).** The ministry's department codes follow its standard classification of fields of study (學科標準分類, 5th revision), whose first four digits are the ISCED-F detailed field. No mapping is needed; codes without a job mix of their own fall back to their narrow or broad field.
   - **Korea: 121 KEDI standard fields (소계열),** mapped by hand in `scripts/isced_ea.py`, most to one detailed ISCED-F field and some to a weighted mix (aviation splits between aircraft engineering, pilots and cabin crew; finance between accounting and banking; food and nutrition between dietitians and food science; Korean medicine counts as medicine).
   - **Hong Kong: 17 UGC programme categories,** each spread over several ISCED-F fields (“Engineering and Technology” over general, electrical, electronic, mechanical and civil engineering, and so on). This is the coarsest level, so Hong Kong's eight scores sit close together (0.226–0.273).
3. **Universities.** A university's score is the average over its **bachelor's graduates** by field (for mainland China and Macau, over the estimated broad-field mix above): 2024/25 in Taiwan (bachelor's and two-year top-up degrees, day and evening), KEDI's 2026 survey in Korea (the 2025 school year), and UGC-funded undergraduates in 2024/25 in Hong Kong. Master's and doctoral graduates are left out everywhere, because Korea's open data has none.
4. **A check on field detail** (Taiwan, Korea and Hong Kong). The score was rebuilt with every field replaced by its narrow (three-digit) and by its broad (two-digit, 11 groups) field. Spearman ρ with the full score: narrow 0.92 overall (Taiwan 0.91, Korea 0.93; Hong Kong's categories are already coarser than narrow fields, 1.00); broad 0.84 overall (Taiwan 0.78, Korea 0.87, Hong Kong 0.91). The broad-field version is shown on the page as a check and not used.

## The 13 measures

| Measure | Source |
|---|---|
| AI exposure, hands-on work | Microsoft Research AI applicability and physical-task share × field mix (above) |
| Fame | Number of Wikipedia language editions with an article on the university (Wikidata sitelinks, December 2026) |
| Women | Taiwan: bachelor's graduates 2024/25. Korea: enrolled students 2026 (data.go.kr university enrolment by department). Hong Kong: undergraduates 2025/26. Mainland China, Macau: not available |
| Field breadth; STEM, health, arts & humanities, business & law shares | Bachelor's graduates by field, on the 11 broad ISCED-F fields (mainland China, Macau: the research proxy). STEM is sciences, ICT, engineering and agriculture; health is counted apart |
| Research output | Leiden Ranking papers 2021–2024 (full counting; every university in mainland China and Macau); for the 178 universities Leiden does not cover (Taiwan, Korea and one in Hong Kong), OpenAlex works 2021–2024 scaled to Leiden by the median ratio of the two (0.31) |
| Highly cited papers | Leiden PP(top 10%), 2021–2024, fractional counting; elsewhere OpenAlex two-year mean citedness calibrated to Leiden with a log-linear fit (r 0.82) |
| Size | Bachelor's graduates in one year, all campuses. Mainland China, Macau: not available |
| Age | Years since the earliest founding year in Wikidata. For universities formed by a merger or a change of status since 1990, their oldest predecessor's (via “replaces” and “follows”): National Yang Ming Chiao Tung counts from 1896 rather than 2021, Lingnan from 1888, EdUHK from 1939, the University of Taipei from 1895, Pukyong from 1924 |

**Shown but not used in the analysis**, because Korea's open data lacks them: international students (Taiwan: foreign nationals, 2024/25; Hong Kong: non-local students, mostly from mainland China, 2025/26, so the two are not comparable), research degrees per 100 bachelor's and master's graduates (Taiwan doctorates; Hong Kong research postgraduates) and students per full-time teacher (Taiwan only, 2019/20, the latest open release). Korea's open employment-rate file (data.go.kr 15042211) has no university column, so employment is not shown.

## Analysis

The method is the US edition's (`scripts/analyse.py`, adapted from `../us/scripts/analyse.py`):

- **Standardising.** Each measure is trimmed at its 1st and 99th percentiles. Research output, fame, size and age are logged. Values are then z-scored.
- **Missing values** are filled with the median for PCA and UMAP, and given a 5 SD error bar for Bonsai: research for four small institutions without a ROR ID, and a few founding years. **Women's share and size are missing for all 406 universities in mainland China and Macau**, so the median would line them all up: for PCA and UMAP each is instead the average of the 10 most similar universities that have it (on the other, complete measures); for Bonsai it is unknown (5 SD). Bonsai family profiles use observed values only.
- **Error bars** for Bonsai: sampling error from the number of graduates or papers behind each share; 0.3 SD for the field-to-job assumptions; 0.5 SD more for citation shares estimated from OpenAlex. For the research proxy, √(1 − r²) from its validation: 0.56 SD for AI exposure (r 0.83 in East Asia), 0.70 for hands-on work and field breadth, 0.64 STEM, 0.57 health, 0.82 business & law, 0.98 arts & humanities.
- **Settings.** UMAP uses 15 neighbours, min_dist 0.25 and seed 42. **Bonsai** runs the official code (commit `1b20c6a`) with 15 nearest neighbours, 300 random NNI moves and 4 random trees, about nine minutes for 797 leaves.

With the current data:

- **PCA.**
  - PC1 (34%) runs from hands-on, health-heavy universities to desk-based, STEM-heavy and broad ones with more AI exposure.
  - PC2 (22%) is research (papers and highly cited share), with size and age, against arts and humanities.
  - PC3 (15%) runs from STEM-heavy universities to famous, older ones with more women and more arts and humanities.
- **Does place drive the picture? Partly, mostly through who is included.** Place explains 1% of the variation in PC1 and 5% in PC3, but 47% in PC2, the research axis: every university from mainland China and Macau is a Leiden research university, while Taiwan and Korea include many small teaching universities. The measures that differ most by place are highly cited papers (49% of their variation lies between places), research output (43%) and the arts & humanities share (23%: the research-based estimate gives mainland China far fewer arts and humanities graduates, and it is weakest on that share). AI exposure differs little (7%; means: Hong Kong 0.245, Macau 0.237, Taiwan 0.235, Korea 0.229, mainland China 0.219). Each university's 10 nearest neighbours across all measures are 80% from its own place, against 42% by chance. Four of the eight Bonsai groups (families 2, 3 and 4 and the small branches) are all mainland Chinese, partly because of who is included, partly because estimated field mixes are smoother than real ones, and partly because women's share and size are unknown for them.
- **Faithfulness**, over all 237,016 pairs of universities:

  | Picture | Distance correlation (ρ) | Neighbours kept |
  |---|---|---|
  | Bonsai tree | 0.83 | 47% |
  | 2D PCA | 0.85 | 26% |
  | 3D PCA | 0.93 | 43% |
  | 2D UMAP | 0.60 | 56% |
  | 3D UMAP | 0.66 | 61% |

- **AI exposure.**
  - As in the other editions, it is mostly field mix: hands-on work ρ −0.87, business & law 0.66, health −0.55, arts & humanities 0.55. It goes weakly with fame (0.30).
  - The lowest scores are Taiwanese nursing and medical universities of technology (Chang Gung University of Science and Technology 0.130) and mainland China's medical universities (all about 0.164, since the estimate gives them nearly the same mix). The highest are language, media and business universities: Wenzao Ursuline University of Languages (0.297) in Taiwan, and in mainland China the foreign-studies and finance and economics universities (Guangdong University of Foreign Studies 0.254, Shanghai International Studies, Shanghai University of Finance and Economics).
  - In mainland China, by type: medical 0.165, agriculture and forestry 0.213, normal 0.218, comprehensive and science and engineering 0.232. The estimated scores spread less than measured ones (SD 0.024 against 0.027).
- **Bonsai families** (numbered by AI exposure): 1, medical, health, sport and arts universities from all places (Chang Gung, Taipei Medical, Beijing University of Chinese Medicine); 2, older mainland Chinese provincial universities with highly cited papers (Zhejiang Sci-Tech, Northwest, Shanxi); 3, less famous mainland Chinese science and technology universities (Jiangsu and Taiyuan Universities of Science and Technology); 4, mainland China's science and engineering research universities (USTC, Jilin, HIT, Beihang, Nankai); 5, big, famous, broad research universities (PKU, Tsinghua, Nanjing, Fudan, SNU, HKU); 6, younger technical universities with fewer women (KAIST, POSTECH, Taiwan Tech, MUST); 7, business, law and language universities (Ewha, HUFS, Chengchi, Shanghai International Studies, Sogang); and small branches, mostly mainland China's normal universities and technical colleges (Jiangsu Normal, Chongqing Normal, Qilu University of Technology).

## Rankings against the analysis

`scripts/fetch_rankings.py` reuses the EU fetcher to keep the mainland Chinese, Taiwanese, Korean, Hong Kong and Macau entries of THE World University Rankings 2027 (209 entries: mainland China 102, Taiwan 50, Korea 45, Hong Kong 8, Macau 4; 204 with a position, the rest “reporters”), ARWU 2025 (274) and the CWTS Leiden Ranking Open Edition 2026 (Asia, all fields, 2021–2024: 513). Leiden lists Hong Kong's and Macau's universities under China, so they are picked out by ROR ID. `scripts/build_table.py` matches THE and ARWU by Wikidata identifier, then by English name within each place (Soochow University is both in Suzhou and in Taipei): 200 of 204 THE entries and 271 of 274 ARWU entries are matched. Those left are not in the edition: Xi'an Jiaotong-Liverpool, Wenzhou-Kean, Dalian University, CUHK-Shenzhen and China University of Mining and Technology (Beijing) are not in Leiden, and the National Defense Medical University is not in Taiwan's data. Peking Union Medical College's ARWU position goes to Leiden's “Chinese Academy of Medical Sciences & Peking Union Medical College”. Leiden matches by ROR ID: 511 of 513 (the others are the National Defense Medical Center and UST, a graduate-only institution).

- **PCA 1 tracks both, in reverse:** ρ −0.26 with the world position (327 universities) and −0.31 with Leiden (511).
- **AI exposure:** hardly any link (ρ −0.07 and −0.13).
- **The 13 measures rebuild the rankings.** A ridge regression, scored by 20-fold cross-validation: world position R² 0.79, typically within 33 places; Leiden R² 0.98, within 17 places. Leiden is almost papers × highly cited share, which are two of the measures.
- **What the world rankings reward:** research output first by far, then AI exposure (desk-based fields, once research is held fixed), highly cited papers and hands-on work.
- **Placed higher than their measures predict:** City University of Macau, Asia University (Taiwan), Fujian Medical, Yunlin University of Science and Technology, DGIST, Nanjing University of Posts and Telecommunications. **Lower:** Chengdu University of Traditional Chinese Medicine, Chang'an, Southwest Petroleum, Changsha University of Science and Technology, Huaqiao, Dankook.

## Caveats

- **AI exposure is not job loss.** The Microsoft score measures how much of a job's work people already do successfully with an AI chatbot. The field-to-job mixes are judgement calls made with Claude, and so are the Korean and Hong Kong field mappings.
- **Mainland China and Macau are estimated.** Their field mix, AI exposure, hands-on work, breadth and field shares come from research output, not graduates (validation above). Research papers over-represent medicine, science and engineering and under-represent teaching-heavy fields such as education, business and the arts, and the model only partly corrects for that. Their women's share and size are unknown. Read their positions as “what kind of university”, not as precise scores.
- **Different selection.** Mainland China and Macau are research universities only (the Leiden list); Taiwan and Korea include small teaching universities. Comparisons across places mix that difference in.
- **Bachelor's graduates only.** Universities with large graduate schools (most research universities, and all eight in Hong Kong) are scored on their undergraduate mix.
- **Different field detail.** Taiwan's scores rest on detailed fields, Korea's on 121 fields and Hong Kong's on 17 categories. The broad-field check above shows how much detail moves the scores.
- **Different years and populations** for some measures: women counts graduates in Taiwan but students in Korea and Hong Kong; Korea's graduates are from a 2026 survey, Taiwan's and Hong Kong's from 2024/25.
- **Research outside Leiden is estimated.** OpenAlex counts every work it links to an institution, so its counts are scaled; 178 universities, mostly small ones in Taiwan and Korea, rely on it. OpenAlex was not used for mainland China or Macau, which are all in Leiden (`data/sources/openalex.csv` covers Taiwan, Korea and Hong Kong only).
- **Fame is a rough stand-in.** Language-edition counts reward universities with an international profile and can be inflated by machine-translated stubs.

## Rebuilding

Downloaded files are kept in `data/sources/raw/` (not committed) and read with `python3 -I`. The ministry and UGC files were downloaded through each portal's own download button (no account):

- Taiwan, data.gov.tw: graduates (dataset 9619), students (9622), foreign students (26208), students per teacher (26219) → `raw/tw_graduates/`, `raw/tw_students/`, `raw/tw_foreign/`, `raw/tw_ratio/`.
- Korea, data.go.kr: KEDI graduates by university and field 2014–2026 (15053809, zip → `part1.csv`) → `raw/kr_kedi_grads/`; university enrolment by department (15164558) → `raw/kr_enrol/`.
- Hong Kong, data.gov.hk (served from the CSDI portal): `scripts/fetch_hk.py` → `raw/hk_*/rows.json`.
- Mainland China and Macau: ROR API, one record per university (`scripts/fetch_ror.py` → `raw/ror/records.jsonl`, `data/sources/ror_cn.csv`); Leiden papers by field via `../world/scripts/research_proxy.py` (`data/sources/proxy_cn.csv`).

```
python3 -I scripts/fetch_hk.py          # Hong Kong UGC tables (data/sources/raw/hk_*/)
python3 -I scripts/add_japan.py         # Japan's 108 rows from ../japan/data/universities.csv
python3 -I scripts/fetch_rankings.py    # data/sources/{the_wur_2027_ea,arwu_2025_ea,leiden_open_2026_ea}.csv
python3 -I scripts/fetch_wikidata.py    # data/sources/wikidata.csv (by country; Hong Kong, mainland China, Macau by ROR ID)
python3 -I scripts/fetch_ror.py         # data/sources/ror_cn.csv (province, city, Chinese name)
# the mainland Chinese and Macau ROR IDs, one per line, then from ../world:
#   python3 -I scripts/research_proxy.py --apply RORS.txt ../east-asia/data/sources/proxy_cn.csv
python3 -I scripts/build_table.py       # data/universities.csv, fields.csv, ror_list.txt
python3 -I scripts/fetch_openalex.py    # data/sources/openalex.csv (keyless, 6 requests)
python3 -I scripts/build_table.py       # again, with the OpenAlex figures
python3 -I scripts/analyse.py prepare   # data/bonsai_input/
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh   # data/bonsai_output/ (see the script for setup)
python3 -I scripts/analyse.py finish    # PCA, UMAP, families, rankings; writes data.js and preview.js
```

## Data licences

Taiwan's Ministry of Education open data: Open Government Data License, version 1.0. Korea's data.go.kr files: free reuse (KEDI's graduates file, no restriction; the enrolment file, KOGL Type 1, attribution). Hong Kong's data.gov.hk: free reuse under its terms and conditions, with attribution. Microsoft Research *Working with AI* data v1.1: CC BY 4.0. CWTS Leiden Ranking Open Edition (including papers by field): CC0. OpenAlex, ROR and Wikidata: CC0. THE and ARWU: positions only. Bonsai: CC BY-NC 4.0 (de Groot, Morillo Leonardo, Pachkov & van Nimwegen).
