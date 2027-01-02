"""Build a small browser index from existing snapshots only."""
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / (name+'.json')).read_text())


def build():
    rows = read('science_v3')['earth']
    targets = read('full_dem')['targets']
    cover = read('worldcover')['earth']
    rain = read('water_context')['earth']
    winds = read('wind')
    habitat = read('habitat')['earth']
    engineering = read('engineering')['earth']
    result = []
    for key, row in rows.items():
        if 'coverage' not in row['terrain']['100']:
            continue
        wind = winds[key]['wind_10m_ms']
        warm = habitat[key]['months_mean_skin_above_freezing']
        result.append(dict(id=key, lat=row['lat'], lon=row['lon'],
            terrain={t:round(100*(1-mean(d for grid in v['grids'].values()
                                      for d in grid['comparisons'][key][2:])), 3)
                     for t,v in targets.items()},
            geology=row['geology'], cold=12-warm if warm is not None and row['thermal_skin_months']==12 else None,
            rain=rain[key]['estimated_precip_mm'],
            wind=round(mean(wind),3) if len(wind)==12 and None not in wind else None,
            surface=cover[key]['percent'], caves=row['cave_inventory_hits'],
            gentle=round(100*min(engineering[key][s]['5']['fraction'] for s in ['100','200']),3),
            flags=row['map_review']))
    return result


if __name__ == '__main__':
    path = ROOT.parents[1]/'backend/app/web/discovery.json'
    path.write_text(json.dumps(build(),allow_nan=False,separators=(',',':'))+'\n')
