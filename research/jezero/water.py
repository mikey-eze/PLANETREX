"""2025 NASA POWER monthly point context. Run python water.py.
Native source grids, not regional terrain measurements. Do not score.
"""
import json, math
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from fetch90 import sites, ROOT

PRECIP = 'PRECTOTCORR'
CACHE = ROOT/'water_cache'


def parse(d):
    h = d['header']
    units = d['parameters']
    if units['SNODP']['units'] != "cm" or units[PRECIP]['units'] != 'mm/day':
        raise ValueError('units')
    p = d['properties']['parameter']
    def read(key,i):
        v = p[key].get(f'2025{i:02}')
        if type(v) not in (int,float) or not math.isfinite(v) or v == h['fill_value']:
            return None
        return v if v>=0 else None
    return dict(sources=h['sources'],time=h['time_standard'],
                snow_depth_cm=[read('SNODP',i) for i in range(1,13)],
                precip_mm_day=[read(PRECIP,i) for i in range(1,13)])


def get(item):
    k,y,x = item
    url = f'https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=SNODP,PRECTOTCORR&community=AG&longitude={x}&latitude={y}&start=2025&end=2025&format=JSON'
    path = CACHE/(k+'.json')
    try:
        if path.exists():
            d = json.loads(path.read_text())
        else:
            with urlopen(url,timeout=25) as f:
                d = json.load(f)
        if any(abs(a-b)>.001 for a,b in zip(d['geometry']['coordinates'][:2],[x,y])):
            raise ValueError('coordinates')
        result = parse(d)
        path.write_text(json.dumps(d))
        return k,dict(url=url,**result)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        return k,dict(url=url,error=str(exc))


if __name__ == '__main__':
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(5) as pool:
        rows = dict(pool.map(get,sites()))
    (ROOT/'water.json').write_text(json.dumps(rows,allow_nan=False))
