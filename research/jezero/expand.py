"""Two-stage terrain search inside existing paired tile footprints."""
from concurrent.futures import ProcessPoolExecutor
from math import cos, radians, asin, sqrt, sin
from pathlib import Path
import hashlib
import json
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
import cross_dem as c

ROOT = Path(__file__).resolve().parent
REFS = {'jezero':c.read('matched'), 'hadley':c.read('hadley')}


def paired():
    skadi = c.read('skadi_sources')
    for name, digest in sorted(c.read('manifest90').items()):
        fields = name.split('_')
        tag = fields[4]+fields[6]
        if tag in skadi and not digest.startswith('error'):
            yield name, digest, tag, skadi[tag]['hgt_sha256']


def files(item):
    name, digest, tag, alt = item
    return ROOT/'tiles'/(name+'.tif'), ROOT/'skadi'/(tag+'.hgt')


def centers(tag):
    lat = int(tag[1:3])*(1 if tag[0]=='N' else -1)
    lon = int(tag[4:])*(1 if tag[3]=='E' else -1)
    pad = .112/cos(radians(max(abs(lat),abs(lat+1))))
    if pad >= .5:
        return
    for y in np.linspace(lat+.112,lat+.888,8):
        for x in np.linspace(lon+pad,lon+1-pad,8):
            yield round(float(y),6), round(float(x),6)


def scan(item):
    glo, alt = files(item)
    for path,digest in zip((glo,alt),item[1::2]):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
    results = []
    with rasterio.open(glo) as src:
        for y,x in centers(item[2]):
            z = np.full((120,120),np.nan)
            reproject(rasterio.band(src,1), z, dst_transform=from_origin(-12000,12000,200,200),
                      dst_crs=f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',
                      dst_nodata=np.nan, resampling=Resampling.average)
            p = c.metrics(z,200)
            if 'rejected' in p:
                continue
            scores = [round(100*(1-c.distance(p,v['200'][t])),4) for t,v in REFS.items()]
            results.append([y,x,item[2],*scores])
    return results


if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        with (ROOT/'scan.ndjson').open('w') as out:
            for batch in pool.map(scan,paired()):
                print(json.dumps(batch),file=out,flush=True)


def km(a,b):
    y,x,u,v = map(radians, (*a[:2], *b[:2]))
    return 12742*asin(sqrt(min(1,sin((y-u)/2)**2+cos(y)*cos(u)*sin((x-v)/2)**2)))


def shortlist(rows,index,limit=100):
    chosen = []
    for row in sorted(rows,key=lambda r:-r[index]):
        if all(km(row,p)>=25 for p in chosen):
            chosen.append(row)
            if len(chosen)==limit:
                break
    return chosen


def validate(args):
    from global_land_mask import globe
    from rasterio.warp import transform
    from engineering import slope
    row,item = args
    y,x,tag = row[:3]
    crs = f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m'
    scores = {t:[] for t in REFS}
    gentle,coverage = [],[]
    for step in (100,200):
        j,i = (np.indices((24000//step,)*2)+.5-12000//step)*step
        lon,lat = transform(crs,'EPSG:4326',i.ravel(),-j.ravel())
        land = globe.is_land(np.array(lat),np.array(lon)).reshape(i.shape)
        for path in files(item):
            z = c.grid([path],y,x,'+datum=WGS84',step)
            z[~land | (i*i+j*j>12000**2)] = np.nan
            p = c.metrics(z,step)
            if 'rejected' in p:
                return None
            coverage.append(p['coverage'])
            s = slope(z,step)
            gentle.append(float((s<=5).sum()/np.isfinite(s).sum()))
            for t,v in REFS.items():
                scores[t].append(round(100*(1-c.distance(p,v[str(step)][t])),3))
    return dict(lat=y,lon=x,tile=tag,scores=scores,gentle=round(100*min(gentle),2),
                coverage=round(100*min(coverage),2))


def finalize():
    from global_land_mask import globe
    items = {item[2]:item for item in paired()}
    batches = [json.loads(line) for line in (ROOT/'scan.ndjson').read_text().splitlines()]
    if len(batches)!=len(items):
        raise ValueError('Incomplete first pass')
    rows = sum(batches,[])
    choices = {t:shortlist(rows,i+3) for i,t in enumerate(REFS)}
    unique = {tuple(row) for subset in choices.values() for row in subset}
    with ProcessPoolExecutor(4) as pool:
        checked = dict(zip(sorted(unique),pool.map(validate,[(row,items[row[2]]) for row in sorted(unique)])))
    report = dict(attempted=sum(len(list(centers(tag))) for tag in items),
                  screened=len(rows),rechecked=len(unique),targets={})
    for t,subset in choices.items():
        final=[]
        for row in subset:
            item=checked[tuple(row)]
            if item:
                final.append(dict(lat=item['lat'],lon=item['lon'],tile=item['tile'],
                                  scores=item['scores'][t],coverage=item['coverage'],gentle=item['gentle']))
        report['targets'][t]=sorted(final,key=lambda r:-min(r['scores']))
    return report


if __name__=='__main__':
    (ROOT.parents[1]/'backend/app/web/terrain_search.json').write_text(json.dumps(finalize(),separators=(',',':'))+'\n')
