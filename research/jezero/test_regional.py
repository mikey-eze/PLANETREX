import json
import unittest
from collections import Counter
import regional as r
import worldcover as w


class RegionalTests(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(r.climate({}),dict(cold=None,rain=None,wind=None))
        self.assertEqual(r.climate(dict(precip_mm_day=[1]*12))['rain'],365)
        self.assertIsNone(r.climate(dict(skin_K=[270]*11+[None]))['cold'])

    def test_snapshot(self):
        report=json.loads((r.WEB/'regional.json').read_text())
        self.assertEqual(set(report),set(r.POINTS))
        self.assertEqual(len(report),175)
        climates=json.loads((r.ROOT/'regional_climate.json').read_text())
        rocks=json.loads((r.ROOT/'regional_rocks.json').read_text())
        tiles=json.loads((r.ROOT/'regional_tiles.json').read_text())
        counts={k:Counter() for k in report}
        for tile in tiles.values():
            for key,hist in tile['counts'].items():
                counts[key].update(hist)
        for k,row in report.items():
            raw=climates[k]
            derived=r.climate(dict(skin_K=raw['temperature'],precip_mm_day=raw['rain'],
                                   wind_10m_ms=raw['wind']))
            self.assertEqual(derived,{key:row[key] for key in derived})
            for target,rule in r.geology90.RULES.items():
                self.assertEqual(row['geology'][target],
                                 r.geology90.evidence(dict(units=rocks[k]),rule[2])[0])
            self.assertEqual(row['surface'],w.summarize(counts[k],int(w.DISK.sum()))['percent'])
            self.assertEqual(row['nearest']<=12,row['caves']>0)
