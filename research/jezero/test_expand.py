import json
import unittest
from itertools import combinations
from pathlib import Path
import expand as e


class ScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((e.ROOT.parents[1]/'backend/app/web/terrain_search.json').read_bytes())

    def test_grid(self):
        points=[p for item in e.paired() for p in e.centers(item[2])]
        self.assertEqual(len(set(points)), self.data['attempted'])
        self.assertEqual(self.data['screened'],16384)

    def test_spacing(self):
        for subset in self.data['targets'].values():
            coords=[(p['lat'],p['lon']) for p in subset]
            self.assertTrue(all(e.km(a,b)>=25 for a,b in combinations(coords,2)))

    def test_order(self):
        for subset in self.data['targets'].values():
            floors=[min(p['scores']) for p in subset]
            self.assertEqual(floors,sorted(floors,reverse=True))
            for p in subset:
                self.assertTrue(90<=p['coverage']<=100)
                self.assertTrue(0<=p['gentle']<=100)
                self.assertEqual(len(p['scores']),4)
                self.assertTrue(all(0<=x<=100 for x in p['scores']))

    def test_both_leaders(self):
        from global_land_mask import globe
        from rasterio.warp import transform
        import numpy as np
        items={i[2]:i for i in e.paired()}
        for t,subset in self.data['targets'].items():
            lead=subset[0]
            paths=e.files(items[lead['tile']])
            if not all(p.exists() for p in paths):
                self.skipTest('Optional local elevation cache required')
            scores=[]
            for step in [100,200]:
                y,x=lead['lat'],lead['lon']
                for path in paths:
                    z=e.c.grid([path],y,x,'+datum=WGS84',step)
                    j,i=(np.indices(z.shape)+.5-len(z)/2)*step
                    lon,lat=transform(f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',
                                      'EPSG:4326',i.flatten(),-j.flatten())
                    z[~globe.is_land(np.array(lat),np.array(lon)).reshape(z.shape)]=np.nan
                    p=e.c.metrics(z,step)
                    q=e.REFS[t][str(step)][t]
                    ratios=[min(p[k],q[k])/max(p[k],q[k]) for k in e.c.FIELDS]
                    scores.append(round(100*np.average(ratios,weights=[1,1,2,2]),3))
            self.assertEqual(scores,lead['scores'])
