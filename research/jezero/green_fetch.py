"""Fetch 2025 Terra MOD13Q1 center pixels for top five at either resolution."""
from fetch90 import ROOT, sites, json, urlopen
from urllib.request import Request
from concurrent.futures import ThreadPoolExecutor

CACHE = ROOT/'green_cache'


def selected():
    ranks = json.loads((ROOT/'ranks90.json').read_text())
    ids = {k for grids in ranks.values() for rows in grids.values() for k,_ in rows[:5]}
    return [(k,y,x) for k,y,x in sites() if k in ids]


def get(args):
    k,y,x,start,end = args
    url = f'https://modis.ornl.gov/rst/api/v1/MOD13Q1/subset?latitude={y}&longitude={x}&startDate=A2025{start:03}&endDate=A2025{end:03}&kmAboveBelow=0&kmLeftRight=0'
    path = CACHE/f'{k}_{start}.json'
    if not path.exists():
        try:
            with urlopen(Request(url,headers={'Accept':'application/json'}),timeout=50) as f:
                obj = json.load(f)
            if obj['nrows']!=1 or obj['ncols']!=1:
                raise ValueError('shape')
            path.write_text(json.dumps(dict(url=url,response=obj)))
        except (OSError,ValueError,KeyError,TypeError) as exc:
            print(k,start,str(exc),flush=True)


if __name__=='__main__':
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(get,[(*p,a,b) for p in selected() for a,b in [(1,129),(145,273),(289,353)]]))
