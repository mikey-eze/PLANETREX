import unittest
from habitat import green_value, ROOT, json
from green_fetch import selected


class Habitat(unittest.TestCase):
    def test_filter(self):
        self.assertEqual(green_value(5000,0),.5)
        self.assertEqual(green_value(0,0),0)
        self.assertEqual(green_value(-2000,0),-.2)
        for q in (-1,1,2,3,None):
            self.assertIsNone(green_value(7000,q))
        for v in (-3000,10001,None):
            self.assertIsNone(green_value(v,0))

    def test_catalog(self):
        d = json.loads((ROOT/'habitat.json').read_text())
        self.assertFalse(d['paired'])
        self.assertIsNone(d['habitability_score'])
        self.assertEqual(len(d['earth']),168)
        ids = {k for k,y,x in selected()}
        for k,row in d['earth'].items():
            self.assertIsNone(row['extremophile_presence'])
            self.assertIsNone(row['organic_carbon_fraction'])
            self.assertIn(row['months_mean_skin_above_freezing'],range(13))
            v = row['vegetation']
            if k not in ids:
                self.assertIsNone(v)
                continue
            self.assertEqual(len(v['composites']),23)
            self.assertEqual(len(v['urls']),3)
            self.assertEqual(v['accepted'],sum(x is not None for _,_,x in v['composites']))
            self.assertTrue(all(x is None or (q==0 and -.2<=x<=1) for _,q,x in v['composites']))
