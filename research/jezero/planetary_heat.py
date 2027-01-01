"""Run python planetary_heat.py > planetary_heat.json. Context only."""
import csv, io, json, struct, hashlib
from urllib.request import Request, urlopen

MEDA = 'https://atmos.nmsu.edu/PDS/data/PDS4/Mars2020/mars2020_meda/data_calibrated_env/sol_0000_0089/sol_0050/WE__0050___________CAL_TIRS________________P04'
DIVINER = 'https://pds-geosciences.wustl.edu/lro/urn-nasa-pds-lro_diviner_derived1/data_derived_ghrm/img/dghrm_tbol_m_70s70n_img'


def run():
    pixel = (int((70-26.13239)*128)*46080 + int(3.63330*128))*4
    with urlopen(Request(DIVINER+'.img',headers={'Range':f'bytes={pixel}-{pixel+3}'}),timeout=45) as f:
        if f.status != 206 or not f.headers['Content-Range'].startswith(f'bytes {pixel}-{pixel+3}/'):
            raise ValueError('Wrong Diviner range')
        t, = struct.unpack('<f',f.read())
        if not 0<t<500:
            raise ValueError('Invalid pixel')
    with urlopen(MEDA+'.CSV',timeout=90) as f:
        raw = f.read()
    if hashlib.md5(raw,usedforsecurity=False).hexdigest() != 'dd64c58de183f8202867f93d203c7c02':
        raise ValueError('PDS file checksum mismatch')
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    flags = ['ROVER_STILL','ROVER_LOW_TILT','TIRS_GROUND_FOOTPRINT_NOT_IN_SHADOW','SUN_OUTSIDE_TIRS_FOV']
    vals = [float(r['GROUND_TEMP']) for r in rows if all(r[k]=='1' for k in flags)
            and r['GROUND_TEMP'] and 0<float(r['GROUND_TEMP'])<500
            and r['WHEEL_OUTSIDE_TIRS_DOWNWARD_LOOKING_FOV']!='0']
    return dict(paired=False, reason='Different physical quantities, local times and footprints. No paired incoming sunlight.',
                hadley=dict(source=DIVINER+'.img',label=DIVINER+'.xml',pixel_byte=pixel,
                            midnight_bolometric_K=t,period='2009-07 to 2022-08 mosaic'),
                jezero=dict(source=MEDA+'.CSV',label=MEDA+'.xml',sol=50,rows=len(rows),
                            flags_required=flags,accepted=len(vals),ground_brightness_range_K=[min(vals),max(vals)],
                            wheel_status_missing=sum(not r['WHEEL_OUTSIDE_TIRS_DOWNWARD_LOOKING_FOV'] for r in rows),
                            status='provisional, wheel clearance unknown'))


if __name__ == '__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
