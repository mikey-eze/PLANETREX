# Water and ice evidence pilot

From research/jezero on Python 3.11 or newer, install the map dependencies and run:

    python -m pip install pyshp==3.2.1 shapely==2.2.0 pyproj==3.8.0
    python water.py
    python water_map.py > water_map.json
    python water_context.py > water_context.json
    python -m unittest test_water

NASA POWER monthly MERRA-2 values use January–December 2025 in array order.
SNODP is gridded snow depth in centimetres. A positive monthly mean implies
neither continuous snow cover nor an ice reserve. PRECTOTCORR includes solid
precipitation. Annual estimates sum rounded monthly rates times calendar days.
Missing months suppress annual summaries. Re-run water.py to retry failed
points. It reuses successful water_cache responses.

Natural Earth 1:10 million lakes and glaciated areas are generalized maps.
The 10m in these URLs identifies map scale, not ten-metre pixel resolution.
Shape indices are zero-based within the downloaded archives, identified by
SHA-256. Use the same archives to reproduce intersections. The script tests
a 12 km geodesic radius, counting even partial overlaps. No intersection
cannot rule out small, seasonal or unmapped features. Review flagged terrain
with finer contemporary imagery before interpreting slope or roughness.

The planetary references linked in water_context.json describe ancient water
interaction and sample chemistry. Neither supplies contemporary, regional
ice mass fractions. No water score is assigned. Ranked review rows list
original rank, candidate ID and map flags. Terrain ranks remain unchanged.
