import hashlib
import unittest
import worldcover as w


class SurfaceTests(unittest.TestCase):
    def test_missing(self):
        for counts in ({}, {'0': 100}, {'80': 89, '255': 11}):
            self.assertIsNone(w.summarize(counts, 100)['percent'])
        self.assertEqual(w.summarize({'80':90},100)['percent']['water'],100)

    def test_grouping(self):
        counts = {str(i):1 for i in (10,20,30,40,50,60,70,80,90,95,100)}
        result = w.summarize(counts,11)['percent']
        self.assertEqual(result['vegetation'],63.64)
        self.assertEqual(result['built'],9.09)
        self.assertEqual(result['snow_ice'],9.09)
        self.assertEqual(result['bare_sparse'],9.09)
        with self.assertRaises(ValueError):
            w.summarize(counts,10)

    def test_snapshot(self):
        raw = (w.ROOT/'worldcover_tiles.json').read_bytes()
        report = w.json.loads((w.ROOT/'worldcover.json').read_bytes())
        self.assertEqual(report['tile_sha256'],hashlib.sha256(raw).hexdigest())
        self.assertEqual(report['earth'],w.aggregate(w.json.loads(raw)))
        self.assertEqual(len(report['earth']),168)
        self.assertEqual(report['earth']['earth_+60_+010']['percent']['water'],15.59)
