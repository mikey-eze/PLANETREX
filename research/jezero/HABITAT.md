# Earth environmental context

From research/jezero with Python 3.11+, run the following commands. Keep
green_cache for reruns. A fresh fetch requires the ORNL DAAC API.

    python green_fetch.py
    python save_green.py
    python habitat.py > habitat.json
    python -m unittest test_habitat

The 168 sites inherit monthly 2025 NASA POWER skin temperatures from thermal.json
and estimated precipitation and map warnings from water_context.json. Counting
monthly means above 273.15 K does not measure frost-free days, liquid water,
or subsurface temperature. Annual precipitation includes snow.

The satellite subset is the union of the top five candidates in each of
four ranks90.json lists (two bodies, two resolutions). It is selection-biased.
For each center, the ORNL DAAC MOD13Q1 Terra 250 m product supplies a single
pixel per 16-day composite. A pixel cannot describe a 24 km terrain window.
Each triple is [composite start, pixel reliability, scaled NDVI]. Only flag 0
and raw NDVI from -2000 through 10000 pass. Null is unknown. The median
summarizes only accepted composites. Seasonal gaps can bias it. No site
is penalized for cloud or snow, and results leave the terrain rankings intact.

Dataset descriptions:
- https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1/
- https://modis.ornl.gov/data/modis_webservice.html
- https://power.larc.nasa.gov/

## Field evidence and limits

Lake Salda has published evidence of microbial carbonate deposition
(https://doi.org/10.1016/0037-0738(94)90051-5). It serves as a separate
depositional reference for Jezero, not a biological label for Mars.
In the Atacama, NASA reports strong limits on growth in the driest sampled
surface soils (https://astrobiology.nasa.gov/news/the-dry-limit-of-life-in-the-atacama/).
Neither reference is extrapolated to nearby catalog coordinates.

Satellite greenness does not measure microbial activity. The pilot has no
verified site-specific extremophile records or paired organic carbon samples.
No habitability percentage, biological absence, or crew safety is inferred.
For offline reproduction, skip the first two commands and use the saved two-band green_inputs.json without a local cache.
