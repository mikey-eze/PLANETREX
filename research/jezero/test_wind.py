import unittest
from wind import ROOT, sites, json, parse, AOD
from mars_wind import valid
from dust import summarize, TIMES


class WindTests(unittest.TestCase):
    def test_mars(self):
        self.assertFalse(valid(dict(ROVER_STILL='1',HORIZONTAL_WIND_SPEED='999999999')))
        self.assertFalse(valid(dict(ROVER_STILL='0',HORIZONTAL_WIND_SPEED='3')))
        self.assertTrue(valid(dict(ROVER_STILL='1',HORIZONTAL_WIND_SPEED='0')))
        self.assertFalse(json.loads((ROOT/'mars_wind.json').read_text())['paired'])

    def test_power(self):
        d=dict(header=dict(sources=[],time_standard='LST',fill_value=-999),
               parameters={'WS10M':dict(units='m/s'),AOD:dict(units='dimensionless')},
               properties=dict(parameter={'WS10M':{'202501':0,'202502':-999},AOD:{}}))
        self.assertEqual(parse(d)['wind_10m_ms'][:2],[0,None])
        d['parameters']['WS10M']['units']='mph'
        with self.assertRaises(ValueError):
            parse(d)

    def test_dust(self):
        d=dict(latitude=0,longitude=0,utc_offset_seconds=0,hourly_units=dict(dust='μg/m³'),
               hourly=dict(time=TIMES,dust=[None]*744+[2]*8016))
        self.assertEqual(summarize(d)['mean_ug_m3'][:2],[None,2])
        d['hourly']['time']=[]
        with self.assertRaises(ValueError):
            summarize(d)

    def test_inventory(self):
        expected = {k for k,y,x in sites()}
        wind = json.loads((ROOT/'wind.json').read_text())
        self.assertEqual(set(wind),expected)
        for row in wind.values():
            for key in ['wind_10m_ms','aerosol_optical_depth_550nm']:
                self.assertEqual(len(row[key]),12)
        batches = json.loads((ROOT/'dust.json').read_text())['batches']
        dust = [k for b in batches for k in b['results']]
        self.assertCountEqual(dust,expected)
