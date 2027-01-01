import json
import unittest
from fetch90 import ROOT, sites
from benchmark90 import CASES, points


class BenchmarkTests(unittest.TestCase):
    def test_separate_points(self):
        catalog = {(lat,lon) for _,lat,lon in sites()}
        for _,y,x,_ in CASES.values():
            probes = set(points(y,x).values())
            self.assertEqual(len(probes),5)
            self.assertFalse(catalog & probes)

    def test_balanced_against_saved_ranks(self):
        ranks = json.loads((ROOT/'ranks90.json').read_text())
        report = json.loads((ROOT/'benchmark90.json').read_text())
        for name in CASES:
            for step in ('100','200'):
                for key,row in report[name]['points'].items():
                    if key != 'center' and ('rejected' in row or 'rejected' in row[step]):
                        continue
                    score = row[step]['scores']['balanced']
                    self.assertEqual(row[step]['n_with_probe'],len(ranks[name][step])+1)
                    self.assertEqual(score['rank'],1+sum(d<score['distance'] for _,d in ranks[name][step]))
