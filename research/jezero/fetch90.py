"""Fetch Copernicus GLO-90 tiles for 24 km disks. Python 3.11+."""
import json, math, hashlib, sys
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from shutil import copyfileobj

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'tiles'


def sites():
    survey = ROOT.parents[1] / 'data/terrain_survey.json'
    if survey.exists():
        d = json.loads(survey.read_text())
        return [(p['id'],p['latitude'],p['longitude']) for p in
                d['earth_terrain_profiles'] + d['refined_earth_profiles']]
    return json.loads((ROOT/'sites.json').read_text())


def tiles(lat, lon):
    dx = .111/math.cos(math.radians(lat))
    for y in range(math.floor(lat-.111),math.floor(lat+.111)+1):
        for x in range(math.floor(lon-dx),math.floor(lon+dx)+1):
            yield f"Copernicus_DSM_COG_30_{'N' if y>=0 else 'S'}{abs(y):02}_00_{'E' if x>=0 else 'W'}{abs(x):03}_00_DEM"


def fetch(t):
    path = CACHE/(t+'.tif')
    url = f'https://copernicus-dem-90m.s3.amazonaws.com/{t}/{t}.tif'
    for attempt in range(2):
        try:
            if not path.exists():
                temp = path.with_suffix('.part')
                with urlopen(url, timeout=35) as src, temp.open('wb') as out:
                    copyfileobj(src,out)
                temp.replace(path)
            with path.open('rb') as f:
                return t, hashlib.file_digest(f,'sha256').hexdigest()
        except OSError as exc:
            if attempt or getattr(exc,'code',0) in (403,404):
                return t, 'error '+str(exc)


if __name__ == '__main__':
    CACHE.mkdir(exist_ok=True)
    names = sorted({t for _,y,x in sites() for t in tiles(y,x)})
    print(len(names),flush=True)
    with ThreadPoolExecutor(12) as pool:
        manifest = dict(pool.map(fetch,names))
    (ROOT/'manifest90.json').write_text(json.dumps(manifest,indent=2))
