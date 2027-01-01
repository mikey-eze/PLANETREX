"""Run python -m unittest test_screen90 after generating the batch."""
import unittest
import json
from fetch90 import ROOT, sites, tiles
from ranking_v2 import SITES, WEIGHTS, terms, distance


class Screening(unittest.TestCase):
    def test_inventory(self):
        rows = sites()
        self.assertEqual(len(rows),168)
        self.assertEqual(len(set(k for k,y,x in rows)),168)
        self.assertEqual(len(set(t for _,y,x in rows for t in tiles(y,x))),288)

    def test_tile_boundaries(self):
        self.assertEqual(len(list(tiles(-30,-70))),4)
        self.assertEqual(len(list(tiles(-15,-69.55))),2)

    def test_results(self):
        profiles = json.loads((ROOT/'profiles90.json').read_text())
        self.assertEqual(set(profiles), {k for k,y,x in sites()})
        ranks = json.loads((ROOT/'ranks90.json').read_text())
        for site, (filename,_) in SITES.items():
            data = json.loads((ROOT/filename).read_text())
            for step in ('100','200'):
                ref = data[step][site]
                rows = ranks[site][step]
                self.assertTrue(rows)
                self.assertEqual(len(rows),len(set(k for k,d in rows)))
                self.assertEqual({k for k,d in rows},
                    {k for k,r in profiles.items() if step in r and 'rejected' not in r[step]})
                previous = 0
                for k,d in rows:
                    self.assertTrue(previous <= d <= 1)
                    previous = d
                    self.assertAlmostEqual(d,distance(terms(ref,profiles[k][step]),
                                                       WEIGHTS['balanced']),delta=5.1e-8)
