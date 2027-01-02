# Regional engineering screen

From research/jezero use Python 3.11+, numpy, scipy, rasterio and global-land-mask.
For a clean reproduction, preserve the committed manifest90.json before running
fetch90.py, which replaces it. Compare the checksums and restore the committed
manifest before running the screen. A failed download is not a terrain value.

    python engineering.py > engineering.json
    python -m unittest test_engineering

Saved tests need no downloads. The build uses profiles90.json, water_context.json,
caves.json and geology90.json. The GLO-90 grid and coarse GLOBE ocean mask
match screen90.py. Each 12 km radius Earth disk uses local plane slopes from
complete 3 by 3 neighborhoods. Both valid count and mean slope must agree with
the baseline. The denominator for each fraction is valid slope cells only.

The exploratory limits 5, 10 and 15 degrees are inclusive. Largest area is the
largest four-neighbor group of qualifying cell centers times projected cell area.
Diagonal contact alone does not join patches. A connected patch can contain
narrow passages. Coarser grids smooth features and change the plane footprint.

Surface heights may include trees, buildings, water and ice. Natural Earth
overlaps flag whole windows for review. No lake or ice polygons are subtracted.
Cave records and point basalt labels provide context only. An absent flag cannot
rule out hazards. Geometry does not establish rover access, bearing strength,
resource grade, excavation feasibility or safe landing. Production ranks are
unchanged. No engineering similarity score is assigned.
