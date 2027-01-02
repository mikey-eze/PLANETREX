# Regional terrain search

The expanded search uses only the 256 paired one-degree elevation tiles already collected for the pilot. It refines existing regions. It cannot estimate global rarity or establish that an analogue has never been studied.

| Reference | Leading centre | GLO-90 100 m | Skadi 100 m | GLO-90 200 m | Skadi 200 m |
|---|---|---:|---:|---:|---:|
| Jezero | 45.222857° S, 170.161230° E | 89.996 | 91.670 | 92.496 | 92.604 |
| Hadley | 30.112000° S, 69.447238° W | 93.539 | 91.757 | 91.360 | 90.949 |

## Selection

1. Check local tile hashes against manifest90.json and skadi_sources.json. Place an 8 by 8 grid inside each tile with margins for 12 km radius disks. All 16,384 windows met the first pass coverage threshold. Many overlap.
2. Screen on Copernicus GLO-90 at 200 m. Within each target, greedily take the first 100 by descending terrain index with centres at least 25 km apart. This leaves 187 distinct centres across the two lists.
3. Apply the global-land-mask coastline mask and repeat at 100 and 200 m with both Copernicus and Skadi. Require 90% numerical coverage in every disk. Of each 100, 95 Jezero and 93 Hadley windows passed. Discard failures without backfilling.
4. Compute 100 times one minus the [pilot distance](CROSS_DEM.md) for each run. Rank by the minimum index, with an optional mean sort. Gentle area is the smallest share at or below 5° across the four slope grids. Filter thresholds use stored precision.

Selection favours GLO-90. Lower-ranked initial windows were not retested. This is a sensitivity check, not independent field validation. The mask can miss lakes and small water features. Ice, vegetation and buildings can affect surface models. Climate, geology and other point data from neighbouring sites are deliberately excluded. The 157-site preference finder remains separate.

## Reproduction

From research/jezero with Python 3.11+, NumPy, Rasterio, SciPy and global-land-mask, populate tiles/ and skadi/ using the [original survey](fetch90.py) and [replication](full_dem.py) caches. Run `python expand.py` to regenerate the first-pass local scan.ndjson and [browser shortlist](../../backend/app/web/terrain_search.json). Run `python -m unittest test_expand` to check spacing, ordering and coverage. With cached tiles the tests also recompute both leading indices using weighted min/max ratios. Keep caches and scan.ndjson local.

Sources include Copernicus DEM GLO-90 and Mapzen Terrain Tiles. See [credits and limits](FULL_DEM.md) and [Mapzen provider attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
