# V9 benchmark results

Gains and losses count problems that switched correctness on the same prompts. Changes are percentage points. All scored suites used the same reference scoring functions for both models. V8 Experimental scores are from its frozen results except for the newly authored set, which was run directly on its original weights.

| Test | V8 Experimental | V9 | Change | Gains | Losses | Median ms per turn |
|---|---:|---:|---:|---:|---:|---:|
| GSM8K | 188/1319 (14.25%) | 185/1319 (14.03%) | -0.23 | 6 | 9 | 116.3 |
| SVAMP | 332/1000 (33.20%) | 352/1000 (35.20%) | +2.00 | 31 | 11 | 93.5 |
| Easy | 57/200 (28.50%) | 58/200 (29.00%) | +0.50 | 1 | 0 | 99.6 |
| Stress | 160/160 (100.00%) | 160/160 (100.00%) | +0.00 | 0 | 0 | 153.4 |
| Reasoning | 20/180 (11.11%) | 18/180 (10.00%) | -1.11 | 0 | 2 | 138.8 |
| Original independent | 53/160 (33.12%) | 53/160 (33.12%) | +0.00 | 3 | 3 | 116.6 |
| V8 Experimental independent | 49/120 (40.83%) | 50/120 (41.67%) | +0.83 | 2 | 1 | 129.1 |
| V9 blind replay | 30/140 (21.43%) | 30/140 (21.43%) | +0.00 | 2 | 2 | 109.5 |

## Blind comparison

The last suite was independently authored for the V9 preview. The revised build repeats it after corrections prompted by development tests. The new independent targeted comparison for the revision is in [TRANSFER.md](TRANSFER.md). Math requires a numeric answer. Other categories accept the requested term in a response, or a leading yes, no or unknown. Strict normalized exact matches are also shown. These scores do not measure broad conversational fluency.

| Category | V8 Experimental | V9 | Earlier exact | V9 exact |
|---|---:|---:|---:|---:|
| language | 5/24 | 5/24 | 2/24 | 2/24 |
| logic | 8/24 | 8/24 | 8/24 | 8/24 |
| math | 8/68 | 8/68 | 8/68 | 8/68 |
| memory | 9/24 | 9/24 | 4/24 | 4/24 |

## Arithmetic candidates

The evaluator captures active quantity proposals as a read-only projection. Only after the final reply does the scorer compare those numbers with the reference. It never selects from them. Candidate coverage excludes other generators and is an optimistic diagnostic. A matching number can arise from a misinterpretation. A downstream language decision can also suppress a correct quantity.

| Test | Any matching proposal | Incorrect with a match | Incorrect without a match | Correct without a match |
|---|---:|---:|---:|---:|
| gsm | 273 | 93 | 1041 | 5 |
| svamp | 495 | 143 | 505 | 0 |

The detailed family counts in results/comparison.json count eligibility and selection inside the quantity circuit. Correct on selected means that the final answer was correct on those prompts. It does not attribute the final answer to the selected module.

Timing includes tokenization, activation readout and diagnostics, under a two-logical-processor cap and concurrent work. Peak process bytes, graph calls, cold load time, per-case outcomes and the 95th percentile appear in results/v9-*.json. This is a quality comparison. The timing is not a speed comparison with V8.

## Authored development probes

The developers used these forms to exercise specific mechanisms. Isolated abstention checks are excluded. These are not held-out scores.

| Group | V8 Experimental | Preview | Revised V9 |
|---|---:|---:|---:|
| events | 40/100 | 98/100 | 68/100 |
| composition | 20/36 | 30/36 | 33/36 |
| relations | 26/42 | 42/42 | 42/42 |
| conditions | 25/43 | 43/43 | 43/43 |
| sequences | 4/41 | 41/41 | 41/41 |
