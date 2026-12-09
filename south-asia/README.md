# How exposed to AI are universities in South and Southeast Asia?

An interactive map of 564 universities in India, Pakistan, Bangladesh, Sri Lanka, Nepal, Singapore, Malaysia, Indonesia, Thailand, Vietnam, the Philippines, Brunei and Cambodia: every one in the CWTS Leiden Ranking Open Edition 2026. Each university is placed by how much of its graduates' typical work AI can already do, how famous it is, and nine more measures of research and field mix. PCA, UMAP and a Bonsai tree then show which universities really resemble each other.

**Live: [sthsci.github.io/cooked-whatif/south-asia](https://sthsci.github.io/cooked-whatif/south-asia/)** · part of [cooked-whatif](../README.md), after the [UK](../universities/README.md), [EU](../eu/README.md), [US](../us/README.md) and [East Asia](../east-asia/README.md) editions

> **Acknowledgement.** The idea comes from the chart **“你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb**, which placed Chinese universities by fame (名气大 ↔ 谁啊?) and AI exposure (值 ↔ 凉了). The scoring follows **“How cooked is your job?” by @Ananth7e**. This edition was built with Claude (Opus 5.5) as a test. Neither author has any connection to it.

## The key caveat: field mixes are estimated

No country here publishes open graduate numbers by university **and** field of study. Every university's field mix is therefore estimated from its research output (`field_source` = `research proxy` for all 564). The same is true of everything derived from the mix: AI exposure, hands-on work, field breadth, and the STEM, health, arts and humanities, and business and law shares.

**The proxy.** It lives in `../world/scripts/research_proxy.py` and is shared with the other editions that lack graduate data.
- **Input:** a university's Leiden papers 2021–2024 in the five main fields (social sciences and humanities; biomedical and health sciences; physical sciences and engineering; life and earth sciences; mathematics and computer science).
- **From papers to fields:** a matrix fitted to universities with both graduate data and Leiden figures spreads those papers over the 11 ISCED-F broad fields.
- **Name words:** words in the university's name add their own mix.
  - Medicine and technology are fitted.
  - Education, economics and management, languages, agriculture, law and arts are set by judgement.
- **Scores:** each broad field has an AI exposure and hands-on score fitted to the graduate-based scores of the other editions.

**Validation.** The proxy was tested leaving one edition out at a time, on 946 universities in the EU, US, Canada and East Asia editions.

| | Pearson r | Rank correlation |
|---|---|---|
| AI exposure | 0.71 | 0.34 (0.68 in East Asia) |
| Hands-on work | 0.72 | |
| STEM share | 0.77 | |
| Health share | 0.82 | |
| Business and law share | 0.57 | |
| Arts and humanities share | 0.21 | |

- **What it does well:** it tells medical, technical, business and comprehensive universities apart.
- **What it does poorly:** it orders similar comprehensive universities only roughly.
- **Teaching-only departments are invisible to it,** and it pulls every comprehensive university towards the same average mix.
- **AI exposure varies little here:** SD 0.017, against about 0.024 in the editions with graduate data.
- **How the page shows this:**
  - A box under the header says so plainly, with the validation numbers.
  - Every estimated value is marked *est.* on the cards and in the table headers.
- **In the Bonsai tree,** each field-mix measure carries an extra error bar of √(1 − r²) (`PROXY_SD` in `scripts/analyse.py`).

## Official data used, and data that could not be fetched

- **Malaysia: used.**
  - **Source:** Ministry of Higher Education, *Statistik Pendidikan Tinggi 2024*, chapter 2 (`scripts/read_my_mohe.py`).
  - **Coverage:** the 20 public universities.
  - **Figures:** bachelor's, master's and PhD graduates in 2024, the women among them, and enrolment by citizenship.
  - **Field mix:** this source gives graduates by field only for all public universities together, so the proxy stays.
- **Singapore: used.**
  - **Source:** Ministry of Education via data.gov.sg (Singapore Open Data Licence): graduates and enrolment by institution and sex, 2025 (`scripts/read_sg_moe.py`).
  - **Coverage:** the five universities in Leiden. NIE is counted with NTU.
  - **Field mix:** this source has no field breakdown per university.
- **On the page:** these 25 universities get an official women's share and size, which are shown but not used in the analysis. Elsewhere those columns are empty, and universities without them are hidden when either is on an axis.
- **Blocked, so not used** (fetched with a generic user agent; no bot check was bypassed):
  - **Thailand:** <https://data.go.th/> returned “Access Denied”.
  - **Indonesia:** <https://pddikti.kemdiktisaintek.go.id/> showed a verification (bot-check) page.
  - **India:** <https://www.nirfindia.org/Rankings/2025/UniversityRanking.html> returned 403. AISHE has no open institution-level download.

## Universities

**Source.** The edition takes every university in the Leiden Ranking 2026 registry in the 13 countries (`scripts/unis.py`).

| Country | Universities |
|---|---|
| India | 258 |
| Indonesia | 143 |
| Pakistan | 58 |
| Malaysia | 31 |
| Thailand | 20 |
| Vietnam | 17 |
| Bangladesh | 16 |
| Singapore | 5 |
| Sri Lanka | 5 |
| the Philippines | 5 |
| Nepal | 4 |
| Brunei | 1 |
| Cambodia | 1 |

**Adjustments.**
- **Universitas Amikom Yogyakarta** is filed under India by Leiden. It is moved to Indonesia (`unis.COUNTRY_FIX`).

**Region groups.** Colours, shapes and the filter chips use six groups:

| Code | Countries | Universities |
|---|---|---|
| `IN` | India | 258 |
| `PK` | Pakistan | 58 |
| `SAO` | Bangladesh, Sri Lanka, Nepal | 25 |
| `SGMY` | Singapore, Malaysia, Brunei | 37 |
| `ID` | Indonesia | 143 |
| `SEO` | Thailand, Vietnam, the Philippines, Cambodia | 43 |

## Measures

**Used in the analysis (11).** AI exposure, hands-on work, field breadth, the STEM share, the health share, the arts and humanities share, and the business and law share are all estimated. The other four are measured:
- **Research output:** Leiden papers 2021–2024, fractional counting, core publications, no minimum number of papers.
- **Highly cited papers:** Leiden's share of papers in the world's top 10%.
- **Fame:** the number of Wikipedia language editions with an article on the university (Wikidata sitelinks, found by ROR).
- **Age:** years since the founding year in Wikidata.

**Gaps.** Fame is missing for 10 universities and the founding year for 7. These are filled with the median for PCA and UMAP, and get very wide error bars for Bonsai.

**Shown but not used.** Women's share and size come from official data and exist for 25 universities only.

**Rankings,** compared with the analysis but never fed into it:
- THE World University Rankings 2027: 249 universities matched.
- ARWU 2025: 28 matched.
- The Leiden Ranking: all 564 universities.

## Results in brief

**PCA.** The first three components explain 38%, 23% and 15% of the variation.
- **PCA 1** is the field mix: health and hands-on universities against arts, business and AI-exposed ones.
- **PCA 2** is STEM and research.
- **PCA 3** is fame and age.

**Region.** Region explains 40% of PCA 2, mostly through research volume and STEM, and 15% of PCA 1.

**AI exposure by region.** Median AI exposure hardly differs by region (0.228–0.235). Within each region, medical universities score lowest, and business, Islamic-studies and language universities score highest.

**Rankings.**
- **World rankings:** AI exposure is unrelated to position (ρ −0.01).
- **Leiden:** higher-placed universities are slightly less exposed (ρ −0.23), because medical universities publish heavily.

**Bonsai.** The tree has 564 leaves and 8 families. One family is 135 of Indonesia's 143 universities: low research output with more business and law.

## Reproduce

```
python3 -I scripts/unis.py                       # data/sources/rors.txt
python3 -I scripts/fetch_rankings.py             # THE, ARWU, Leiden (Asia, no publication minimum)
python3 -I scripts/fetch_wikidata.py             # by ROR
python3 -I scripts/read_my_mohe.py data/sources/raw/my_mohe/bab2_ua_2024.pdf
python3 -I scripts/read_sg_moe.py
(cd ../world && python3 -I scripts/research_proxy.py --apply ../south-asia/data/sources/rors.txt ../south-asia/data/sources/research_proxy.csv)
python3 -I scripts/build_table.py
python3 -I scripts/analyse.py prepare
BONSAI_DIR=… PYTHON=… scripts/run_bonsai.sh
python3 -I scripts/analyse.py finish             # data.js, preview.js
python3 -I scripts/make_page.py                  # index.html from ../us/index.html
```

**Downloads.** Raw downloads go under `data/sources/raw/<source>/` and are git-ignored.

**OpenAlex.**
- `data/sources/openalex_works.csv` holds works and two-year citedness for all 564 Leiden RORs. It was fetched before the shared keyless quota ran out and is for reference only.
- `data/sources/openalex.csv` is header-only, because every university here is in Leiden.

## Licences

| Source | Terms |
|---|---|
| CWTS Leiden Ranking Open Edition 2026 | CC0 |
| Wikidata | CC0 |
| OpenAlex | CC0 |
| Microsoft Research *Working with AI* v1.1 | CC BY 4.0 |
| data.gov.sg | Singapore Open Data Licence |
| Malaysia MOHE statistics | Public government publication, cited |
| THE and ARWU | Positions only, for comparison |
| Bonsai | CC BY-NC 4.0 |

Not affiliated with or endorsed by any university, ministry or ranking organisation.
