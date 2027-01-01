import unittest
from caves import EARTH, MOON, nearby, ROOT, json


class Caves(unittest.TestCase):
    def test_boundary(self):
        for body in [EARTH,MOON]:
            points = []
            for distance in [11999,12001]:
                x,y,_ = body.fwd(179.99,60,90,distance)
                points.append((str(distance),y,x))
            self.assertEqual(nearby(body,60,179.99,points)['within_12km'],['11999'])

    def test_empty_source(self):
        with self.assertRaises(ValueError):
            nearby(MOON,0,0,[])

    def test_report(self):
        d = json.loads((ROOT/'caves.json').read_text())
        self.assertEqual(len(d['earth']),168)
        self.assertFalse(d['paired'])
        self.assertIsNone(d['jezero']['within_12km'])
        self.assertIsNone(d['void_depth_m'])
        self.assertEqual(d['hadley']['within_12km'],[])
        self.assertEqual(sum(bool(a['within_12km']) for a in d['earth'].values()),2)
