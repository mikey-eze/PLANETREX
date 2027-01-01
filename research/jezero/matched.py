"""Run python matched.py CACHE_DIRECTORY > matched.json with numpy and rasterio.
WorldCover 2021 v200 (ESA WorldCover consortium, CC BY 4.0).
Land classes exclude permanent water, unknown and nodata. DSM retains canopy.
"""
from jezero import URLS, grid, metrics, np, rasterio, reproject, Resampling, from_origin
from rasterio.merge import merge
from pathlib import Path
from urllib.request import urlretrieve
import json, hashlib, sys

EXTRA = {'m1': 'https://astrogeo-ard.s3-us-west-2.amazonaws.com/mars/mro/ctx/controlled/usgs/P02_001820_1984_XI_18N282W__P06_003442_1987_XI_18N282W/P02_001820_1984_XI_18N282W__P06_003442_1987_XI_18N282W_dtm.tif', 'm21': 'https://astrogeo-ard.s3-us-west-2.amazonaws.com/mars/mro/ctx/controlled/usgs/K13_058574_1983_XN_18N282W__K13_058640_1983_XN_18N282W/K13_058574_1983_XN_18N282W__K13_058640_1983_XN_18N282W_dtm.tif', 'm38': 'https://astrogeo-ard.s3-us-west-2.amazonaws.com/mars/mro/ctx/controlled/usgs/F05_037752_2008_XN_20N282W__F05_037607_2008_XN_20N282W/F05_037752_2008_XN_20N282W__F05_037607_2008_XN_20N282W_dtm.tif'}
for key, lat in [('w1',15), ('w2',18)]:
    EXTRA[key] = f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S{lat}W072_Map.tif'


def land_fraction(classes, transform, step):
    land = np.isin(classes, [10,20,30,40,50,60,70,90,95,100]).astype('float32')
    result = np.zeros((24000//step,)*2, dtype='float32')
    reproject(land, result, src_crs='EPSG:4326', src_transform=transform,
              dst_transform=from_origin(-12000,12000,step,step),
              dst_crs='+proj=aeqd +lat_0=-15 +lon_0=-69.55 +datum=WGS84 +units=m +type=crs',
              resampling=Resampling.average)
    return result


def run(folder):
    folder.mkdir(exist_ok=True, parents=True)
    files = {}
    report = {'sources':{}, 'status':'pilot only, no catalog writes'}
    for key,url in {**URLS, **EXTRA}.items():
        path = folder / (key+'.tif')
        if not path.exists():
            tmp = path.with_suffix('.part')
            urlretrieve(url,tmp)
            tmp.replace(path)
        files[key] = path
        report['sources'][key] = dict(url=url,sha256=hashlib.file_digest(path.open('rb'),'sha256').hexdigest())
    classes, transform = merge([files['w1'],files['w2']], bounds=(-69.69,-15.14,-69.41,-14.86))
    for step in (100,200):
        scenes = {k:grid([files[k]],18.44463,77.45088,'+R=3396190',step)
                  for k in ('mars','m1','m21','m38')}
        earth = grid([files['n'],files['s']],-15,-69.55,'+datum=WGS84',step)
        cover = {k:metrics(z,step)['coverage'] for k,z in scenes.items()}
        chosen = max(cover,key=cover.get)
        mars = scenes[chosen]
        land = land_fraction(classes[0],transform,step) >= .95
        earth[~land] = np.nan
        shared = np.isfinite(mars) & np.isfinite(earth)
        a,b = (metrics(np.where(shared,z,np.nan),step) for z in (mars,earth))
        report[str(step)] = dict(scene_coverage=cover,selected=chosen,
            land_coverage=metrics(earth,step)['coverage'],jezero=a,earth=b)
    return report


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2,allow_nan=False))
