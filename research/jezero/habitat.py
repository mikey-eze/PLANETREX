"""Build 2025 environmental context and a separate published field case."""
import statistics
from green_fetch import CACHE, selected
from fetch90 import sites, ROOT, json


def green_value(raw,quality):
    if type(raw) is int and -2000<=raw<=10000 and quality==0:
        return raw/10000
    return None


def green(k,y,x):
    series = {}
    urls = []
    files = sorted(CACHE.glob(k+'_*.json'))
    if len(files)==3:
        records = [json.loads(f.read_text()) for f in files]
    else:
        records = json.loads((ROOT/'green_inputs.json').read_text())[k]
    for d in records:
        r = d['response']
        if abs(r['latitude']-y)>.001 or abs(r['longitude']-x)>.001:
            raise ValueError('Coordinate mismatch')
        urls.append(d['url'])
        for v in r['subset']:
            if v['band'] in ('250m_16_days_NDVI','250m_16_days_pixel_reliability'):
                series.setdefault(v['modis_date'],{})[v['band'].removeprefix('250m_16_days_')]=v['data'][0]
    rows = []
    for day in range(1,366,16):
        date = f'A2025{day:03}'
        a = series.get(date,{})
        q = a.get('pixel_reliability')
        rows.append([date,q,green_value(a.get('NDVI'),q)])
    good = [v for _,_,v in rows if v is not None]
    return dict(urls=urls,composites=rows,accepted=len(good),
                median_of_accepted=statistics.median(good) if good else None)


def build():
    thermal = json.loads((ROOT/'thermal.json').read_text())
    water = json.loads((ROOT/'water_context.json').read_text())['earth']
    sample = {k for k,y,x in selected()}
    profiles = {}
    for k,y,x in sites():
        temp = thermal[k]['skin_K']
        if len(temp)!=12 or None in temp:
            raise ValueError('Incomplete temperature record')
        profiles[k] = dict(lat=y,lon=x,months_mean_skin_above_freezing=sum(t>273.15 for t in temp),
            estimated_precip_mm=water[k]['estimated_precip_mm'],map_review=water[k]['map_review'],
            vegetation=green(k,y,x) if k in sample else None,
            extremophile_presence=None,organic_carbon_fraction=None)
    return dict(paired=False,habitability_score=None,earth=profiles,
        scope='Environmental context only. No conclusion about life, available liquid water or human safety.',
        field_reference=dict(site='Lake Salda, Turkey',in_catalog=False,
            evidence='Field study reports microbial formation of hydromagnesite stromatolites in alkaline lake water.',
            source='https://doi.org/10.1016/0037-0738(94)90051-5',
            relevance='Separate Jezero depositional comparison. No transfer of biological labels.',
            analog_source='https://science.nasa.gov/photojournal/lake-salda-beach/'))


if __name__=='__main__':
    print(json.dumps(build(),allow_nan=False))
