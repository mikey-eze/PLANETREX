"""Requery the pilot sources at shortlisted coordinates. Run from research/jezero."""
from pathlib import Path
import json, calendar, statistics, time
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import geology_fetch, geology90, wind, thermal, water

ROOT = Path(__file__).resolve().parent
WEB = ROOT.parents[1]/'backend/app/web'
CACHE = ROOT/'regional_cache'
CACHE.mkdir(exist_ok=True)
SCAN = json.loads((WEB/'terrain_search.json').read_text())
POINTS = {f"{r['lat']},{r['lon']}":r for subset in SCAN['targets'].values() for r in subset}


def cover():
    import worldcover as wc
    wc.rows = lambda: POINTS
    wc.CACHE = CACHE/'wc'
    tiles = wc.collect()
    (CACHE/'cover.json').write_text(json.dumps(wc.aggregate(tiles)))
    (CACHE/'tiles.json').write_text(json.dumps(tiles))


def collect(task):
    name,k = task
    y,x = POINTS[k]['lat'],POINTS[k]['lon']
    dest = CACHE/(name+k+'.json')
    if dest.exists():
        return
    for attempt in range(3):
        try:
            if name=='map':
                _,record = geology_fetch.query((k,y,x))
                if 'error' in record:
                    raise ValueError(record['error'])
            else:
                url = f'https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=TS,ALLSKY_SFC_SW_DWN,WS10M,AOD_55,PRECTOTCORR,SNODP&community=RE&longitude={x}&latitude={y}&start=2025&end=2025&format=JSON'
                with urlopen(url,timeout=40) as res:
                    d=json.load(res)
                if any(abs(a-b)>.001 for a,b in zip(d['geometry']['coordinates'],(x,y))):
                    raise ValueError('Coordinate mismatch')
                record=dict(url=url,**thermal.parse(d))
                record.update(wind.parse(d))
                record.update(water.parse(d))
            dest.write_text(json.dumps(record))
            return
        except Exception as exc:
            if attempt==2:
                print(name,k,exc,flush=True)
            time.sleep(2**attempt)


def points(name):
    with ThreadPoolExecutor(4) as workers:
        list(workers.map(collect,[(name,k) for k in POINTS]))


def inventory():
    from urllib.request import urlretrieve
    from rasterio.warp import transform
    import zipfile, csv, io, hashlib, math
    known=json.loads((ROOT/'caves.json').read_text())
    path=ROOT/'sisal.zip'
    if not path.exists():
        urlretrieve(known['sources']['sisal.zip'],path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=known['sha256']['sisal.zip']:
        raise ValueError('SISAL archive changed')
    with zipfile.ZipFile(path) as archive:
        raw=archive.read(next(n for n in archive.namelist() if n.endswith('/site.csv')))
    records=[(float(r['longitude']),float(r['latitude'])) for r in
             csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))]
    if len(records)!=known['sisal_count']:
        raise ValueError('Inventory incomplete')
    records.append((-115.751506,35.216319))
    result={}
    for k,p in POINTS.items():
        crs=f"+proj=aeqd +lat_0={p['lat']} +lon_0={p['lon']} +datum=WGS84 +units=m"
        xx,yy=transform('EPSG:4326',crs,*zip(*records))
        distances=[math.hypot(x,y) for x,y in zip(xx,yy)]
        result[k]=dict(caves=sum(d<=12000 for d in distances),nearest=round(min(distances)/1000,2))
    return result


def climate(data):
    def months(key):
        a=data.get(key,[])
        return len(a)==12 and all(isinstance(x,(int,float)) for x in a)
    return dict(cold=sum(x<=273.15 for x in data['skin_K']) if months('skin_K') else None,
        rain=round(sum(calendar.monthrange(2025,i)[1]*v for i,v in enumerate(data['precip_mm_day'],1)),2)
            if months('precip_mm_day') else None,
        wind=round(statistics.mean(data['wind_10m_ms']),3) if months('wind_10m_ms') else None)


def build():
    caves=inventory()
    cover_data=json.loads((CACHE/'cover.json').read_text())
    output={}
    observations={}
    for k in POINTS:
        def read(prefix):
            path=CACHE/(prefix+k+'.json')
            return json.loads(path.read_text()) if path.exists() else {}
        power,geo=read('power'),read('map')
        if not power or not geo:
            raise ValueError('Missing response for '+k)
        observations[k]=dict(temperature=power['skin_K'],rain=power['precip_mm_day'],
                             wind=power['wind_10m_ms'],
                             units=[{f:u[f] for f in ('map_id','source_id','lith')} for u in geo['units']])
        labels={t:geology90.evidence(geo,rule[2])[0] for t,rule in geology90.RULES.items()}
        output[k]=dict(**climate(power), **caves[k], geology=labels,
                       surface=cover_data[k]['percent'],classified=cover_data[k]['coverage_pct'])
    for name,records in [('regional_climate',{k:{f:v[f] for f in ('temperature','rain','wind')}
                                           for k,v in observations.items()}),
                         ('regional_rocks',{k:v['units'] for k,v in observations.items()}),
                         ('regional_tiles',json.loads((CACHE/'tiles.json').read_text()))]:
        (ROOT/(name+'.json')).write_text(json.dumps(records,separators=(',',':'),allow_nan=False)+'\n')
    return output


if __name__=='__main__':
    with ThreadPoolExecutor(3) as executor:
        tasks=[executor.submit(cover),executor.submit(points,'power'),executor.submit(points,'map')]
        for task in tasks:
            task.result()
    (WEB/'regional.json').write_text(json.dumps(build(),separators=(',',':'),allow_nan=False)+'\n')
