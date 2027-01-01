import unittest
from thermal import ROOT, SOLAR, parse, sites, json


class Thermal(unittest.TestCase):
    def test_units(self):
        d = dict(header=dict(fill_value=-999,sources=[],time_standard='LST'),
                 parameters={'TS':dict(units='C'),SOLAR:dict(units='kW-hr/m^2/day')},
                 properties=dict(parameter={'TS':{'202501':0,'202502':-999},SOLAR:{'202501':2.4}}))
        self.assertEqual(parse(d)['skin_K'][:2],[273.15,None])
        self.assertEqual(parse(d)['mean_shortwave_W_m2'][0],100)
        d['parameters']['TS']['units']='K'
        with self.assertRaises(ValueError):
            parse(d)

    def test_inventory(self):
        rows = json.loads((ROOT/'thermal.json').read_text())
        self.assertEqual(set(rows),{k for k,y,x in sites()})
        for v in rows.values():
            for key in ('skin_K','mean_shortwave_W_m2'):
                self.assertEqual(len(v[key]),12)
                self.assertTrue(all(x is not None and x>=0 for x in v[key]))

    def test_no_pairing(self):
        self.assertFalse(json.loads((ROOT/'planetary_heat.json').read_text())['paired'])
