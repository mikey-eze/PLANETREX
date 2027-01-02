"""Second-product replication on the eligible GLO-90 pool."""
import json
from concurrent.futures import ThreadPoolExecutor
from time import sleep
import cross_dem as c


def names(row):
    for tile in c.tiles(row['lat'], row['lon']):
        parts = tile.split('_')
        yield parts[4]+parts[6]


def fetch(name):
    for attempt in range(3):
        try:
            sources = {}
            c.download(name, sources)
            return sources[name]
        except (OSError, EOFError, ValueError) as exc:
            if attempt == 2:
                return {'error': str(exc)}
            sleep(1+attempt)


def pool():
    rows = c.read('science_v3')['earth']
    return {k: v for k, v in rows.items() if 'coverage' in v['terrain']['100']}


def prepare():
    c.CACHE.mkdir(exist_ok=True)
    tiles = sorted({n for row in pool().values() for n in names(row)})
    with ThreadPoolExecutor(10) as workers:
        sources = dict(zip(tiles, workers.map(fetch, tiles)))
    return sources


def measure(row, sources):
    paths = []
    for name in names(row):
        if 'error' in sources[name]:
            return {'rejected': 'missing tile '+name}
        paths.append(c.CACHE/(name+'.hgt'))
    result = {}
    for step in (100, 200):
        z = c.grid(paths, row['lat'], row['lon'], '+datum=WGS84', step)
        p = c.metrics(z, step)
        if 'rejected' in p:
            return {'rejected': str(step)+'m: '+p['rejected']}
        result[str(step)] = {key: p[key] for key in ('coverage', *c.FIELDS)}
    return result


def midranks(scores):
    from collections import Counter
    result = {}
    start = 1
    for value, count in sorted(Counter(scores.values()).items()):
        result[value] = start + (count-1)/2
        start += count
    return {i: result[v] for i, v in scores.items()}


def summarize(rows, measured, ranks, refs):
    from statistics import correlation, median
    if set(rows) != set(measured):
        raise ValueError('Incomplete audit')
    ids = sorted(i for i in rows if 'rejected' not in measured[i])
    if len(ids) < 11:
        raise ValueError('Insufficient paired coverage')
    report = {}
    for target, reference in refs.items():
        by_grid = {}
        for step in ('100', '200'):
            baseline = dict(ranks[target][step])
            if set(baseline) != set(rows):
                raise ValueError('GLO-90 pool changed')
            original = {i: baseline[i] for i in ids}
            alternate = {i: round(c.distance(measured[i][step], reference[step][target]), 7)
                         for i in ids}
            a, b = midranks(original), midranks(alternate)
            for scores in (original, alternate):
                values = sorted(scores.values())
                if values[9] == values[10]:
                    raise ValueError('Tie across top-ten cutoff')
            by_grid[step] = dict(
                spearman=round(correlation(list(a.values()), list(b.values())), 6),
                median_shift=median(abs(a[i]-b[i]) for i in ids),
                overlap=sum(max(a[i], b[i]) <= 10 for i in ids),
                glo90_first=[i for i in ids if a[i] == min(a.values())],
                skadi_first=[i for i in ids if b[i] == min(b.values())],
                comparisons={i: [a[i], b[i], original[i], alternate[i]] for i in ids})
        stable = {}
        for i in ids:
            positions = [v for grid in by_grid.values() for v in grid['comparisons'][i][:2]]
            if max(positions) <= 10:
                stable[i] = dict(ranks=positions, map_review=rows[i]['map_review'])
        report[target] = dict(grids=by_grid, consistent_top_ten=stable)
    return dict(attempted=len(rows), paired=len(ids), targets=report)


def analyze(measured):
    refs = dict(jezero=c.read('matched'), hadley=c.read('hadley'))
    ranks = c.read('ranks90')
    c.verify(c.read('profiles90'), ranks, refs)
    rows = pool()
    result = summarize(rows, measured, ranks, refs)
    clean = {i: row for i, row in rows.items() if not row['map_review']}
    subset = {t: {s: [(i, d) for i, d in pairs if i in clean]
                  for s, pairs in grids.items()} for t, grids in ranks.items()}
    filtered = summarize(clean, {i: measured[i] for i in clean}, subset, refs)
    for target in filtered['targets'].values():
        for grid in target['grids'].values():
            del grid['comparisons']
    result['without_map_flags'] = filtered
    return result


def write(name, data):
    (c.ROOT/(name+'.json')).write_text(json.dumps(data, allow_nan=False, separators=(',', ':'))+'\n')


def run(sources):
    measured = {i: measure(row, sources) for i, row in pool().items()}
    report = analyze(measured)
    write('skadi_sources', sources)
    write('skadi_profiles', measured)
    write('full_dem', report)


if __name__ == '__main__':
    run(prepare())
