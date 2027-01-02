"""Exploratory terrain geometry only. See ENGINEERING.md."""
import hashlib
import numpy as np
from scipy.ndimage import label
from fetch90 import ROOT, CACHE, sites, tiles, json
from jezero import grid


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def slope(z, step):
    w = np.lib.stride_tricks.sliding_window_view(z,(3,3))
    dy,dx = np.indices((3,3))-1
    gradients = [(w*a).sum(axis=(-2,-1))/(6*step) for a in (dx,dy)]
    return np.degrees(np.arctan(np.hypot(*gradients)))


def patches(s, step):
    valid = np.isfinite(s)
    if not valid.any():
        raise ValueError('Empty slope grid')
    result = {}
    for limit in (5,10,15):
        cells = valid & (s<=limit)
        groups,count = label(cells)
        largest = int(np.bincount(groups.ravel())[1:].max(initial=0))
        result[str(limit)] = dict(fraction=round(float(cells.sum()/valid.sum()),6),
            largest_km2=largest*step**2/1e6, patches=count)
    return result


def measure(y,x,step,p):
    from global_land_mask import globe
    from rasterio.warp import transform
    z = grid([CACHE/(t+'.tif') for t in tiles(y,x)],y,x,'+datum=WGS84',step)
    j,i = (np.indices(z.shape)+.5-len(z)/2)*step
    crs = f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m +type=crs'
    lon,lat = transform(crs,'EPSG:4326',i.ravel(),-j.ravel())
    land = globe.is_land(np.array(lat),np.array(lon)).reshape(z.shape)
    z[~land | (i*i+j*j>12000**2)] = np.nan
    s = slope(z,step)
    if np.isfinite(s).sum()!=p['neighbourhoods'] or abs(np.nanmean(s)-p['slope_mean_deg'])>1e-6:
        raise ValueError(f'Baseline mismatch at {y},{x} step {step}')
    return patches(s,step)


def build():
    terrain = read('profiles90')
    water = read('water_context')['earth']
    caves = read('caves')['earth']
    geology = read('geology90')
    manifest = read('manifest90')
    checked = set()
    rows = {}
    for k,y,x in sites():
        p = terrain[k]
        row = rows[k] = dict(map_review=water[k]['map_review'],cave_records=caves[k]['within_12km'],
                            basalt_label=geology['hadley']['labels'][k][0])
        for step in ('100','200'):
            if 'rejected' in p or 'rejected' in p[step]:
                row[step] = dict(rejected=p.get('rejected') or p[step]['rejected'])
                continue
            for t in set(tiles(y,x))-checked:
                with (CACHE/(t+'.tif')).open('rb') as f:
                    if hashlib.file_digest(f,'sha256').hexdigest()!=manifest[t]:
                        raise ValueError(t)
                checked.add(t)
            row[step] = measure(y,x,int(step),p[step])
    return dict(region_radius_km=12,checked_tiles=len(checked),earth=rows,
                scope='Exploratory geometry only. No route or construction clearance.',
                bearing_strength_kpa=None,rock_abundance_fraction=None,
                resource_grade=None,engineering_score=None)


if __name__=='__main__':
    print(json.dumps(build(),allow_nan=False,separators=(',',':')))
