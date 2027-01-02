import unittest
import numpy as np
from engineering import patches, slope, read


class Engineering(unittest.TestCase):
    def test_plane(self):
        z = np.indices((6,6))[1]*100*np.tan(np.radians(8))
        np.testing.assert_allclose(slope(z,100),8)
        a = patches(slope(z,100),100)
        self.assertEqual(a['5']['fraction'],0)
        self.assertEqual(a['10']['largest_km2'],.16)

    def test_diagonal_and_nodata(self):
        a = patches(np.array([[0,np.nan],[20,5]]),200)['5']
        self.assertEqual(a['patches'],2)
        self.assertEqual(a['largest_km2'],.04)
        self.assertAlmostEqual(a['fraction'],2/3,places=6)
        with self.assertRaises(ValueError):
            patches(np.array([[np.nan]]),100)

    def test_catalog(self):
        d = read('engineering')
        self.assertIsNone(d['engineering_score'])
        self.assertIsNone(d['bearing_strength_kpa'])
        self.assertEqual(len(d['earth']),168)
        for step in ('100','200'):
            valid = {k for k,v in d['earth'].items() if 'rejected' not in v[step]}
            self.assertEqual(valid,{k for k,_ in read('ranks90')['jezero'][step]})
            for k in valid:
                rows = [d['earth'][k][step][t] for t in ('5','10','15')]
                for field in ['fraction','largest_km2']:
                    vals = [r[field] for r in rows]
                    self.assertEqual(vals,sorted(vals))
                    self.assertGreaterEqual(min(vals),0)
                self.assertLessEqual(rows[-1]['fraction'],1)
