"""Offline evidence catalogue for the Jezero and Hadley pilot."""
import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = """profiles90 ranks90 geology90 thermal planetary_heat water_context
wind wind_review mars_wind habitat caves engineering""".split()
TARGETS = ('jezero', 'hadley')
STEPS = ('100', '200')


def load():
    raw = {n: (ROOT / (n + '.json')).read_bytes() for n in SOURCES}
    return ({n: json.loads(b) for n, b in raw.items()},
            {n + '.json': hashlib.sha256(b).hexdigest() for n, b in raw.items()})


def build(data, hashes):
    profiles = data['profiles90']
    ids = set(profiles)
    tables = {n: data[n]['earth'] for n in
              ('water_context', 'wind_review', 'habitat', 'caves', 'engineering')}
    tables.update({n: data[n] for n in ('thermal', 'wind')})
    labels = {t: data['geology90'][t]['labels'] for t in TARGETS}
    for name, table in {**tables, **labels}.items():
        if set(table) != ids:
            raise ValueError(f'{name} site mismatch: {ids ^ set(table)}')

    rows = {}
    for i in sorted(ids):
        water = tables['water_context'][i]
        qa = tables['wind_review'][i]
        bio = tables['habitat'][i]
        for other in (qa, bio):
            if any(other[k] != water[k] for k in ('lat', 'lon')):
                raise ValueError(f'Coordinate mismatch for {i}')
        terrain, engineering = {}, {}
        for step in STEPS:
            p = profiles[i].get(step, profiles[i])
            patch = tables['engineering'][i][step]
            if p.get('rejected') != patch.get('rejected'):
                raise ValueError(f'Engineering mismatch for {i}')
            if 'rejected' in p:
                terrain[step] = {'rejected': p['rejected']}
                engineering[step] = None
            else:
                terrain[step] = {'coverage': p['coverage']}
                engineering[step] = patch['5']['largest_km2']
        heat = tables['thermal'][i]['skin_K']
        rows[i] = dict(
            lat=water['lat'], lon=water['lon'], terrain=terrain,
            geology={t: labels[t][i][0] for t in TARGETS},
            thermal_skin_months=sum(x is not None for x in heat),
            water_snow_months=water['positive_snow_months'],
            wind_dust={k: qa[k] for k in ('wind_months', 'valid_dust_hours', 'review_zero_dust')},
            habitat_vegetation_record=bio['vegetation'] is not None,
            cave_inventory_hits=len(tables['caves'][i]['within_12km']),
            largest_patch_5deg_km2=engineering, map_review=water['map_review'])

    counts = {}
    for step in STEPS:
        eligible = {i for i in ids if 'coverage' in rows[i]['terrain'][step]}
        counts[step] = len(eligible)
        for target in TARGETS:
            seen = set()
            previous = 0
            for rank, (i, distance) in enumerate(data['ranks90'][target][step], 1):
                if i not in eligible or i in seen or not math.isfinite(distance) or distance < previous:
                    raise ValueError(f'Invalid ranking {target}/{step}: {i}')
                seen.add(i)
                previous = distance
                rows[i]['terrain'][step][target] = [rank, distance]
            if seen != eligible:
                raise ValueError(f'Incomplete ranking {target}/{step}')
    return dict(version=3, scored_domains=['terrain'], eligible=counts,
                source_sha256=hashes, earth=rows)


def evidence(data, row, i, target):
    return dict(summary=row, terrain=data['profiles90'][i],
                geology=data['geology90'][target]['labels'][i],
                thermal=data['thermal'][i], target_heat=data['planetary_heat'][target],
                water=data['water_context']['earth'][i],
                target_water=data['water_context']['planetary'][target],
                wind=data['wind'][i], dust_qa=data['wind_review']['earth'][i],
                target_wind=data['mars_wind'] if target == 'jezero' else 'inapplicable',
                habitat=data['habitat']['earth'][i], caves=data['caves']['earth'][i],
                target_caves=data['caves'][target], engineering=data['engineering']['earth'][i])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site')
    parser.add_argument('--target', choices=TARGETS, default='jezero')
    args = parser.parse_args()
    data, hashes = load()
    catalog = build(data, hashes)
    if args.site:
        if args.site not in catalog['earth']:
            parser.error('Unknown Earth ID')
        print(json.dumps(evidence(data, catalog['earth'][args.site], args.site, args.target),
                         indent=2, allow_nan=False))
    else:
        (ROOT / 'science_v3.json').write_text(json.dumps(catalog, separators=(',', ':'),
                                                         allow_nan=False) + '\n')
