"""Run after fetch90.py. Requires numpy, rasterio and global-land-mask.
The approximately 1 km GLOBE mask screens ocean, not inland water.
Pilot reference summaries have their original masks. Independent Earth disks
are compared at matching grid spacing, not pixel-aligned with planetary sites.
"""
import time
from global_land_mask import globe
from rasterio.warp import transform
from fetch90 import ROOT, CACHE, tiles, sites, json, sys
from jezero import grid, metrics, np
from ranking_v2 import terms, distance, WEIGHTS, SITES


def screen(y, x, paths, step):
    z = grid(paths,y,x,'+datum=WGS84',step)
    j,i = (np.indices(z.shape)+.5-len(z)/2)*step
    crs = f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m +type=crs'
    lon,lat = transform(crs,'EPSG:4326',i.ravel(),-j.ravel())
    land = globe.is_land(np.array(lat),np.array(lon)).reshape(z.shape)
    z[~land] = np.nan
    result = metrics(z,step)
    if result.get('std_m') == 0:
        result['rejected'] = 'constant surface requires manual review'
    return result


def run():
    results = {}
    pending = sites()
    while pending:
        waiting = '--watch' in sys.argv and not (ROOT/'manifest90.json').exists()
        later = []
        for key,y,x in pending:
            paths = [CACHE/(t+'.tif') for t in tiles(y,x)]
            if not all(p.is_file() for p in paths):
                if waiting:
                    later.append((key,y,x))
                else:
                    results[key] = {'rejected':'missing source tile'}
                continue
            results[key] = {str(s): screen(y,x,paths,s) for s in (100,200)}
        pending = later
        (ROOT/'profiles90.json').write_text(json.dumps(results,allow_nan=False))
        if pending:
            time.sleep(2)
    rankings = {}
    for name,(filename,_) in SITES.items():
        source = json.loads((ROOT/filename).read_text())
        rankings[name] = {}
        for step in ('100','200'):
            ref = source[step][name]
            scores = [(distance(terms(ref,r[step]),WEIGHTS['balanced']),key)
                      for key,r in results.items() if step in r and 'rejected' not in r[step]]
            rankings[name][step] = [[key,round(score,7)] for score,key in sorted(scores)]
    (ROOT/'ranks90.json').write_text(json.dumps(rankings,allow_nan=False))


if __name__ == '__main__':
    run()
