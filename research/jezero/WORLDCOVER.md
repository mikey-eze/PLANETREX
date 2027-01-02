# Surface cover in the terrain pilot

All ten distinct [shortlisted sites](FULL_DEM.md) have classified samples. Each has a vegetation-group share above 83%. Terrain similarity alone cannot establish exposed ground or rover suitability.

| Window | Permanent water | Vegetation group | Built-up | Bare or sparse |
|---|---:|---:|---:|---:|
| Jezero lake flag, 60° N 10° E | 15.59% | 83.31% | 1.00% | 0.11% |
| Jezero, 45° S 170° E | 0.23% | 98.79% | 0.14% | 0.84% |
| Jezero, 30° S 150.45° E | 0.07% | 99.67% | 0.08% | 0.19% |
| Hadley, 15.45° N 89.55° W | 2.01% | 97.78% | 0.15% | 0.06% |

The lake flag is supported by 7,052 of 45,244 samples. The sample classification does not establish lake boundaries. No terrain rank is modified. The dashboard highlights vegetation, water or snow/ice when the displayed share exceeds 50%. This descriptive majority rule carries no safety implication.

## Coverage and interpretation

139 of 168 sites met the pilot's 90% classification threshold, including 129 of 157 terrain-eligible sites. The 28 Antarctic windows had no available tiles and the equatorial window at 90° W had only 45.30% classified samples. Missing percentages are null. Existing map flags remain separate. Snow/ice does not distinguish glaciers from other permanent snow or ice.

The program samples one native 2021 WorldCover cell at each 100 m grid centre in a 12 km radius local azimuthal equidistant disk. Percentages describe classified samples. Small features may be missed, and the annual map cannot establish present conditions. Rounding can hide trace classes. Raw histograms retain counts.

WorldCover codes 10, 20, 30, 40, 90, 95 and 100 form the vegetation group including crops, herbaceous wetlands, mangroves, moss and lichen. Codes 50, 60, 70 and 80 describe built-up, bare/sparse, snow/ice and permanent water. Other values are unclassified.

[ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access) © ESA WorldCover project 2021, contains modified Copernicus Sentinel data (2021), processed by ESA WorldCover consortium. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Dataset DOI](https://doi.org/10.5281/zenodo.7254221). PLANETREX sampled, grouped and summarised the classes.

## Reproduce

From research/jezero run `python -m unittest test_worldcover` to recompute the summaries from [tile counts](worldcover_tiles.json). Run `python worldcover.py` with NumPy and Rasterio for the network rebuild. Successful tiles are cached in worldcover_cache/. Use a fresh cache after changing sites or sampling geometry. Compare ETags before replacing saved results. Keep cache files local.

GET /science/v3/land-cover returns [the full snapshot](worldcover.json). GET /science/v3/site includes land_cover for the selected Earth ID. A missing snapshot leaves the terrain response usable.

From backend run `python -m pytest tests/test_v3_api.py`. With Playwright and Chromium installed, run `PYTHONPATH=. python tests/cover_browser.py`. The browser check uses the real observatory assets and V3 router with fixture discovery and mission responses. It checks a classified site, missing coverage, and switching from Hadley to Jezero on mobile and desktop.
