"""Cross-product sensitivity for the three grid leaders. No catalogue writes."""
import gzip
import hashlib
import json
from pathlib import Path
from shutil import copyfileobj
from urllib.request import urlopen

from fetch90 import tiles
from jezero import grid, metrics

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'skadi'
FIELDS = ('robust_relief_m', 'std_m', 'slope_mean_deg', 'median_plane_residual_rms_m')
BASE = 'https://s3.amazonaws.com/elevation-tiles-prod/skadi/'


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def distance(p, q):
    def delta(k):
        a, b = p[k], q[k]
        return abs(a-b)/max(a,b) if max(a,b) else 0
    relief, std, slope, roughness = map(delta, FIELDS)
    return ((relief + std)/2 + slope + roughness)/3


def verify(profiles, ranks, refs):
    count = 0
    for target, steps in ranks.items():
        for step, pairs in steps.items():
            for key, saved in pairs:
                value = distance(profiles[key][step], refs[target][step][target])
                if round(value, 7) != saved:
                    raise ValueError((key, step, target, value, saved))
                count += 1
    return count


def download(name, sources):
    path = CACHE / (name + '.hgt')
    url = BASE + name[:3] + '/' + path.name + '.gz'
    if not path.exists():
        temp = path.with_suffix('.part')
        with urlopen(url, timeout=90) as response, gzip.GzipFile(fileobj=response) as src:
            with temp.open('wb') as dst:
                copyfileobj(src, dst)
        if temp.stat().st_size != 3601*3601*2:
            raise ValueError(name)
        temp.replace(path)
    sources[name] = dict(url=url, hgt_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return path


def build():
    profiles, ranks = read('profiles90'), read('ranks90')
    refs = dict(jezero=read('matched'), hadley=read('hadley'))
    checked = verify(profiles, ranks, refs)
    rows = read('science_v3')['earth']
    leaders = sorted({pairs[0][0] for steps in ranks.values() for pairs in steps.values()})
    sources, results = {}, {}
    CACHE.mkdir(exist_ok=True)
    for key in leaders:
        y, x = rows[key]['lat'], rows[key]['lon']
        paths = []
        for tile in tiles(y, x):
            parts = tile.split('_')
            paths.append(download(parts[4]+parts[6], sources))
        results[key] = {}
        for step in ('100', '200'):
            p = profiles[key][step]
            q = metrics(grid(paths, y, x, '+datum=WGS84', int(step)), int(step))
            if 'rejected' in q:
                raise ValueError((key, step, q))
            scores = {}
            for target in refs:
                ref = refs[target][step][target]
                scores[target] = {name: round(distance(m, ref), 7)
                                  for name, m in [('glo90', p), ('skadi', q)]}
            results[key][step] = dict(skadi=q, distances=scores)
    return dict(verified_distances=checked, sources=sources, results=results)


if __name__ == '__main__':
    (ROOT / 'cross_dem.json').write_text(json.dumps(build(), indent=2, allow_nan=False)+'\n')
