import json
import unittest
import rank_stability as r


class StabilityTests(unittest.TestCase):
    def test_identity(self):
        result = r.compare(list('abcd'), list('abcd'))
        self.assertEqual(result['spearman'], 1)
        self.assertEqual(result['median_absolute_shift'], 0)
        self.assertEqual(result['overlap']['3'], 3)

    def test_reverse(self):
        result = r.compare(list('abcd'), list('dcba'))
        self.assertEqual(result['spearman'], -1)
        self.assertEqual(result['median_absolute_shift'], 2)
        self.assertEqual(result['overlap']['3'], 2)

    def test_mismatch(self):
        for b in ('ab', 'abb', 'abd'):
            with self.assertRaises(ValueError):
                r.compare(list('abc'), list(b))

    def test_snapshot(self):
        result = r.audit()
        self.assertEqual(result, json.loads((r.v.ROOT / 'rank_stability.json').read_text()))
        for target in result['targets'].values():
            for subset in target.values():
                union = subset['shortlist_union']
                self.assertEqual(len(union), 20 - subset['overlap']['10'])
                self.assertEqual(sum(max(i['rank100'], i['rank200']) <= 10 for i in union),
                                 subset['overlap']['10'])
