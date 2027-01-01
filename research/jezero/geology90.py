"""Run python geology90.py > geology90.json. Point-map label screening only.
Mentions can include minor units or conflicting maps. Preserve terrain ranks.
"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
RULES = {
    'jezero': ('sedimentary context for delta',
               'https://science.nasa.gov/photojournal/perseverance-view-of-the-delta-in-jezero-crater/',
               r'\b(?:sedimentary|sandstones?|siltstones?|mudstones?|shales?|conglomerates?|claystones?|limestones?|dolostones?|greywackes?)\b'),
    'hadley': ('basalt exposure on rille wall',
               'https://www.usgs.gov/publications/geologic-setting-apollo-15-samples',
               r'\bbasalts?\b')
}


def evidence(record, pattern):
    if record.get('error'):
        return 'unavailable', []
    units = [u for u in record.get('units',[]) if (u.get('lith') or '').strip()]
    if not units:
        return 'unknown', []
    hits = [{k:u.get(k) for k in ('map_id','source_id','lith')} for u in units
            if re.search(pattern,u['lith'],re.I)]
    return ('mentioned' if hits else 'no explicit mention'), hits


def build():
    archive = json.loads((ROOT.parents[1]/'data/earth_science_profiles.json').read_text())
    records = {p['id']:p['earth_measurements']['geology'] for p in archive['profiles']}
    extra = json.loads((ROOT/'geology_extra.json').read_text())['records']
    if records.keys() & extra.keys():
        raise ValueError('Duplicate identifiers')
    records.update(extra)
    ranks = json.loads((ROOT/'ranks90.json').read_text())
    report = {'attribution':'Macrostrat and original geological map compilers, CC BY 4.0',
              'scope':'Point lithology mentions only. No mineral percentages or inferred absence.',
              'inventory':len(records)}
    for site,(scope,url,pattern) in RULES.items():
        labels = {k:evidence(r,pattern) for k,r in records.items()}
        result = report[site] = dict(scope=scope,source=url,labels=labels)
        for step,rows in ranks[site].items():
            result[step] = [[i,k,d] for i,(k,d) in enumerate(rows,1)
                            if labels[k][0]=='mentioned']
    return report


if __name__ == '__main__':
    print(json.dumps(build(),allow_nan=False,indent=2))
