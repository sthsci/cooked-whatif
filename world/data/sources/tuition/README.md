# Tuition by university

What a home (domestic) student pays a year in tuition and compulsory fees for a full-time first degree, at sticker
price, before grants, scholarships or loans, for the latest year available. One file per region, one row per
university in the world pool (`../../world.csv`), with these columns:

| Column | Meaning |
|---|---|
| `id` | the university's id in `world.csv` |
| `tuition_local` | annual tuition and compulsory fees in local currency; 0 if free; blank if no reliable figure was found |
| `currency` | ISO code |
| `year` | academic year of the figure |
| `basis` | `institution`: the university's own figure (published, or reported in official statistics); `regulated`: set by law or government for every university of its kind; `country`: a typical figure for the country and sector, used only where neither of the others exists |
| `sector` | public or private |
| `source`, `source_url` | where the figure comes from (the page or file that was read) |
| `note` | how the figure was derived (per-semester or per-credit conversions, medians over programmes, what is left out) |

`../../../scripts/tuition_world.py` merges them into `../../tuition.csv` and converts each fee to US dollars at
purchasing power for household consumption (World Bank PA.NUS.PRVT.PP, in `../ppp_worldbank_prvt.csv`; exchange rates,
for fees quoted in another currency, in `../fx_worldbank.csv`; Taiwan from the ADB's ICP 2021 results).

Each regional file was compiled from public, keyless sources by an AI agent (Claude) and checked for format and sources,
not figure by figure; the scripts named below rebuild them, where there is one.

| File | Universities with a figure | Main sources | Script |
|---|---|---|---|
| `us.csv` | 681 of 698 | IPEDS 2023/24, published in-state tuition and fees for first-time full-time undergraduates (US Department of Education) | `tuition_us_uk.py` |
| `uk.csv` | 149 of 149 | 2026/27 fee caps for home students: England and Wales £9,790 (GOV.UK, GOV.WALES); Scotland free for Scottish students (SAAS pays the fee) | `tuition_us_uk.py` |
| `eu.csv` | 656 of 766 | Eurydice student fees open data 2025/26 (most common fee for home first-cycle students); Italy: MUR/USTAT average fee per paying student 2023/24; Spain: ministry price per credit by region; Eurypedia (France, Netherlands, Hungary, Latvia); ETER fee revenue per student for a few private universities | `tuition_eu.py` |
| `ca_anz.csv` | 115 of 121 | Canada: Statistics Canada table 37-10-0121-01 (province averages), Quebec's ministry data (CCAFE), MPHEC tables for the Maritimes; Australia: 2026 legal maximum student contributions by band, weighted by each university's completions by field; New Zealand and private universities: their fee pages | `tuition_ca_anz.py` |
| `ea.csv` | 552 of 689 | Taiwan: Ministry of Education open data 2025/26; South Korea: KOSAF average tuition by university 2026 (data.go.kr); Hong Kong: the government-set fee for UGC-funded places; Macau: university fee pages; mainland China: provincial price-bureau standards for public bachelor's tuition | `tuition_ea.py` |
| `sa.csv` | 61 of 564 | IIT and NIT fee notices 2025/26; Sri Lanka UGC handbook (free); Philippines RA 10931 (free at state universities); university fee pages and decrees in Singapore, Indonesia, Malaysia, Pakistan, Thailand and Brunei | `tuition_sa.py` |
| `me.csv` | 292 of 317 | Turkey: free public study (SBB rules 2026/27) and the 2026 placement guide's list fees for foundation universities (YÖK Atlas); UNESCO GEM PEER country profiles for free public study (Iraq, Saudi Arabia, Egypt, Kuwait, UAE, Yemen); Iran: the 2026/27 entrance-exam guide; Israel: the Council for Higher Education's base tuition; private universities' fee pages | `tuition_me.py` |

| `eu_new.csv` | 133 of 166 | the rest of Europe: free state-funded places in Russia (reported by Expert, April 2026), Ukraine, Moldova and Belarus; the European Commission's country profiles for Norway and Liechtenstein; government decisions and press reports for the Western Balkans; university fee pages elsewhere | none: Claude read the page each row names |
| `af.csv` | 114 of 171 | Africa outside Egypt (which is in `me.csv`): UNESCO GEM PEER country profiles for Morocco, Ethiopia and Libya; ministry figures reported in the press for Algeria, Kenya and Cameroon; a June 2025 press survey for 25 Nigerian universities; universities' own fee books, South Africa's above all | none: Claude read the page each row names |
| `mx.csv` | 14 of 32 | Mexico: the universities' own fee pages and press reports; public ones charge little or nothing | none: Claude read the page each row names |

Known limits: in countries where the state pays for some places and the rest pay (Russia, Ukraine, Moldova and others), the
figure is the state-funded place, which is free; what a fee-paying student pays there can be several thousand dollars.
Three fees (Liechtenstein, Monaco and Eswatini) have no purchasing-power rate and are left out of the comparisons. South and Southeast Asia is thin, because fees there are mostly neither regulated nor published in one
official place; mainland China covers only the provinces whose standard was found; fees for 2026/27 are converted at
2025 price levels, which overstates them in countries with high inflation (Turkey, Iran); Taiwan's private fees are
before the government's NT$35,000 deduction (each row's note gives the net figure).
