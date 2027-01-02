# How much does grid spacing change the shortlist?

Across 157 eligible Earth candidates, both targets keep six of their top ten when grid spacing changes from 100 to 200 m. Treat the shortlist as sensitive to scale. Keep both rankings visible.

| Target | Pool | Spearman ρ | Median absolute rank change | Shared top 5 | Shared top 10 |
|---|---|---:|---:|---:|---:|
| Jezero | All 157 | 0.980386 | 4 | 2 | 6 |
| Hadley | All 157 | 0.961380 | 5 | 3 | 6 |
| Jezero | 106 without map flags | 0.956843 | 4 | 2 | 5 |
| Hadley | 106 without map flags | 0.918261 | 6 | 3 | 6 |

Jezero's 100 m leader at 45° S, 170° E falls to second. The site at 30° S, 150.45° E rises from third to first. Hadley's site at 15.45° N, 89.55° W leads at both scales. Prioritise these three sites for independent terrain review before selecting a preferred analogue.

## Method and limits

The audit reads the saved terrain distances, checks V3 membership, ordering and minimum 90% coverage, then compares identical candidate IDs across grids. Spearman correlation uses untied ordinal ranks. Ties stop the audit. Overlap counts IDs shared by both top-k lists. The second run drops every Earth row with a nonempty map_review list and renumbers the remaining ranks without changing distances. This is an exploratory sensitivity check. Map flags alone cannot determine site suitability.

Both grids share source data and nearby sites may be correlated. Agreement measures repeatability across these grid spacings only. Independent elevation data and expert-reviewed reference sites are still needed to evaluate accuracy. No other scientific domain is scored.

Run from research/jezero with Python 3. Test the existing snapshot before regenerating it.

```sh
python -m unittest test_rank_stability test_science_v3
python rank_stability.py
```

[Machine-readable results](rank_stability.json) include input hashes, both top-ten lists as a union with paired ranks, and the five largest absolute moves for each run.
