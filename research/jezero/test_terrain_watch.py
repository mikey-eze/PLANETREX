import unittest
import terrain_watch as w


class WatchTests(unittest.TestCase):
    def test_rotation(self):
        original = {item[2] for item in w.e.paired()}
        seen = set()
        for day in (0,1,2,30,365):
            tags = {tag for name,tag in w.batch(day)}
            self.assertEqual(len(tags),w.LIMIT)
            self.assertFalse(tags & (seen|original))
            seen.update(tags)

    def test_reference_measurements(self):
        items = {item[2]:item for item in w.e.paired()}
        import json
        path = w.e.ROOT.parents[1]/'backend/app/web/terrain_search.json'
        for target,rows in json.loads(path.read_text())['targets'].items():
            r=rows[0]
            item=items[r['tile']]
            if not all(p.exists() for p in w.e.files(item)):
                self.skipTest('Requires pilot elevation cache')
            result=w.measure([r['lat'],r['lon'],r['tile']],item,target)
            self.assertEqual([run['index'] for run in result['runs']],r['scores'])
            self.assertEqual(result['minimum'],min(r['scores']))
