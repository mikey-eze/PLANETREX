"""Run python benchmark90.py > benchmark90.json. Exploratory retrieval check.
Salda is a compositional/process analog. Mauna Ulu is a volcanic proxy
selected for this experiment. Neither is a verified 24 km terrain match.
Offsets are unlabeled local comparisons. Inland water remains in GLO-90.
"""
from concurrent.futures import ThreadPoolExecutor
from fetch90 import CACHE, ROOT, fetch, tiles, json, sites, math
from ranking_v2 import SITES, WEIGHTS, terms, distance

CASES = {
    'jezero': ('Lake Salda', 37+33/60+9/3600,29+40/60+53/3600,
               'https://iugs-geoheritage.org/geoheritage_sites/mars-analog-of-lake-salda/'),
    'hadley': ('Mauna Ulu',19.3678716,-155.2024267,
               'https://files.hawaii.gov/dbedt/op/gis/bgn/Binder-20210504.pdf#page=95')
}


def points(y,x):
    dx = .3/math.cos(math.radians(y))
    return dict(center=(y,x),north=(y+.3,x),south=(y-.3,x),
                west=(y,x-dx),east=(y,x+dx))


def run():
    CACHE.mkdir(exist_ok=True)
    names = sorted({t for _,y,x,_ in CASES.values() for lat,lon in points(y,x).values()
                    for t in tiles(lat,lon)})
    with ThreadPoolExecutor(6) as pool:
        manifest = dict(pool.map(fetch,names))
    from screen90 import screen
    result = {'tiles':manifest,'method':'Independent insertion into 157 eligible sites, lower distance first. No fitting.'}
    catalog = json.loads((ROOT/'profiles90.json').read_text())
    for site,(name,y,x,url) in CASES.items():
        reference = json.loads((ROOT/SITES[site][0]).read_text())
        rows = {}
        result[site] = dict(name=name,source=url,points=rows)
        for k,(lat,lon) in points(y,x).items():
            row = rows[k] = dict(lat=lat,lon=lon)
            paths = [CACHE/(t+'.tif') for t in tiles(lat,lon)]
            if not all(p.exists() for p in paths):
                row['rejected'] = 'missing tile'
                continue
            for step in ('100','200'):
                m = screen(lat,lon,paths,int(step))
                row[step] = m
                if 'rejected' in m:
                    continue
                ref = reference[step][site]
                pool_terms = [terms(ref,c[step]) for c in catalog.values()
                              if step in c and 'rejected' not in c[step]]
                m['n_with_probe'] = len(pool_terms)+1
                m['scores'] = {}
                for label,w in WEIGHTS.items():
                    d = distance(terms(ref,m),w)
                    rank = 1+sum(distance(t,w)<d for t in pool_terms)
                    m['scores'][label] = dict(rank=rank,distance=d)
    return result


if __name__ == '__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
