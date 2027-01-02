"""Sample native ESA WorldCover cells on the pilot's 100 m grid."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import hashlib, json, time
import numpy as np
import rasterio
from rasterio.warp import transform

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'worldcover_cache'
BASE = 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/'
URL = BASE + 'ESA_WorldCover_10m_2021_v200_{}_Map.tif'
Y, X = (np.indices((240,240))+.5-120)*100
DISK = X**2 + Y**2 <= 12000**2


def rows():
    return json.loads((ROOT/'science_v3.json').read_text())['earth']


def groups():
    tiles = {}
    for key, row in rows().items():
        lat, lon = row['lat'], row['lon']
        crs = f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m'
        x,y = map(np.array, transform(crs, 'EPSG:4326', X[DISK], Y[DISK]))
        a,b = np.floor(y/3).astype(int)*3, np.floor(x/3).astype(int)*3
        for n in np.unique(a):
            for e in np.unique(b):
                mask = (a==n)&(b==e)
                if not mask.any():
                    continue
                tag = f"{'N' if n>=0 else 'S'}{abs(n):02}{'E' if e>=0 else 'W'}{abs(e):03}"
                tiles.setdefault(tag, {})[key] = (x[mask], y[mask])
    return tiles


def request(tag, start, end):
    req = Request(URL.format(tag), headers={'Range':f'bytes={start}-{end}'})
    with urlopen(req, timeout=75) as res:
        if res.status != 206 or not res.headers['Content-Range'].startswith(f'bytes {start}-{end}/'):
            raise ValueError('Unexpected byte range')
        data = res.read()
        if len(data) != end-start+1:
            raise ValueError('Short response')
        return data, res.headers['ETag']


def sample(tag, points):
    # Create a sparse local COG containing only the required native blocks.
    path = CACHE/(tag+'.tmp')
    header, etag = request(tag, 0, 65535)
    path.write_bytes(header)
    try:
        with rasterio.open(path) as src:
            h,w = src.block_shapes[0]
            cells, blocks = {}, set()
            for key,(x,y) in points.items():
                r,c = map(np.array, rasterio.transform.rowcol(src.transform, x, y))
                if min(r)<0 or min(c)<0 or max(r)>=src.height or max(c)>=src.width:
                    raise ValueError('Out of tile')
                cells[key] = r,c
                blocks.update((int(i),int(j)) for i in np.unique(r//h) for j in np.unique(c//w))
            spans = []
            for i,j in blocks:
                off = int(src.get_tag_item(f'BLOCK_OFFSET_{j}_{i}', 'TIFF', bidx=1))
                size = int(src.get_tag_item(f'BLOCK_SIZE_{j}_{i}', 'TIFF', bidx=1))
                spans.append((off, off+size-1))
        lo,hi = min(spans)[0], max(spans)[1]
        data, version = request(tag, lo, hi)
        if version != etag:
            raise ValueError('Changed tile')
        with path.open('r+b') as f:
            f.seek(lo)
            f.write(data)
        with rasterio.open(path) as src:
            result = {}
            for key,(r,c) in cells.items():
                window = ((min(r),max(r)+1),(min(c),max(c)+1))
                values = src.read(1,window=window)[r-min(r),c-min(c)]
                result[key] = {str(int(k)):int(n) for k,n in zip(*np.unique(values,return_counts=True))}
        return dict(etag=etag.strip('"'), counts=result)
    finally:
        path.unlink(missing_ok=True)


def fetch(tag, points):
    cache = CACHE/(tag+'.json')
    if cache.exists():
        return json.loads(cache.read_text())
    for attempt in range(3):
        try:
            result = sample(tag, points)
            cache.write_text(json.dumps(result))
            return result
        except Exception as exc:
            if isinstance(exc, HTTPError) and exc.code in (403,404):
                return dict(error=str(exc))
            if attempt == 2:
                return dict(error=str(exc))
            time.sleep(1+attempt)


def collect():
    CACHE.mkdir(exist_ok=True)
    tiles = groups()
    print('tiles',len(tiles),flush=True)
    results = {}
    with ThreadPoolExecutor(12) as workers:
        tasks = {workers.submit(fetch,t,p):t for t,p in tiles.items()}
        for task in as_completed(tasks):
            tag = tasks[task]
            results[tag] = task.result()
            if 'error' in results[tag]:
                print(tag,results[tag],flush=True)
    return results


CATEGORIES = {'water': (80,), 'snow_ice': (70,), 'built': (50,),
              'vegetation': (10,20,30,40,90,95,100), 'bare_sparse': (60,)}


def summarize(counts, total):
    if any(n < 0 or not isinstance(n,int) for n in counts.values()) or sum(counts.values()) > total:
        raise ValueError('Invalid sample counts')
    grouped = {name:sum(counts.get(str(i),0) for i in ids) for name,ids in CATEGORIES.items()}
    valid = sum(grouped.values())
    return dict(valid=valid, samples=total, coverage_pct=round(100*valid/total, 2),
                percent={k:round(100*v/valid, 2) for k,v in grouped.items()}
                if valid >= .9*total else None)


def aggregate(results):
    from collections import Counter
    tiles = groups()
    if set(results) != set(tiles):
        raise ValueError('Unexpected tile inventory')
    counts = {k:Counter() for k in rows()}
    for tag, data in results.items():
        if 'error' in data:
            continue
        if set(data['counts']) != set(tiles[tag]):
            raise ValueError('Site mismatch '+tag)
        for key,hist in data['counts'].items():
            if sum(hist.values()) != len(tiles[tag][key][0]):
                raise ValueError('Sample mismatch '+tag)
            counts[key].update(hist)
    return {k:summarize(v,int(DISK.sum())) for k,v in counts.items()}


def save(results):
    earth = aggregate(results)
    raw = json.dumps(results,sort_keys=True,separators=(',',':'))+'\n'
    report = dict(source='ESA WorldCover 2021 v200', radius_km=12, grid_m=100,
                  url_template=URL, tile_sha256=hashlib.sha256(raw.encode()).hexdigest(),
                  earth=earth)
    (ROOT/'worldcover_tiles.json').write_bytes(raw.encode())
    (ROOT/'worldcover.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__ == '__main__':
    save(collect())
