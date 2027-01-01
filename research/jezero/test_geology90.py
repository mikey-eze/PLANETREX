import unittest
from geology90 import build, RULES, evidence, ROOT, json


class Geology(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(evidence({},'x')[0],'unknown')
        self.assertEqual(evidence({'error':'timeout'},'x')[0],'unavailable')

    def test_labels(self):
        unit = {'units':[{'lith':'sandstone, metabasalt'}]}
        self.assertEqual(evidence(unit,RULES['jezero'][2])[0],'mentioned')
        self.assertFalse(evidence(unit,RULES['hadley'][2])[1])

    def test_integrity(self):
        out = build()
        self.assertEqual(out['inventory'],168)
        ranks = json.loads((ROOT/'ranks90.json').read_text())
        for site in RULES:
            for step,rows in ranks[site].items():
                for i,k,d in out[site][step]:
                    self.assertEqual(rows[i-1],[k,d])
                    self.assertTrue(out[site]['labels'][k][1])
