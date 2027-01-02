# Which candidates stay near the top?

All 157 eligible windows passed coverage checks on both grids using 256 Skadi tiles. Five candidates stayed in Jezero’s top ten across all four runs and six stayed in Hadley’s. One site appears in both lists.

| Target | Grid | Spearman ρ | Shared top ten | Median rank change |
|---|---|---:|---:|---:|
| Jezero | 100 m | 0.9634 | 7 | 4 |
| Jezero | 200 m | 0.9768 | 9 | 2 |
| Hadley | 100 m | 0.9523 | 8 | 5 |
| Hadley | 200 m | 0.9867 | 10 | 3 |

Hadley’s leader at 15.45° N, 89.55° W ranked first in all four runs. Jezero’s 100 m Skadi leader at 60° N, 10° E carries a lake flag. Removing the 51 flagged sites gives the same 100 m leader in both products at 45° S, 170° E. Both products favour 30° S, 150.45° E at 200 m with or without flags. Check water coverage before interpreting the 100 m result.

| Earth centre | Jezero ranks | Hadley ranks |
|---|---|---|
| 45° S, 170° E | 1 / 2 / 2 / 2 | 4 / 6 / 7 / 7 |
| 30° S, 150.45° E | 3 / 4 / 1 / 1 | — |
| 60° N, 10° E (lake flag) | 5 / 1 / 7 / 3 | — |
| 14.55° S, 49.55° W | 6 / 5 / 6 / 8 | — |
| 15.45° S, 50.45° W | 10 / 6 / 3 / 5 | — |
| 15.45° N, 89.55° W | — | 1 / 1 / 1 / 1 |
| 60° N, 150° E | — | 2 / 2 / 5 / 4 |
| 15.45° S, 70.45° W | — | 3 / 4 / 2 / 2 |
| 60° N, 149.55° E | — | 5 / 3 / 9 / 6 |
| 14.55° N, 90° W | — | 9 / 10 / 3 / 3 |

A dash means the site missed the top ten in at least one run for that target.

## Reading the results

The screening rule is membership in the top ten at both 100 and 200 m for both Copernicus GLO-90 and Mapzen Skadi. This exploratory cutoff is a shortlist for follow-up, without a physical suitability threshold. All four ranks count equally. Only terrain is scored. Rankings on the research branch and in production remain unchanged.

[Results](full_dem.json) include one row per paired Earth ID in each grid's comparisons. The four values are GLO-90 rank, Skadi rank, GLO-90 distance and Skadi distance. Lower is closer. The consistent_top_ten list gives ranks in this order.

1. GLO-90 at 100 m
2. Skadi at 100 m
3. GLO-90 at 200 m
4. Skadi at 200 m

The secondary analysis removes all nonempty map_review flags and recomputes ranks within the smaller pool. This measures sensitivity to flagged areas. Map flags are incomplete and cannot certify land cover.

## Reproduce

Run from research/jezero with Python 3.11+, NumPy and Rasterio. Run `python -m unittest test_full_dem test_cross_dem` offline to check the saved results. Run `python full_dem.py` to rebuild from elevation tiles. Reserve 7 GiB for skadi/ and keep raw tiles local. Compare the decompressed SHA-256 hashes in [the source manifest](skadi_sources.json) before interpreting any change. [Skadi profiles](skadi_profiles.json) contain the four scoring features, coverage or rejection details.

Use the [three-site study](CROSS_DEM.md) metric and 12 km radius. Hold planetary profiles constant. Require at least 90% numerical coverage on both grids and use the same Earth IDs for both products. Round distances to seven decimals before ranking. Spearman correlation uses average ranks for ties. A tie across the top-ten boundary stops the audit. Each overlap is the number of IDs common to the two products at the stated grid size.

## Limits and credits

Nearby windows can overlap. The products may share sources, and filled elevations can have high numerical coverage. Agreement is a repeatability check. Confirm surface type, source lineage and independent local elevations before interpreting these sites as physical analogues.

Earth data include Copernicus DEM GLO-90 and [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/). See [source inventory](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md) and [provider credits and licensing](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Credits include USGS, NASA SRTM, Geoscience Australia © Commonwealth of Australia 2017, Canadian data under the Open Government Licence – Canada, and ArcticDEM from DigitalGlobe imagery with NSF support (1043681, 1559691, 1542736). Individual tile contributions have not been verified.
