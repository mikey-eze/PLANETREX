"""Run after wind.py, dust.py and mars_wind.py. Does not write terrain ranks."""
from fetch90 import ROOT, sites, json


def build():
    power = json.loads((ROOT/'wind.json').read_text())
    batches = json.loads((ROOT/'dust.json').read_text())['batches']
    dust = {k:v for b in batches for k,v in b.get('results',{}).items()}
    result = {}
    for k,y,x in sites():
        p = power.get(k,{})
        d = dust.get(k,{})
        hours = sum(d.get('hours',[]))
        means = d.get('mean_ug_m3',[])
        result[k] = dict(lat=y,lon=x,valid_dust_hours=hours,
            review_zero_dust=hours==8760 and all(v==0 for v in means),
            wind_months=sum(v is not None for v in p.get('wind_10m_ms',[])),
            aerosol_months=sum(v is not None for v in p.get('aerosol_optical_depth_550nm',[])))
    return dict(paired=False,surface_particle_d50_um=None,earth=result,
        jezero=dict(context='Published vortex dust lifting. Sol 50 winds in mars_wind.json do not identify individual dust events.',
                    source='https://pmc.ncbi.nlm.nih.gov/articles/PMC9132482/'),
        hadley=dict(context='Atmospheric wind comparison inapplicable. No local grain-size estimate.',
                    source='https://www.nasa.gov/general/is-there-weather-on-the-moon-we-asked-a-nasa-scientist-episode-34/'))


if __name__=='__main__':
    print(json.dumps(build(),allow_nan=False))
