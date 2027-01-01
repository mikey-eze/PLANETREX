"""python water_map.py > water_map.json. Requires pyshp, shapely 2, pyproj.
Natural Earth 1:10 million generalized polygons. A missed intersection
does not establish absence. No extrapolation to ice thickness or resources.
"""
from urllib.request import urlretrieve
import hashlib
from pyproj import Geod
from shapely import STRtree, Polygon, make_valid
from shapely.geometry import shape
import shapefile
from fetch90 import sites, ROOT, json

GEOD = Geod(ellps='WGS84')


def disk(y,x):
    ring = [GEOD.fwd(x,y,a,12000)[:2] for a in range(360)]
    if any(abs(lon-x)>180 for lon,lat in ring):
        raise ValueError('Antimeridian requires split polygon')
    return Polygon(ring)


def run():
    regions = {k:disk(y,x) for k,y,x in sites()}
    results = {}
    for key,layer in [('lakes','lakes'),('ice','glaciated_areas')]:
        url = f'https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_{layer}.zip'
        path = ROOT/(key+'.zip')
        if not path.exists():
            urlretrieve(url,path)
        with shapefile.Reader(str(path)) as data:
            shapes = [shape(s.__geo_interface__) for s in data.iterShapes()]
        tree = STRtree([s if s.is_valid else make_valid(s) for s in shapes])
        results[layer] = dict(url=url,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            intersecting_shape_indices={k:sorted(map(int,tree.query(p,predicate='intersects')))
                                        for k,p in regions.items()})
    return results


if __name__ == '__main__':
    print(json.dumps(run(),indent=2))
