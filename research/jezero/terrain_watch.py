"""Read-only daily terrain scan and direct paired measurements."""
from datetime import date, datetime
from zoneinfo import ZoneInfo
import json
import sys
from math import isfinite
import numpy as np
from global_land_mask import globe
from rasterio.warp import transform
import expand as e
import fetch90
import cross_dem as c

START = date(2027,1,2)
LIMIT = 8


def batch(day):
    # Deterministic permutation of 140 latitude bands x 360 longitude bands.
    used={item[2] for item in e.paired()}
    seen=0
    for i in range(50400):
        y,x=divmod((i*19001+23961)%50400,360)
        y,x=y-60,x-180
        if not globe.is_land(y+.5,x+.5):
            continue
        name=next(fetch90.tiles(y+.5,x+.5))
        tag=name.split('_')[4]+name.split('_')[6]
        if tag in used or not any(e.centers(tag)):
            continue
        if seen//LIMIT==day:
            yield name,tag
        seen+=1
        if seen//LIMIT>day:
            return


def measure(row,item,target):
    y,x,tag=row[:3]
    result=dict(lat=y,lon=x,tile=tag,target=target,runs=[])
    for step in (100,200):
        j,i=(np.indices((24000//step,)*2)+.5-12000//step)*step
        crs=f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m'
        lon,lat=transform(crs,'EPSG:4326',i.ravel(),-j.ravel())
        land=globe.is_land(np.array(lat),np.array(lon)).reshape(i.shape)
        q=e.REFS[target][str(step)][target]
        for source,path in zip(('GLO90','Skadi'),e.files(item)):
            z=c.grid([path],y,x,'+datum=WGS84',step)
            z[~land]=np.nan
            p=c.metrics(z,step)
            if 'rejected' in p:
                return None
            score=100*(1-c.distance(p,q))
            if not isfinite(score):
                return None
            result['runs'].append(dict(grid=step,source=source,index=round(score,3),
                coverage=round(p['coverage'],5),
                pairs={k:[round(d[k],4) for d in (p,q)] for k in c.FIELDS}))
    result['minimum']=min(v['index'] for v in result['runs'])
    return result


def run(day):
    fetch90.CACHE.mkdir(exist_ok=True)
    c.CACHE.mkdir(exist_ok=True)
    items,rows,failures={},[],[]
    for name,tag in batch(day):
        try:
            digest=fetch90.fetch(name)[1]
            if digest.startswith('error'):
                raise OSError(digest)
            sources={}
            c.download(tag,sources)
            item=(name,digest,tag,sources[tag]['hgt_sha256'])
            rows.extend(e.scan(item))
            items[tag]=item
        except (OSError,ValueError,EOFError) as exc:
            failures.append([tag,str(exc)[:100]])
    if not rows:
        raise RuntimeError(f'No usable tiles: {failures}')
    report=dict(batch=day,tiles=items,windows=len(rows),failures=failures,best={})
    for index,t in enumerate(e.REFS,3):
        checks=[measure(r,items[r[2]],t) for r in e.shortlist(rows,index,12)]
        report['best'][t]=max(filter(None,checks),key=lambda r:r['minimum'],default=None)
    return report


if __name__=='__main__':
    today=datetime.now(ZoneInfo('Asia/Kolkata')).date()
    day=int(sys.argv[1]) if len(sys.argv)>1 else (today-START).days
    print('PLANETREX_REPORT '+json.dumps(run(day),allow_nan=False,separators=(',',':')))
