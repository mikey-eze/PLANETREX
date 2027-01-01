"""Retain just the two source bands used by the offline pilot."""
from green_fetch import CACHE, selected, ROOT, json


def archive():
    result = {}
    for k,y,x in selected():
        rows = []
        for f in sorted(CACHE.glob(k+'_*.json')):
            obj = json.loads(f.read_text())
            r = obj['response']
            keep = {}
            for v in r['subset']:
                if v['band'] in ('250m_16_days_NDVI','250m_16_days_pixel_reliability'):
                    keep[(v['modis_date'],v['band'])] = {a:v[a] for a in ('modis_date','band','data','tile')}
            r['subset'] = list(keep.values())
            rows.append(obj)
        if len(rows)!=3:
            raise ValueError('Incomplete cache: '+k)
        result[k] = rows
    return result


if __name__=='__main__':
    (ROOT/'green_inputs.json').write_text(json.dumps(archive(),separators=(',',':')))
