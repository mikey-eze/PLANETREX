import unittest
import full_dem as f


class FullDemTest(unittest.TestCase):
    def test_ties(self):
        self.assertEqual(f.midranks(dict(a=3, b=0, c=3, d=5)),
                         dict(a=2.5, b=1, c=2.5, d=4))

    def test_incomplete(self):
        with self.assertRaisesRegex(ValueError, 'Incomplete audit'):
            f.summarize({'a': {}}, {}, {}, {})

    def test_provenance(self):
        sources = f.c.read('skadi_sources')
        measured = f.c.read('skadi_profiles')
        self.assertEqual(set(sources), {n for row in f.pool().values() for n in f.names(row)})
        for key, row in f.pool().items():
            if 'rejected' in measured[key]:
                continue
            for n in f.names(row):
                self.assertEqual(len(sources[n]['hgt_sha256']), 64)
            for step in ('100', '200'):
                self.assertTrue(.9 <= measured[key][step]['coverage'] <= 1)

    def test_reproduction(self):
        result = f.analyze(f.c.read('skadi_profiles'))
        self.assertEqual(result, f.c.read('full_dem'))
        self.assertEqual(result['attempted'], 157)
        for target in result['targets'].values():
            sets = []
            for g in target['grids'].values():
                self.assertEqual(len(g['comparisons']), result['paired'])
                for idx in (0, 1):
                    top = {i for i, v in g['comparisons'].items() if v[idx] <= 10}
                    self.assertEqual(len(top), 10)
                    sets.append(top)
                self.assertEqual(len(sets[-1] & sets[-2]), g['overlap'])
            self.assertEqual(set.intersection(*sets), set(target['consistent_top_ten']))
