import unittest
from water import parse, PRECIP
from water_context import build, summarize
from water_map import disk, GEOD


class Water(unittest.TestCase):
    def test_no_fill_as_zero(self):
        d = dict(header=dict(fill_value=-999,sources=[],time_standard='LST'),
                 parameters={'SNODP':dict(units='cm'),PRECIP:dict(units='mm/day')},
                 properties=dict(parameter={'SNODP':{'202501':0,'202502':-999},PRECIP:{'202501':2.4}}))
        self.assertEqual(parse(d)['snow_depth_cm'][:2],[0,None])
        self.assertIsNone(summarize(parse(d))['estimated_precip_mm'])
        d['parameters']['SNODP']['units']='m'
        with self.assertRaises(ValueError):
            parse(d)

    def test_annual(self):
        self.assertEqual(summarize(dict(precip_mm_day=[1]*12))['estimated_precip_mm'],365)

    def test_radius(self):
        for lat in [-75,0,75]:
            for x,y in disk(lat,10).exterior.coords:
                self.assertAlmostEqual(GEOD.inv(10,lat,x,y)[2],12000,places=4)

    def test_coverage(self):
        report = build()
        self.assertEqual(len(report['earth']),168)
        self.assertFalse(report['paired'])
        self.assertIsNone(report['resource_score'])
        for rows in report['ranked_review'].values():
            for flags in rows.values():
                for _,key,labels in flags:
                    self.assertEqual(labels,report['earth'][key]['map_review'])
