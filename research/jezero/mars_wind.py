"""Summarize the PDS MEDA wind product for the same sol as the thermal pilot."""
import csv, io, json, hashlib, statistics, math
from urllib.request import urlopen

URL = 'https://atmos.nmsu.edu/PDS/data/PDS4/Mars2020/mars2020_meda/data_derived_env/sol_0000_0089/sol_0050/WE__0050___________DER_WS__________________P02'


def valid(r):
    try:
        v = float(r['HORIZONTAL_WIND_SPEED'])
        return r['ROVER_STILL']=='1' and math.isfinite(v) and 0<=v<999999999
    except (ValueError,TypeError):
        return False


def derive(raw):
    if hashlib.md5(raw,usedforsecurity=False).hexdigest()!='6b3db994c7aa0788df244ea9ee6de992':
        raise ValueError('PDS checksum mismatch')
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    kept = [r for r in rows if valid(r)]
    values = [float(r['HORIZONTAL_WIND_SPEED']) for r in kept]
    return dict(source=URL+'.CSV',label=URL+'.xml',sol=50,
                lmst_bounds=[kept[0]['LMST'],kept[-1]['LMST']],
                raw_rows=len(rows),accepted=len(kept),
                missing_uncertainty=sum(not r['HORIZONTAL_WIND_SPEED_UNCERTAINTY'] for r in kept),
                missing_boom_status=sum(not r['BOTH_BOOMS_USED_FOR_RETRIEVAL'] for r in kept),
                median_ms=statistics.median(values),mean_ms=statistics.mean(values),
                min_ms=min(values),max_ms=max(values),paired=False,
                scope='Provisional horizontal wind sample statistics only. No retrieval of surface grain size.')


if __name__ == '__main__':
    with urlopen(URL+'.CSV',timeout=60) as f:
        print(json.dumps(derive(f.read()),indent=2))
