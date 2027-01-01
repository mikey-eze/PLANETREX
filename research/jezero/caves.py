"""python caves.py > caves.json. Requires beautifulsoup4 and pyproj."""
import csv, io, hashlib, zipfile, math
from urllib.request import urlretrieve
from bs4 import BeautifulSoup
from pyproj import Geod
from fetch90 import ROOT, json, sites

SOURCES = {
    'sisal.zip':'https://www.ncei.noaa.gov/pub/data/paleo/speleothem/SISAL-v3/sisalv3_database_mysql_csv.zip',
    'pits.html':'https://lroc.im-ldi.com/atlases/pits/list',
    'mojave':'https://www.nps.gov/places/the-lava-tube-at-mojave.htm'}
EARTH = Geod(ellps='WGS84')
MOON = Geod(a=1737400,b=1737400)


def nearby(body,y,x,points):
    if not points:
        raise ValueError('Missing catalog')
    distances = []
    for label,lat,lon in points:
        if not (-90<=lat<=90 and -180<=lon<=360):
            raise ValueError(label)
        km = body.inv(x,y,lon,lat)[2]/1000
        if not math.isfinite(km):
            raise ValueError('Invalid distance')
        distances.append((km,label))
    km,label = min(distances)
    return dict(nearest_record=label,km=round(km,3),
                within_12km=[name for d,name in sorted(distances) if d<=12])


def build():
    hashes = {}
    for file,url in SOURCES.items():
        path = ROOT/file
        if not path.exists():
            urlretrieve(url,path)
        with path.open('rb') as f:
            hashes[file] = hashlib.file_digest(f,'sha256').hexdigest()
    with zipfile.ZipFile(ROOT/'sisal.zip') as z:
        data = z.read(next(n for n in z.namelist() if n.endswith('/site.csv')))
    caves = [('SISAL:'+r['site_id']+' '+r['site_name'],float(r['latitude']),float(r['longitude']))
             for r in csv.DictReader(io.StringIO(data.decode('utf-8-sig')))]
    if '35.216319, -115.751506' not in (ROOT/'mojave').read_text():
        raise ValueError('Review NPS location')
    tube = [('NPS Mojave lava tube landmark',35.216319,-115.751506)]
    rows = BeautifulSoup((ROOT/'pits.html').read_bytes(),'html.parser').select('tr')
    pits = []
    for row in rows:
        cells = [td.get_text(strip=True) for td in row.select('td')]
        if cells:
            pits.append((cells[1],float(cells[2]),float(cells[3])))
    return dict(sources=SOURCES,sha256=hashes,paired=False,void_depth_m=None,
        sisal_count=len(caves),lunar_pit_count=len(pits),
        earth={k:nearby(EARTH,y,x,caves+tube) for k,y,x in sites()},
        hadley=nearby(MOON,26.13239,3.63330,pits),
        jezero=dict(status='unassessed',within_12km=None,
            source='https://catalog.data.gov/dataset/mars-global-cave-candidate-catalog-archive-bundle-851be'),
        lunar_comparison=dict(name='Mare Tranquillitatis Pit',evidence='Radar evidence for a conduit at this pit only',
            source='https://doi.org/10.1038/s41550-024-02302-y'),
        limits='Distances to catalog points only. No hit leaves cave presence unknown. No access, stability or shelter assessment.')


if __name__=='__main__':
    print(json.dumps(build(),indent=2,allow_nan=False))
