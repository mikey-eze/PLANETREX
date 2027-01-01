"""Standalone pilot. Run python jezero.py DIRECTORY with numpy and rasterio.
Pass --test for synthetic checks. Cached source names are mars/n/s.tif.
No catalog writes. Earth DSM is unmasked for vegetation, buildings and water.
"""
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin

URLS = {'mars': 'https://astrogeo-ard.s3-us-west-2.amazonaws.com/mars/mro/ctx/controlled/usgs/P18_007925_1987_XN_18N282W__P19_008650_1987_XI_18N282W/P18_007925_1987_XN_18N282W__P19_008650_1987_XI_18N282W_dtm.tif'}
for key, lat in [('n', 15), ('s', 16)]:
    tile = f'Copernicus_DSM_COG_10_S{lat}_00_W070_00_DEM'
    URLS[key] = f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif'


def grid(paths, lat, lon, radius, step):
    crs = f'+proj=aeqd +lat_0={lat} +lon_0={lon} {radius} +units=m +type=crs'
    size = 24000 // step
    out = np.full((size, size), np.nan)
    for path in paths:
        with rasterio.open(path) as src:
            reproject(rasterio.band(src, 1), out, dst_crs=crs,
                      dst_transform=from_origin(-12000, 12000, step, step),
                      dst_nodata=np.nan, init_dest_nodata=False,
                      resampling=Resampling.average)
    return out


def metrics(z, step, diagnostic=False):
    y, x = (np.indices(z.shape) + .5 - len(z)/2) * step
    disk = x*x + y*y <= 12000**2
    valid = disk & np.isfinite(z)
    result = {'coverage': float(valid.sum()/disk.sum())}
    if not valid.any() or (result["coverage"] < .9 and not diagnostic):
        return dict(result, rejected='below pilot threshold')
    h = z[valid]
    # Fit a local plane in every complete 3x3 neighbourhood.
    windows = np.lib.stride_tricks.sliding_window_view(np.where(valid, z, np.nan), (3, 3))
    w = windows[np.isfinite(windows).all(axis=(-2, -1))]
    if not len(w):
        return dict(result, rejected='no complete neighbourhoods')
    j, i = np.indices((3, 3)) - 1
    dx, dy = [(w*a).sum((1, 2))/6 for a in (i, j)]
    residual = w - w.mean((1, 2), keepdims=True) - dx[:, None, None]*i - dy[:, None, None]*j
    slope = np.degrees(np.arctan(np.hypot(dx, dy)/step))
    return dict(result, relief_m=float(np.ptp(h)), std_m=float(h.std()),
                robust_relief_m=float(np.percentile(h, 95)-np.percentile(h, 5)),
                slope_deg_p10_p50_p90=np.percentile(slope, [10, 50, 90]).tolist(),
                slope_mean_deg=float(slope.mean()), neighbourhoods=len(w),
                median_plane_residual_rms_m=float(np.median(np.sqrt((residual**2).mean((1, 2))))))


def run(folder):
    folder.mkdir(exist_ok=True, parents=True)
    paths, sources = {}, {}
    for key, url in URLS.items():
        path = folder / (key + '.tif')
        if not path.exists():
            tmp = path.with_suffix('.part')
            urlretrieve(url, tmp)
            tmp.replace(path)
        paths[key] = path
        sources[key] = dict(url=url, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    report = {'sources': sources, 'status': 'diagnostic only, no ranking'}
    for step in (100, 200):
        mars = grid([paths['mars']], 18.44463, 77.45088, '+R=3396190', step)
        earth = grid([paths['n'], paths['s']], -15, -69.55, '+datum=WGS84', step)
        report[str(step)] = {'jezero': metrics(mars, step), 'earth': metrics(earth, step)}
        common = np.isfinite(mars) & np.isfinite(earth)
        report[str(step)]["common_mask_diagnostic_only"] = {
            name: metrics(np.where(common, z, np.nan), step, diagnostic=True)
            for name, z in [("jezero", mars), ("earth", earth)]}
    print(json.dumps(report, indent=2, allow_nan=False))


def test():
    z = np.indices((240, 240))[1].astype(float)*10
    a = metrics(z, 100)
    assert abs(a['slope_mean_deg'] - np.degrees(np.arctan(.1))) < 1e-8
    assert a['median_plane_residual_rms_m'] < 1e-8
    assert metrics(z+1000, 100)['relief_m'] == a['relief_m']
    assert metrics(z*0, 100)['slope_mean_deg'] == 0
    z[:120] = np.nan
    assert 'rejected' in metrics(z, 100)


if __name__ == '__main__':
    if sys.argv[1] == '--test':
        test()
    else:
        run(Path(sys.argv[1]))
