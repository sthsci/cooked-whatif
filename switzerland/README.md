# Switzerland

12 universities in Switzerland, in the **continental Europe** region of the world pages: the
[world map](https://sthsci.github.io/cooked-whatif/world/map.html#country=Switzerland),
[the atlas](https://sthsci.github.io/cooked-whatif/world/atlas.html),
[university profiles](https://sthsci.github.io/cooked-whatif/university/) and
[your own ranking](https://sthsci.github.io/cooked-whatif/world/). They carry that region's colour and shape everywhere.

They are also on the [EU + Switzerland page](https://sthsci.github.io/cooked-whatif/eu/) itself, and since 25 December 2026 that page
builds them from **ETER**, like the EU-27: graduates by field of study instead of the research proxy below, and all twenty of its measures.
This folder keeps the research-proxy build they joined the world pages with, and the EU page still reads three things from it: each
university's name and short name, its Wikipedia sitelinks, and its THE and ARWU positions, which come from the world-wide tables.
The world pages now take the Swiss rows from the EU table, so their subject mix there is measured, not estimated.

## Why the mix of subjects is estimated

Every other edition starts from a national table of graduates by university and field, which is what the AI exposure of a
university's subject mix is built on. Switzerland publishes no such table in a form this site can use, so these universities are
placed the way mainland China's are: the mix of subjects is **estimated from research output** by
[`world/scripts/research_proxy.py`](../world/scripts/research_proxy.py), and every figure that depends on it is marked
"estimated from its research output" wherever it is shown. Women's share of graduates, size and fees are not available at all
and are left empty.

Every Swiss university is here: the ten cantonal universities and the two federal institutes of technology. The nine
universities of applied sciences (Fachhochschulen) and the universities of teacher education are not, because the Leiden
Ranking does not cover them.

## What is here

| | |
|---|---|
| `data/universities.csv` | one row per university: name, local name (German, French or Italian), canton, coordinates, founding year, ROR and Wikidata ids, papers and highly cited share from the Leiden Ranking, AI exposure and hands-on work, the estimated field mix (`f00`–`f10`), Wikipedia editions, THE and ARWU positions |
| `data/fields.csv` | the estimated share of graduates in each of the eleven ISCED-F broad fields, with that field's AI exposure |
| `data/sources/` | the Leiden rows for the country, the ROR records, the Wikidata answers, the proxy output and the two ranking tables |

## The five with the most papers

| University | Canton | Papers 2021–2024 | AI exposure | STEM share |
|---|---|---|---|---|
| ETH Zurich | Zurich | 10,512 | 0.231 | 50% |
| University of Zurich | Zurich | 10,330 | 0.222 | 24% |
| University of Bern | Bern | 7,489 | 0.220 | 25% |
| University of Geneva | Geneva | 6,117 | 0.224 | 30% |
| École Polytechnique Fédérale de Lausanne | Vaud | 6,079 | 0.230 | 73% |

## Rebuilding

```
cd world && python3 -I scripts/leiden_edition.py CH switzerland Switzerland
python3 -I scripts/build_world.py          # the world pool, which is where these universities are shown
```

## Sources

- CWTS Leiden Ranking Open Edition 2026 (CC0): papers 2021–2024, the share in the world's top 10%, and the split across
  Leiden's five main fields, which the proxy turns into a field mix.
- [ROR](https://ror.org/) (CC0): names, city, canton, founding year.
- [Wikidata](https://www.wikidata.org/) (CC0): local name, coordinates, founding year, Wikipedia editions, what kind of
  university it is.
- THE World University Rankings 2027 and ARWU 2025: positions, for comparison only.

Built with Claude (Anthropic) as a test. Nothing here is endorsed by any university.
