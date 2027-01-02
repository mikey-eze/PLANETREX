"""Offline grid sensitivity audit. Never writes source rankings."""
import json
from statistics import median
import science_v3 as v


def compare(a, b):
    n = len(a)
    if n < 2 or len(set(a)) != n or len(b) != n or set(a) != set(b):
        raise ValueError('Expected identical unique candidate pools')
    x, y = [{key: pos for pos, key in enumerate(order, 1)} for order in (a, b)]
    shifts = {key: abs(x[key] - y[key]) for key in a}
    def record(key):
        return dict(id=key, rank100=x[key], rank200=y[key])
    return dict(
        n=n,
        spearman=round(1 - 6 * sum(d*d for d in shifts.values()) / (n*(n*n-1)), 6),
        median_absolute_shift=median(shifts.values()),
        largest_moves=[record(i) for i in sorted(a, key=shifts.get, reverse=True)[:5]],
        overlap={str(k): len(set(a[:k]) & set(b[:k])) for k in (1, 3, 5, 10, 20) if k <= n},
        shortlist_union=[record(i) for i in dict.fromkeys(a[:10]+b[:10])])


def audit():
    data, hashes = v.load()
    catalog = v.build(data, hashes)
    rows = catalog['earth']
    report = dict(source_sha256=hashes, targets={})
    for target in v.TARGETS:
        orders = []
        for step in ('100', '200'):
            pairs = data['ranks90'][target][step]
            if len({d for _, d in pairs}) != len(pairs):
                raise ValueError('Tied distances require midrank analysis')
            for key, _ in pairs:
                coverage = rows[key]['terrain'][step]['coverage']
                if not 0.9 <= coverage <= 1:
                    raise ValueError(f'Invalid coverage for {key}')
            orders.append([i for i, _ in pairs])
        report['targets'][target] = dict(
            all_eligible=compare(*orders),
            without_map_flags=compare(*[[i for i in order if not rows[i]['map_review']]
                                        for order in orders]))
    return report


if __name__ == '__main__':
    (v.ROOT / 'rank_stability.json').write_text(json.dumps(audit(), indent=2) + '\n')
