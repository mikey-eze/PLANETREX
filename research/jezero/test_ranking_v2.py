import unittest
from ranking_v2 import FEATURES, WEIGHTS, distance, run, terms


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.row = dict.fromkeys(FEATURES, 0.0)
        self.row['coverage'] = .9

    def test_identity(self):
        self.assertEqual(distance(terms(self.row,self.row), WEIGHTS['balanced']),0)

    def test_symmetry_and_weighting(self):
        b = dict(self.row, slope_mean_deg=10)
        self.assertEqual(terms(self.row,b),terms(b,self.row))
        self.assertAlmostEqual(distance(terms(self.row,b), WEIGHTS['balanced']),1/3)

    def test_rejection(self):
        for change in [dict(coverage=.89),dict(rejected=True),dict(std_m=-1),
                       dict(std_m=float('nan')),dict(std_m=float('inf'))]:
            with self.assertRaises(ValueError):
                terms(self.row, self.row | change)

    def test_grid(self):
        report = run()
        for name in ['jezero','hadley']:
            for step in ['100','200']:
                row = report[name][step]
                self.assertEqual(sum(row['wins'].values())+row['ties'],84)
                for pair in row['rankings'].values():
                    self.assertTrue(0 <= pair[0][1] <= pair[1][1] <= 1)
