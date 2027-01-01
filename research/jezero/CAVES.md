# Subsurface catalog screening

Run with Python 3.11+, beautifulsoup4 and pyproj from research/jezero.

    python caves.py > caves.json
    python -m unittest test_caves

Uses SISALv3 site.csv (Kaushal et al., https://doi.org/10.5194/essd-16-1933-2024)
via NOAA, one NPS Mojave lava tube landmark and the LROC Pits Atlas.
Source links and archive hashes are in the output. Review the hashes on refresh.
The Earth inventory is biased toward sites studied for cave deposits.
The NPS location is a landmark, not a survey of underground passages.
A global terrestrial lava tube inventory was unavailable.

Distances are from catalog window centers to reported points in km on WGS84
or a lunar sphere of radius 1737.4 km. The inclusive 12 km threshold is applied
before rounding. Source coordinates may be rounded. A nearby record conveys no
evidence of connected passages, depth, rock strength, or usable shelter.

The USGS Mars candidate archive could not be downloaded. Jezero remains null.
Hadley has no atlas pit in the window. The radar reference concerns a different
lunar region. No results are used for ranking.
