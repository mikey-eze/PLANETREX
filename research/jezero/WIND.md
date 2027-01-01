# Dust and wind pilot

Run in research/jezero using Python 3.11+. Check service usage limits before refreshing.
The checked-in JSON files support offline review.

    python wind.py
    python dust.py
    python mars_wind.py > mars_wind.json
    python wind_review.py > wind_review.json
    python -m unittest test_wind

Earth arrays run from January through December 2025 at source grid resolution.
NASA POWER WS10M is monthly wind speed at 10 m. AOD_55 is dimensionless
column aerosol optical depth and can include material other than dust.
Fill values are null. See the source query in each record.

Dust data adapted from Copernicus Atmosphere Monitoring Service (CAMS Global)
via [Open-Meteo](https://open-meteo.com/en/docs/air-quality-api),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Hourly model output was averaged by UTC month and rounded to four decimals
in micrograms per cubic metre. Time slots need not be independent observations.
Zero monthly means can reflect product precision. The review file flags
full-year zeros. Use a fresh cache directory if coordinates change.

Jezero sample statistics use the PDS Sol 50 MEDA product linked in mars_wind.json.
The script checks the archive digest and excludes flagged missing speeds and
moving rover rows. Missing boom and uncertainty fields limit interpretation.
There is no paired surface grain-size measurement. No ranking is modified.
