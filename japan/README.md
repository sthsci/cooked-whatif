# Japan

108 universities and institutes in Japan, in the **East Asia** region of the world pages: the
[world map](https://sthsci.github.io/cooked-whatif/world/map.html#country=Japan),
[the atlas](https://sthsci.github.io/cooked-whatif/world/atlas.html),
[university profiles](https://sthsci.github.io/cooked-whatif/university/) and
[your own ranking](https://sthsci.github.io/cooked-whatif/world/). They carry the East Asia colour and shape everywhere.

They are also on the [East Asia page](https://sthsci.github.io/cooked-whatif/east-asia/) itself, which `../east-asia/scripts/add_japan.py`
copies them into: its Bonsai tree, its groups and its charts were rebuilt over all 797, and Japan is one of the six places in its
filter. Two of that page's thirteen measures, women students and size, are empty for these rows, as they are for most of the edition.
This folder stays the source of record for how the rows were built.

## Why the mix of subjects is estimated

Every other edition starts from a national table of graduates by university and field, which is what the AI exposure of a
university's subject mix is built on. Japan publishes no such table in a form this site can use, so these universities are
placed the way mainland China's are: the mix of subjects is **estimated from research output** by
[`world/scripts/research_proxy.py`](../world/scripts/research_proxy.py), and every figure that depends on it is marked
"estimated from its research output" wherever it is shown. Women's share of graduates, size and fees are not available at all
and are left empty.

These are the 108 institutions the Leiden Ranking covers in Japan, from the national universities through the
private ones to a few medical schools and research institutes. Japan has many more universities than this; the ones left out
publish too little for the Leiden Ranking to count them.

## What is here

| | |
|---|---|
| `data/universities.csv` | one row per university: name, local name (Japanese), prefecture, coordinates, founding year, ROR and Wikidata ids, papers and highly cited share from the Leiden Ranking, AI exposure and hands-on work, the estimated field mix (`f00`–`f10`), Wikipedia editions, THE and ARWU positions |
| `data/fields.csv` | the estimated share of graduates in each of the eleven ISCED-F broad fields, with that field's AI exposure |
| `data/sources/` | the Leiden rows for the country, the ROR records, the Wikidata answers, the proxy output and the two ranking tables |

## The five with the most papers

| University | Prefecture | Papers 2021–2024 | AI exposure | STEM share |
|---|---|---|---|---|
| The University of Tokyo | Tokyo | 17,787 | 0.226 | 47% |
| Kyoto University | Kyoto | 12,269 | 0.225 | 47% |
| The University of Osaka | Osaka | 10,312 | 0.224 | 48% |
| Tohoku University | Miyagi | 10,256 | 0.225 | 51% |
| Kyushu University | Fukuoka | 8,277 | 0.224 | 47% |

## Rebuilding

```
cd world && python3 -I scripts/leiden_edition.py JP japan Japan
python3 -I scripts/build_world.py          # the world pool, which is where these universities are shown
```

## Sources

- CWTS Leiden Ranking Open Edition 2026 (CC0): papers 2021–2024, the share in the world's top 10%, and the split across
  Leiden's five main fields, which the proxy turns into a field mix.
- [ROR](https://ror.org/) (CC0): names, city, prefecture, founding year.
- [Wikidata](https://www.wikidata.org/) (CC0): local name, coordinates, founding year, Wikipedia editions, what kind of
  university it is.
- THE World University Rankings 2027 and ARWU 2025: positions, for comparison only.

Built with Claude (Anthropic) as a test. Nothing here is endorsed by any university.
