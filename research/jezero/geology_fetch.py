"""Refresh additional Macrostrat point evidence without changing archived records."""
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from datetime import datetime, timezone
from fetch90 import ROOT, sites, json

BASE = 'https://macrostrat.org/api/v2/geologic_units/map'


def query(item):
    k,y,x = item
    url = f'{BASE}?lat={y}&lng={x}&response=long'
    rec = dict(url=url, retrieved=datetime.now(timezone.utc).isoformat())
    try:
        with urlopen(url, timeout=25) as response:
            units = json.load(response)['success']['data']
        if not isinstance(units,list):
            raise ValueError('Invalid map response')
        rec['units'] = [{key:u.get(key) for key in ('map_id','source_id','lith','name')} for u in units]
    except (OSError,ValueError,TypeError,KeyError) as exc:
        rec['error'] = type(exc).__name__
    return k,rec


if __name__ == '__main__':
    archive = json.loads((ROOT.parents[1]/'data/earth_science_profiles.json').read_text())
    known = {p['id'] for p in archive['profiles']}
    with ThreadPoolExecutor(5) as pool:
        records = dict(pool.map(query,[p for p in sites() if p[0] not in known]))
    (ROOT/'geology_extra.json').write_text(json.dumps(dict(
        attribution='Macrostrat and original geological map compilers, CC BY 4.0',
        records=records),indent=2))
