# Regional preference finder

The [live regional catalogue](https://planetrex-explorer.onrender.com/explorer-assets/discover.html?mode=regional) adds point and window evidence to the [expanded search](EXPANSION.md). There are 95 Jezero windows and 93 Hadley windows, with 13 shared centres. Only these 175 distinct centres were enriched. No values were copied from nearby pilot sites.

## What a fit percentage means

The default gives each of eight preferences 12.5% weight and requires a mean terrain index of 40 or more. Weights are normalised by their sum. If an active criterion is missing, the site drops out. A zero weight skips that criterion. The optional minimum bare/sparse filter above zero requires classified land cover.

Only terrain compares the planets directly. The rest describe Earth field conditions. A fit of 60% does not establish a 60% physical match, a probability, site safety or prior scientific novelty.

| Criterion | Evidence and scoring |
|---|---|
| Terrain | Mean of four 100 and 200 m Copernicus and Skadi indices. The scan-only mode instead defaults to the minimum. |
| Geology | [Macrostrat](https://macrostrat.org/) point units. Sedimentary mention for Jezero, basalt for Hadley. Explicit mention scores 100, no mention scores 0, no lithology is unknown. See [map IDs and source IDs](regional_rocks.json) for original compilers. |
| Thermal | Share of 2025 months where mean Earth skin temperature was at or below 273.15 K. |
| Water | Estimated annual precipitation from monthly daily means times month lengths. Lower is preferred. |
| Wind | Arithmetic mean of 12 monthly 10 m wind speeds. Lower is preferred. This is a field condition. Lunar atmospheric wind is inapplicable and dust is unscored. |
| Surface | Bare/sparse share of classified samples from [ESA WorldCover 2021](WORLDCOVER.md) within 12 km. This cannot establish biology or habitability. |
| Caves | Any SISAL v3 or NPS Mojave inventory point within 12 km scores 100. All 175 windows score 0 here. No recorded cave does not rule out caves. Set this weight to zero to omit it. |
| Engineering | Minimum share of slopes at or below 5° across the four masked terrain runs. No ground strength or resource assessment. |

Precipitation and wind use the percentage of other measured windows with a higher value, counting ties as half. The reference pool is the complete shortlist for the chosen target before filtering. Percentiles and fit should not be compared across pools. [NASA POWER](https://power.larc.nasa.gov/) provides the [2025 monthly grid values](regional_climate.json) in K, mm/day and m/s. Nearby locations may share a grid cell. [WorldCover tile counts](regional_tiles.json) preserve per-tile ETags. Cave distances use WGS84 azimuthal equidistant projection centred on the candidate and the source inventory in [caves.json](caves.json).

## Verification

From research/jezero run `python -m unittest test_regional` for offline checks. Run `python regional.py` with the pilot geospatial dependencies to refresh. Use a clean regional_cache for changed inputs, and review new snapshots before release. From backend run `node tests/regional.test.cjs` and `python tests/region_browser.py` with Playwright Chromium installed. The CSV includes the ranked rows, unnormalised weights, per-criterion scores and terrain runs. Blank measurements are missing.
