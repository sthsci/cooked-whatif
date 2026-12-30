# Research powerhouses

`research/index.html` sets 107 state-level research organisations (national academies, research societies, government research agencies, national and intergovernmental laboratories) against the universities of this site's editions. Both are measured on research volume and citation impact, on the same scale as the [World #1 page](../world/). Universities are read at run time from `../world/data.js`; organisations come from `orgs.js`.

The page follows the chart “你的大学要凉了吗？” (“Is your university going cold?”) by @lesliedqbb and “How cooked is your job?” by @Ananth7e, the same as the rest of the site. It was built with Claude (Opus 5.5) as a test. The organisations have no graduates, so they get no AI exposure score and are left out of the World #1 pool.

## The organisations

| Type | n |
|---|---|
| Government research agency | 61 |
| National laboratory | 19 |
| Academy of sciences | 13 |
| Intergovernmental | 8 |
| Research society | 6 |

- **United States (17):** NIH, NASA, NIST, NOAA, USGS, USDA ARS, CDC, Berkeley Lab, Argonne, Oak Ridge, Los Alamos, Livermore, Sandia, Brookhaven, PNNL, NLR (NREL), Fermilab
- **International (8):** CERN, EMBL, JRC, ESA, ESO, ECMWF, IAEA, IARC
- **China (7):** CAS, CAAS, CAMS, AMMS, CAEP, CASS, China CDC
- **Japan (7):** RIKEN, AIST, NIMS, JAEA, JAMSTEC, JAXA, NINS
- **France (6):** CNRS, INSERM, CEA, INRAE, Inria, IRD
- **India (6):** CSIR, ICMR, ICAR, DRDO, ISRO, BARC
- **South Korea (6):** KIST, IBS, KIER, KRIBB, ETRI, KAERI
- **Germany (4):** Max Planck, Helmholtz, Fraunhofer, Leibniz
- **United Kingdom (4):** MRC, STFC, NERC, Crick
- **Italy (4):** CNR, INFN, INAF, ISS
- **Taiwan (3):** Academia Sinica, ITRI, NHRI
- **Two each:** Australia (CSIRO, ANSTO), Brazil (Embrapa, Fiocruz), Canada (NRC, AAFC), Spain (CSIC, ISCIII), Netherlands (TNO, KNAW), South Africa (CSIR, SAMRC)
- **One each:** Argentina (CONICET), Austria (ÖAW), Belgium (imec), Switzerland (PSI), Czechia (Czech Academy of Sciences), Denmark (SSI), Egypt (NRC), Finland (VTT), Hungary (HUN-REN), Indonesia (BRIN), Israel (Volcani), Iran (AREEO), Mexico (Cinvestav), Norway (SINTEF), Poland (PAN), Russia (RAS), Saudi Arabia (KACST), Sweden (RISE), Singapore (A*STAR), Thailand (NSTDA), Turkey (TÜBİTAK), Ukraine (NAS Ukraine), Vietnam (VAST)

**What's included:** national or intergovernmental bodies whose main work is research, and which are funded mainly by governments.

**What's left out:**
- universities, including CAS's own universities;
- funders that do no research of their own (NSF, DFG, the ERC, UKRI as a whole);
- private foundations (Wellcome, HHMI, Institut Pasteur).

The list was chosen by hand. It is meant to cover the large and well-known bodies, not to be complete.

Each organisation has a hand-checked ROR id (`scripts/orgs.py`). Wikidata is matched through ROR and gives:
- fame (the number of Wikipedia language editions);
- founding year (P571, earliest; nine years were filled in by hand where Wikidata has none);

All but AREEO (Iran) are in Wikidata.

## Measures

All from OpenAlex (CC0), fetched keyless on 2026-12-10, for journal articles and reviews published 2021–2024. Only articles and reviews count, as in the Leiden Ranking: the Pacific Northwest National Laboratory's OpenAlex record, for one, holds about 250,000 datasets a year, which would otherwise make it the largest organisation here.

- **Papers:** counted over the organisation's whole lineage in OpenAlex, which is the organisation and every institute below it, each paper once however many of its institutes took part. An OpenAlex institution's own record covers only papers tagged with that record itself: the Max Planck Society's has about 4,000 works over 2021–2024, against 52,756 articles and reviews over its whole lineage.
- **Research volume:** papers × 0.365, the median ratio of Leiden Ranking papers (fractional counting) to lineage articles and reviews over 296 calibration universities. These are every eighth of the 2,368 Leiden-ranked universities on the World #1 page, ordered by PP(top 10%), so they cover the whole range and all eight regions. The ratio is stable across sizes (0.35 to 0.37 for universities with more than 1,000 papers).
- **Highly cited share:** OpenAlex marks each paper that is among the 10% most cited of its subfield and year. The organisation's share of such papers is put on the scale of Leiden's PP(top 10%) with a straight line fitted over the same 296 universities: `2.39 + 0.378 × OpenAlex share` (correlation 0.755; the slope stays between 0.375 and 0.42 for larger universities). OpenAlex's share runs about twice Leiden's, because it counts every co-authored paper in full and highly cited papers tend to have many co-authors. **The Leiden Ranking does not rank research organisations, so every organisation's figure is an estimate.** Universities keep Leiden's own figures where it ranks them, as on the World #1 page.
- **Fields:** shares of the 26 OpenAlex fields and 4 domains, from the primary-topic subfields of the lineage's articles and reviews.
- **Institutes:** the organisation's child institutions in OpenAlex (one level down).

## Caveats

- **Overlap:**
  - CNRS and INSERM units are mostly joint with French universities.
  - Many Max Planck, Helmholtz and Leibniz institutes sit on campuses.
  - The US national laboratories are run by universities or contractors.

  A paper counts for both the organisation and the university, so the totals cannot be added together, and the combined top-50 table double-counts by design.
- **Shape:** single laboratories (Fermilab, the Crick) are compared with networks of hundreds of institutes (CAS, CNRS, India's CSIR).
- **Collaboration:** Leiden counts a paper with authors at five institutions as a fifth for each. The ratio above is a median over universities, so organisations that publish mostly in large collaborations (CERN, INFN, Fermilab, ESO) come out larger than Leiden's fractional counting would make them.
- **OpenAlex affiliations:** how well OpenAlex links a paper to an organisation varies. It is weaker where authors give only an institute's name and not its parent organisation.

## Files

- `index.html`: the page.
- `orgs.js`: `window.ORGS` and `window.ORGS_META` (including the calibration), written by `build.py`.
- `preview.js`: `window.ED_RES`, the home page preview, written by `build.py`.
- `data/orgs.csv`: the same data as a table.
- `data/sources/wikidata.csv`: Wikidata fields by ROR.
- `data/sources/openalex_roots.json`, `openalex_ids.txt`: each organisation's OpenAlex record and id.
- `data/sources/calibration_universities.csv`: the 296 calibration universities, with their Leiden figures and OpenAlex ids.
- `data/sources/openalex_counts.csv`: articles and reviews 2021–2024, and those in the top 10%, for every organisation and calibration university, over its lineage.
- `data/sources/openalex_fields.csv`: each organisation's articles and reviews by subfield, over its lineage.
- `scripts/orgs.py`: the curated list, ROR ids, types and regions.
- `scripts/resolve.py`: ROR candidate search, used to choose the ids.
- `scripts/fetch_wikidata.py`, `scripts/fetch_openalex.py`, `scripts/fetch_openalex_counts.py`, `scripts/build.py`.

## Rebuilding

Keyless and with a generic user agent: never create an OpenAlex key. Single-record requests are free, and the rest needs about 150 of the 1,000 list requests OpenAlex allows a keyless user each day. Every fetch stops on a 429.

```bash
cd research
python3 -I scripts/fetch_wikidata.py                  # data/sources/wikidata.csv
python3 -I scripts/fetch_openalex.py roots1           # each organisation's record by ROR (107 free single-record requests)
python3 -I scripts/fetch_openalex_counts.py ids       # the calibration universities' OpenAlex ids (296 free requests)
python3 -I scripts/fetch_openalex_counts.py check     # 2 requests: a batched count equals a direct one
python3 -I scripts/fetch_openalex_counts.py counts    # about 35 requests, 50 institutions at a time
python3 -I ../world/scripts/fetch_openalex_fields.py --lineage --articles data/sources/openalex_ids.txt data/sources/openalex_fields.csv   # 107 requests
python3 -I scripts/build.py                           # data/orgs.csv, orgs.js, preview.js
```

`build.py` reads `../world/data.js` for the universities, so rebuild the World #1 data first if it changed. The page and the atlas's Research view (`../world/atlas.html#m=research`) read `orgs.js` as it is.

Data: OpenAlex (CC0), Wikidata (CC0), ROR (CC0), CWTS Leiden Ranking Open Edition 2026 (CC0, via the World #1 calibration).
