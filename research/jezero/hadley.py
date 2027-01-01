"""python hadley.py CACHE_DIR > hadley.json (Python 3.11+, rasterio, numpy).
SLDEM2015 (Barker et al. 2016), Copernicus DEM GLO-30, ESA WorldCover
2021 v200 (CC BY 4.0). Diagnostic comparison only. DSM includes canopy.
"""
import sys, json, hashlib
from urllib.request import Request, urlopen
from pathlib import Path
from shutil import copyfileobj

from jezero import np, grid, metrics, from_origin, reproject, Resampling
from rasterio.merge import merge

BASE = 'https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/SLDEM2015_512_00N_30N_000_045_FLOAT'
SPAN = f'bytes={1980*92160+1860*4}-{1980*92160+1870*4-1}'


def run(folder):
    folder.mkdir(parents=True, exist_ok=True)
    report = {'sources': {}, 'status':'diagnostic only', 'lunar_range':SPAN}

    def fetch(name, url, headers=None):
        p = folder / name
        if not p.exists():
            temp = p.with_suffix('.partial')
            with urlopen(Request(url, headers=headers or {}), timeout=120) as src, temp.open('wb') as dest:
                if headers and src.status != 206:
                    raise ValueError('Expected partial lunar tile')
                copyfileobj(src, dest)
            temp.replace(p)
        with p.open('rb') as f:
            report['sources'][name] = [url, hashlib.file_digest(f,'sha256').hexdigest()]
        return p

    label = fetch('float.lbl', BASE+'.LBL').read_text()
    if 'KILOMETER' not in label or 'PC_REAL' not in label:
        raise ValueError('Unexpected lunar encoding')
    import rasterio
    sample = fetch('sample', BASE+'.IMG', {'Range':SPAN})
    jp2 = fetch('moon.jp2', BASE.replace('FLOAT_IMG','JP2').removesuffix('_FLOAT')+'.JP2')
    with rasterio.open(jp2) as src:
        if src.shape != (15360,23040):
            raise ValueError('Unexpected SLDEM dimensions')
        moon = src.read(1,window=((1700,2260),(1550,2170))).astype(float)*0.5
    np.testing.assert_allclose(moon[280,310:320],np.fromfile(sample,'<f4')*1000,atol=.26)
    if not np.isfinite(moon).all() or np.abs(moon).max()>15000:
        raise ValueError('Invalid lunar values')
    dem, masks = [], []
    for lat in (30,31):
        for lon in (70,71):
            t = f'Copernicus_DSM_COG_10_S{lat}_00_W{lon:03d}_00_DEM'
            dem.append(fetch(t+'.tif',f'https://copernicus-dem-30m.s3.amazonaws.com/{t}/{t}.tif'))
    for lat in (30,33):
        t = f'ESA_WorldCover_10m_2021_v200_S{lat}W072_Map.tif'
        masks.append(fetch(t,'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/'+t))
    classes, tr = merge(masks,bounds=(-70.15,-30.15,-69.85,-29.85))
    land = np.isin(classes[0],[10,20,30,40,50,60,70,90,95,100]).astype('float32')
    for step in (100,200):
        earth = grid(dem,-30,-70,'+datum=WGS84',step)
        def project(a, transform, crs, target):
            out = np.full_like(earth,np.nan)
            reproject(a,out,src_transform=transform,src_crs=crs,
                      dst_transform=from_origin(-12000,12000,step,step),
                      dst_crs='+proj=aeqd '+target+' +units=m +type=crs',
                      dst_nodata=np.nan,resampling=Resampling.average)
            return out
        lunar = project(moon,from_origin(1550/512,30-1700/512,1/512,1/512),
                        '+proj=longlat +R=1737400 +type=crs',
                        '+lat_0=26.13239 +lon_0=3.63330 +R=1737400')
        fraction = project(land,tr,'EPSG:4326','+lat_0=-30 +lon_0=-70 +datum=WGS84')
        mask = (fraction>=.95) & np.isfinite(earth) & np.isfinite(lunar)
        report[str(step)] = {key:metrics(np.where(mask,z,np.nan),step)
                             for key,z in [('hadley',lunar),('earth',earth)]}
    return report


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2,allow_nan=False))
