# Terrain sensitivity across two elevation products

The same candidate led each of four comparisons among the three original grid winners. Jezero still changes leaders with grid spacing. Only three sites were reprocessed, so the remaining 154 eligible sites could change the order in a full rerun.

| Reference | Grid | Leading Earth coordinates | GLO-90 distance | Mapzen Skadi distance |
|---|---|---|---:|---:|
| Jezero | 100 m | 45° S, 170° E | 0.1539 | 0.1567 |
| Jezero | 200 m | 30° S, 150.45° E | 0.1684 | 0.1752 |
| Hadley | 100 m | 15.45° N, 89.55° W | 0.1755 | 0.2342 |
| Hadley | 200 m | 15.45° N, 89.55° W | 0.1679 | 0.1724 |

Lower distances indicate closer terrain. Hadley's 100 m leader shows the largest absolute change in the twelve comparisons. Investigate local roughness and source resolution before treating the distance as stable.

## Reproduction

From research/jezero with Python 3.11+, NumPy and Rasterio, run
`python -m unittest test_cross_dem` offline, then `python cross_dem.py` to regenerate the results. Seven HGT tiles download into skadi/ on first use. Keep the cache local. Compare decompressed SHA-256 values against [the saved snapshot](cross_dem.json) before interpreting differences.

The reconstructed metric reproduces all 628 saved distances at seven decimal places. For each field use absolute difference divided by the larger value, with zero for two zeros. Average robust relief and elevation standard deviation together, then average that group with mean slope and median plane residual RMS. Planetary profiles stay fixed. Each Earth window uses the pilot's 12 km radius and average resampling. All six Skadi grids had complete numerical coverage.

Earth inputs are Copernicus DEM GLO-90 and [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) in Skadi format. See [Mapzen sources and attribution](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md). The blended product may share underlying data or processing with other products. Tile-level source independence remains unconfirmed. Complete coverage can include filled cells. This selected sample measures cross-product sensitivity only and cannot establish field accuracy or suitability.
