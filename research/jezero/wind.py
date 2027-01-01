"""2025 NASA POWER monthly point context. Run python wind.py.
Native source grids, not regional terrain measurements. Do not score.
"""
import json, math
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from fetch90 import sites, ROOT

AOD = 'AOD_55'
CACHE = ROOT/'wind_cache'


def parse(d):
    h = d['header']
    units = d['parameters']
    if units['WS10M']['units'] != "m/s" or units[AOD]['units'] != 'dimensionless':
        raise ValueError('units')
    p = d['properties']['parameter']
    def read(key,i):
        v = p[key].get(f'2025{i:02}')
        if type(v) not in (int,float) or not math.isfinite(v) or v == h['fill_value']:
            return None
        return v if v>=0 else None
    return dict(sources=h['sources'],time=h['time_standard'],
                wind_10m_ms=[read('WS10M',i) for i in range(1,13)],
                aerosol_optical_depth_550nm=[read(AOD,i) for i in range(1,13)])


def get(item):
    k,y,x = item
    url = f'https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=WS10M,AOD_55&community=RE&longitude={x}&latitude={y}&start=2025&end=2025&format=JSON'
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
    (ROOT/'wind.json').write_text(json.dumps(rows,allow_nan=False))
