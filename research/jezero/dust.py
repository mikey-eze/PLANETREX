"""python dust.py. CAMS Global via Open-Meteo. See WIND.md for attribution."""
from fetch90 import ROOT, sites, json, ThreadPoolExecutor, urlopen
from datetime import datetime, timedelta
import math, statistics

CACHE = ROOT/'dust_cache'
TIMES = [(datetime(2025,1,1)+timedelta(hours=i)).isoformat(timespec='hours')+':00' for i in range(8760)]


def summarize(d):
    if d['hourly_units']['dust']!='μg/m³' or d['utc_offset_seconds']!=0 or d['hourly']['time']!=TIMES:
        raise ValueError('Unexpected units or UTC time axis')
    values = d['hourly']['dust']
    if len(values)!=8760:
        raise ValueError('Length mismatch')
    months = [[] for _ in range(12)]
    for t,v in zip(TIMES,values):
        if type(v) in (float,int) and math.isfinite(v) and v>=0:
            months[int(t[5:7])-1].append(v)
    return dict(grid=[d['latitude'],d['longitude']],hours=[len(m) for m in months],
                mean_ug_m3=[round(statistics.mean(m),4) if m else None for m in months])


def batch(group):
    lat = ','.join(str(y) for k,y,x in group)
    lon = ','.join(str(x) for k,y,x in group)
    url = f'https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}&hourly=dust&domains=cams_global&start_date=2025-01-01&end_date=2025-12-31'
    path = CACHE/(group[0][0]+'.json')
    try:
        if path.exists():
            data = json.loads(path.read_text())
        else:
            with urlopen(url,timeout=55) as f:
                data = json.load(f)
        if len(data)!=len(group):
            raise ValueError('Missing locations')
        results = {}
        for (k,y,x),d in zip(group,data):
            if abs(d['latitude']-y)>1 or abs(d['longitude']-x)>1:
                raise ValueError('Location mismatch')
            results[k] = summarize(d)
        path.write_text(json.dumps(data))
        return dict(url=url,results=results)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return dict(url=url,error=str(exc))


if __name__=='__main__':
    CACHE.mkdir(exist_ok=True)
    rows = sites()
    with ThreadPoolExecutor(3) as pool:
        report = list(pool.map(batch,[rows[i:i+8] for i in range(0,len(rows),8)]))
    (ROOT/'dust.json').write_text(json.dumps(dict(source='CAMS Global via Open-Meteo, CC BY 4.0',batches=report),allow_nan=False))
