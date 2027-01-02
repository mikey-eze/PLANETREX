import json
import unittest
import science_v3 as v


class CatalogueTest(unittest.TestCase):
    def setUp(self):
        self.data, self.hashes = v.load()
        self.catalog = v.build(self.data, self.hashes)
        self.rows = self.catalog['earth']

    def test_snapshot(self):
        self.assertEqual(self.catalog, json.loads((v.ROOT / 'science_v3.json').read_text()))
        self.assertEqual(len(self.rows), 168)
        self.assertEqual(self.catalog['eligible'], {'100': 157, '200': 157})

    def test_all_ranks(self):
        for t in v.TARGETS:
            for step in v.STEPS:
                for rank, (i, d) in enumerate(self.data['ranks90'][t][step], 1):
                    self.assertEqual(self.rows[i]['terrain'][step][t], [rank, d])

    def test_details(self):
        for i, row in self.rows.items():
            for t in v.TARGETS:
                result = v.evidence(self.data, row, i, t)
                json.dumps(result, allow_nan=False)
                if t == 'hadley':
                    self.assertEqual(result['target_wind'], 'inapplicable')
            for step in v.STEPS:
                if 'rejected' in row['terrain'][step]:
                    self.assertIsNone(row['largest_patch_5deg_km2'][step])
                    self.assertNotIn('jezero', row['terrain'][step])
        self.assertIsNone(self.rows['earth_-75_-130']['water_snow_months'])

    def test_missing_site(self):
        self.data['thermal'].popitem()
        with self.assertRaisesRegex(ValueError, 'site mismatch'):
            v.build(self.data, self.hashes)

    def test_duplicate(self):
        ranks = self.data['ranks90']['hadley']['200']
        ranks[1] = ranks[0]
        with self.assertRaisesRegex(ValueError, 'Invalid ranking'):
            v.build(self.data, self.hashes)
