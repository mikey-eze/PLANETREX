import unittest
import cross_dem as c


class CrossProductTests(unittest.TestCase):
    def test_all_original_scores(self):
        self.assertEqual(c.verify(c.read('profiles90'), c.read('ranks90'),
                                  dict(jezero=c.read('matched'), hadley=c.read('hadley'))), 628)

    def test_weights(self):
        p = dict.fromkeys(c.FIELDS, 0)
        self.assertEqual(c.distance(p, p), 0)
        self.assertAlmostEqual(c.distance(p, dict(p, std_m=1)), 1/6)
        self.assertAlmostEqual(c.distance(p, dict(p, slope_mean_deg=1)), 1/3)

    def test_saved_comparisons(self):
        rows = c.read('cross_dem')['results']
        profiles = c.read('profiles90')
        self.assertEqual(len(rows), 3)
        for target, name in [('jezero', 'matched'), ('hadley', 'hadley')]:
            refs = c.read(name)
            for step in ('100', '200'):
                for key, steps in rows.items():
                    row = steps[step]
                    self.assertEqual(row['skadi']['coverage'], 1)
                    for source, p in [('skadi', row['skadi']), ('glo90', profiles[key][step])]:
                        self.assertEqual(row['distances'][target][source],
                                         round(c.distance(p, refs[step][target]), 7))
                best = min(rows, key=lambda k: rows[k][step]['distances'][target]['skadi'])
                self.assertEqual(best, c.read('ranks90')[target][step][0][0])
