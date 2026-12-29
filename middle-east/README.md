# How exposed to AI are universities in the Middle East?

286 universities in Turkey (120), Iran (80), the Arab states of West Asia (78) and Israel (8): every one
listed in the CWTS Leiden Ranking Open Edition 2026. Each is placed by the AI exposure of its fields of study, fame,
research and field mix, then compared with PCA, UMAP and a Bonsai tree. Cyprus is on the Europe page. Egypt's
31 universities, part of this edition until 29 December 2026, are on the [Africa](../africa/) page; their rows stay in
`data/universities.csv` here, with the same ids.

**Credit.** The original idea is the chart “你的大学要凉了吗？” (“Is your university going cold?”) by **@lesliedqbb**,
and the scoring follows **@Ananth7e**'s “How cooked is your job?”. This edition was built with Claude (Opus 5.5) as a
test. Neither author is connected with it, and it is not endorsed by any university, YÖK, any government or the
ranking organisations.

## Field data: graduates in Turkey, an estimate everywhere else

| | Universities | Field mix | Women, size |
|---|---|---|---|
| Turkey | 120 | **graduates**: YÖK 2023–2024, by faculty, onto ISCED-F | YÖK |
| Iran, Israel, Arab states | 166 | **research proxy** (marked “estimated”, hollow marks) | not available |

* **Turkey.** YÖK higher-education statistics 2023–2024: table 12 (graduates by university, academic unit and sex)
  and table 17 (national bachelor's graduates by ISCED-F detailed field). Both were downloaded by hand from
  istatistik.yok.gov.tr. `scripts/tr_fields.py` maps each unit to one ISCED-F field, or to a pool of fields split in
  table 17's national proportions. These are judgement calls made with Claude.
  * Left out:
    * vocational schools (associate degrees, 225,000 graduates);
    * the open-education faculties of Anadolu, Atatürk and İstanbul (212,000 graduates).
  * That leaves 375,000 graduates of bachelor's-level units. Five units, with 182 graduates, fall back to the national mix.
  * Women's share is computed from the same table. It agrees with YÖK's 2024–25 student numbers (`yok_ogrenci_user`, cross-check only) at r 0.86.
* **Everywhere else.** No open data on graduates by university and field was found. Israel's CBS publishes degrees
  by field nationally only (Statistical Abstract 2024, table 4.82). The 2025 tables returned an error page to
  automated requests. The field mix comes from `world/scripts/research_proxy.py`:
  * the input is Leiden's 2021–2024 papers in its five main fields;
  * a fitted matrix spreads them over the 11 ISCED-F broad fields;
  * name keywords add to that.
* **How good is the proxy?** Tested leave-one-edition-out on 946 universities with real graduate data:

  | Measure | Pearson r | Rank correlation |
  |---|---|---|
  | AI exposure | 0.71 | 0.34 |
  | AI exposure, East Asia alone | 0.83 | 0.68 |
  | Hands-on share | 0.72 | |
  | STEM share | 0.77 | |
  | Health share | 0.82 | |
  | Business share | 0.57 | |
  | Arts and humanities share | 0.21 | |

  In Turkey, where both are known, it tracks graduate-based AI exposure at r 0.66 (rank correlation 0.53).
  Bonsai gets correspondingly wide error bars on these values.

## Measures

The analysis uses 10 measures:

| Group | Measures |
|---|---|
| Field mix and AI | AI exposure, hands-on share, STEM, health, arts and humanities, business and law |
| Research | papers, top-10% share |
| Other | fame, age |

* **Not analysed: women and size.** These are known for Turkey only. They are shown but not analysed, and universities without them are hidden when either is on an axis.
* **Research:** Leiden 2026 for all 286. The Social Sciences University of Ankara (18 papers) is missing from Leiden's ranking list and comes from Leiden's full table in `world/data/sources/leiden_fields_2026.csv`.
* **Fame:** Wikidata sitelinks.
* **Age:** Wikidata inception.
* **Rankings:** THE 2027 and ARWU 2025 are compared with the analysis but never used in it.

## Sources and licences

* YÖK statistics (istatistik.yok.gov.tr), official statistics; downloaded December 2026
* CWTS Leiden Ranking Open Edition 2026, CC0
* Microsoft Research *Working with AI* v1.1, CC BY 4.0
* Wikidata, CC0
* OpenAlex, CC0: works and citedness in `data/sources/openalex.csv`, kept for the World edition only
* THE and ARWU: positions only
* Bonsai: CC BY-NC 4.0

## Rebuild

Run from `middle-east/`. All Python runs with `-I`, and downloads sit in their own folders under `data/sources/raw/` (git-ignored).

```
python3 -I scripts/fetch_rankings.py --cached     # Leiden list, THE, ARWU -> data/sources/*_me.csv
python3 -I scripts/fetch_wikidata.py              # -> data/sources/wikidata.csv
python3 -I scripts/fetch_openalex.py              # optional; keyless OpenAlex
python3 -I scripts/parse_yok_m012.py              # YÖK table 12 -> data/sources/tr_yok_m012_units.csv
python3 -I scripts/run_proxy.py                   # research proxy -> data/sources/proxy_me.csv
python3 -I scripts/build_table.py                 # -> data/universities.csv, data/fields.csv
python3 -I scripts/analyse.py prepare
BONSAI_DIR=... PYTHON=... scripts/run_bonsai.sh
python3 -I scripts/analyse.py finish              # -> data/analysis.json, data.js, preview.js
python3 -I scripts/make_page.py                   # -> index.html, from ../us/index.html
```

`preview.js` sets `window.ED_ME = {n, fame, regions, pts: [[ai, fame, region, label]]}`. The region codes are:

| Code | Region |
|---|---|
| TR | Turkey |
| IR | Iran |
| IL | Israel |
| GULF | Saudi Arabia, the UAE, Qatar, Kuwait, Oman, Bahrain, Yemen |
| LEV | Iraq, Jordan, Lebanon, Syria, Palestine |

## Caveats

* Field source and country coincide: graduates exist only for Turkey. Field source explains 40% of the
  arts-and-humanities variation and about a quarter of PCA 2 and 3. Estimated mixes are smoother than real ones.
* Leiden lists research-active universities only, so this is not every university in the region.
* Turkey's mix covers bachelor's-level graduates only. Mixed faculties are split by national shares, so differences
  inside an engineering or arts-and-sciences faculty are invisible.
* The AI score measures how much of a job's tasks AI chatbots already do, not what will happen to jobs.
