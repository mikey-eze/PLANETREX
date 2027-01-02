# PLANETREX scientific engine V3

Run from research/jezero with Python 3. The catalogue uses only the standard library.

```sh
python science_v3.py --site earth_-45_+170 --target jezero
python science_v3.py --site earth_-45_+170 --target hadley
python science_v3.py
python -m unittest test_science_v3
```

Without a site the command rebuilds science_v3.json from the adjacent snapshots. Each Earth ID links eight domains. Only terrain contributes to ranking. The 100 and 200 metre grid entries preserve the original [one-based position, distance] pairs from ranks90.json. Smaller distances indicate closer terrain matches. Missing tiles and low coverage retain explicit rejection reasons. Each grid has 157 eligible sites out of 168.

Use the site command for detailed evidence and the source_sha256 index to identify input versions. Preserve original source credits and licences, including Macrostrat and the geological map compilers. The wind and dust summary uses wind_review.json for dust quality flags. Consult dust.json for underlying batches.

| Evidence | Interpretation |
|---|---|
| Terrain | Grid-specific profile and rank. No combined score. |
| Geology | Map text mentions sedimentary material for Jezero or basalt for Hadley. Unknown composition remains possible. |
| Thermal | Earth monthly skin temperature coverage. Planetary samples have different time windows. |
| Water | Snow months can be null. Precipitation and snow cannot establish accessible water reserves. |
| Wind and dust | Review flagged zeros. Jezero Sol 50 is provisional. Atmospheric wind is inapplicable at Hadley. |
| Habitat | A vegetation record indicates data availability only. |
| Caves | Zero inventory hits within 12 km leaves cave presence unknown. |
| Engineering | Largest connected patch in the 5° slope screen, in km². See ENGINEERING.md for limitations. |

This offline pilot does not assess construction safety or biological suitability. Run the snapshot test before rebuilding to detect changed inputs.
