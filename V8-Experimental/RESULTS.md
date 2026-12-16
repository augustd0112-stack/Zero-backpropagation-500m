# Results against V8

Keep V8 as the default. The packed variant improved both public math scores and the stress set. It lost ground on both independent sets and the easy and reasoning suites. It missed the 40% GSM8K target. The 35 newly solved GSM8K questions and 31 lost ones show that this was a tradeoff. The 299 development examples below were used to debug the expanded mechanisms and give a much more optimistic picture than unseen questions do.

Each change counts percentage points. Gains and losses count individual problems that switched correctness.

| Suite | V8 | Experimental | Change | Gains | Losses | Median ms per turn |
|---|---:|---:|---:|---:|---:|---:|
| GSM8K test | 184/1319 (13.95%) | 188/1319 (14.25%) | +0.30 | 35 | 31 | 105.3 |
| SVAMP | 316/1000 (31.60%) | 332/1000 (33.20%) | +1.60 | 41 | 25 | 74.8 |
| Easy | 60/200 (30.00%) | 57/200 (28.50%) | -1.50 | 0 | 3 | 46.7 |
| Reasoning | 21/180 (11.67%) | 20/180 (11.11%) | -0.56 | 1 | 2 | 60.2 |
| Stress | 152/160 (95.00%) | 160/160 (100.00%) | +5.00 | 8 | 0 | 265.4 |
| Earlier independent set | 55/160 (34.38%) | 53/160 (33.12%) | -1.25 | 1 | 3 | 68.4 |
| New independent set | 51/120 (42.50%) | 49/120 (40.83%) | -1.67 | 5 | 7 | 61.1 |

## Fresh cases by category

| Category | V8 | First experimental control | Packed and expanded |
|---|---:|---:|---:|
| language | 7/20 | 7/20 | 7/20 |
| logic | 12/20 | 12/20 | 12/20 |
| math | 22/60 | 19/60 | 20/60 |
| memory | 10/20 | 10/20 | 10/20 |

The new set uses the earlier independent scorer. It accepts an expected word or phrase within a longer answer, or a leading yes, no or unknown. Math uses numeric equality throughout. Strict normalized exact matches on the new set were 42/120, 39/120, 40/120 in the same order. These are small authored sets. They do not establish open-domain chat quality.

GSM8K and SVAMP use the original numeric-only V8 grader. These are full public tests, which are also known benchmarks for earlier versions. Only the 120 newly authored cases are fresh to this experiment. Earlier V8 results except those on the fresh set come from its archived reports. No question text or answer key is a model input beyond the ordinary user prompt. A scorer compares a completed response against its reference.

Latency includes the encoding and reply loop on this computer under a two-logical-processor cap with concurrent work. The setup uses the R9700 for active graphs and sufficiently long memory. Results are not isolated speed comparisons against V8. Per-run cold load times, peak process bytes, GPU graph call counts and 95th-percentile latencies are recorded in results/v8x-*.json.

## Development checks

These checks cover mechanisms the team used while writing the compiler. They share forms with the implementation. They provide a diagnostic of specific behavior and cannot estimate generalization. The same prompts and scorer are replayed on both models. Separate specialist abstention probes are excluded from this integrated comparison.

| Mechanism | V8 | Experimental |
|---|---:|---:|
| Rates, averages and longer arithmetic | 8/18 | 18/18 |
| Event composition | 32/42 | 40/42 |
| Ratios and balances | 18/44 | 44/44 |
| Multiturn facts and implications | 26/96 | 96/96 |
| Unit conversion and prices | 16/35 | 33/35 |
| Simultaneous equations | 14/38 | 38/38 |
| Typed comparisons | 10/26 | 26/26 |
