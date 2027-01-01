"""Run python ranking_v2.py > ranking_v2.json beside matched.json and hadley.json.
Pilot only. Compare same-grid summaries. Original masks differ between pilots.
Distances are relative differences, not probabilities or suitability scores.
"""
import json
import math
from pathlib import Path
from itertools import product

ROOT = Path(__file__).resolve().parent
FEATURES = ('robust_relief_m', 'std_m', 'slope_mean_deg', 'median_plane_residual_rms_m')
# Split elevation weight across two correlated summaries.
WEIGHTS = {'balanced': (1, 1, 2, 2), 'elevation': (3, 3, 2, 2),
           'slope': (1, 1, 6, 2), 'roughness': (1, 1, 2, 6)}
SITES = {'jezero': ('matched.json', 'refined_-15.0000_-69.5500'),
         'hadley': ('hadley.json', 'earth_-30_-070')}


def terms(a, b):
    for row in (a, b):
        if 'rejected' in row or not .9 <= row['coverage'] <= 1:
            raise ValueError('Insufficient coverage')
    result = {}
    for key in FEATURES:
        x, y = a[key], b[key]
        if not all(math.isfinite(v) and v >= 0 for v in (x, y)):
            raise ValueError('Invalid ' + key)
        result[key] = abs(x-y)/max(x,y) if max(x,y) else 0.
    return result


def distance(values, weights):
    if len(weights) != len(FEATURES) or not all(math.isfinite(w) and w > 0 for w in weights):
        raise ValueError('Invalid weights')
    return sum(values[k]*w for k,w in zip(FEATURES, weights))/sum(weights)


def run():
    data = {site: json.loads((ROOT / filename).read_text())
            for site, (filename, _) in SITES.items()}
    report = {'weights_in_feature_order': WEIGHTS, 'features': FEATURES,
              'limitations': 'Two preselected sites. Different original masks. Lower distance is closer. No calibration.'}
    for site in data:
        report[site] = {}
        for step in ('100', '200'):
            ref = data[site][step][site]
            pairs = {SITES[k][1]: terms(ref, d[step]['earth']) for k,d in data.items()}
            def rank(weights):
                return sorted(((k, distance(t,weights)) for k,t in pairs.items()),
                              key=lambda item: (item[1],item[0]))
            wins = dict.fromkeys(pairs,0)
            ties = 0
            # Independent feature weights from 10 to 70 percent in 10-point steps.
            for w in product(range(1,8), repeat=4):
                if sum(w) != 10:
                    continue
                first, second = rank(w)
                if math.isclose(first[1], second[1], abs_tol=1e-12):
                    ties += 1
                else:
                    wins[first[0]] += 1
            report[site][step] = dict(terms=pairs, wins=wins, ties=ties,
                rankings={name:rank(w) for name,w in WEIGHTS.items()})
    return report


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))
