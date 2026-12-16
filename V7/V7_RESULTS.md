# Zero-backpropagation-500m V7 evaluation

**GSM8K scored 161/1,319 (12.21%) for V6 and 183/1,319 (13.87%) for V7.** V7 fell short by 279 correct answers for 35% and 345 for 40%. The first count at or above 35% is 462/1,319. The first count at or above 40% is 528/1,319.

[Architecture and commands](V7.md) · [Frozen inputs](v7_results/freeze.json) · [Evaluation logs](v7_results/)

## Full models

| Suite | V6 | V7 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 161/1,319 (12.21%) | 183/1,319 (13.87%) | +1.67 | 26 | 4 |
| SVAMP | 326/1,000 (32.60%) | 315/1,000 (31.50%) | -1.10 | 34 | 45 |
| BIG-Bench Hard by question | 3,101/6,511 (47.63%) | 3,101/6,511 (47.63%) | +0.00 | 0 | 0 |
| Easier English | 51/200 (25.50%) | 51/200 (25.50%) | +0.00 | 1 | 1 |
| Harder English | 22/180 (12.22%) | 21/180 (11.67%) | -0.56 | 0 | 1 |
| V4 English | 32/180 (17.78%) | 35/180 (19.44%) | +1.67 | 4 | 1 |
| V3 English | 35/120 (29.17%) | 37/120 (30.83%) | +1.67 | 2 | 0 |
| Earlier suites | 290/334 (86.83%) | 280/334 (83.83%) | -2.99 | 0 | 10 |
| Formal depth checks | 160/160 (100.00%) | 160/160 (100.00%) | +0.00 | 0 | 0 |

The V6 column uses [archived results](v6_results/). These suites were evaluated previously. Gained counts V6 errors that V7 corrected. Lost counts V6 successes that V7 missed. Changes are percentage points computed before rounding.

The shared [scorer](v5_eval.py) requires a numeric reply of exactly the correct value for GSM8K and SVAMP. Units and extra text fail. English comparisons normalize case, whitespace and final punctuation. BBH normalizes case and whitespace. Formal checks ignore case.

| BBH family average | V6 | V7 |
|---|---:|---:|
| All 23 | 38.71% | 38.71% |
| 11 algorithmic families | 75.25% | 75.25% |
| Other 12 | 5.22% | 5.22% |

The family average first groups variants of logical deduction and tracking shuffled objects, then weights each family equally. The main table weights each question equally.

## Math diagnostics

| V7 errors | Wrong number | No numeric reply | Matching branch | Only wrong branches | No enabled branch |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 849 | 287 | 56 | 575 | 505 |
| SVAMP | 664 | 21 | 130 | 532 | 23 |

The first two columns split misses by the final reply. The last three split the same misses by enabled values across 1,222 integer and 360 fixed-point branches. The [diagnostic](v7_paths.py) records branch addresses during recompilation, checks the archive hash and verifies every correctness flag against the original run. Only the evaluator compares values with the reference answer after inference.

Keeping every current success and crediting every miss with a matching enabled value gives **239/1,319 (18.12%)** on GSM8K. This retrospective limit applies only to selecting among the measured branch values. It includes accidental matches and both signed and unsigned interpretations. It excludes other output modules and separate cents fields in two older percentage operations. It does not measure achievable accuracy or bound future designs.

Even under that assumption, reaching 35% would require 223 additional correct answers beyond the measured alternatives.

| V7 selected output | GSM8K correct / selected | SVAMP correct / selected |
|---|---:|---:|
| affine7 | 3/3 (100.00%) | 0/1 (0.00%) |
| chart7 | 18/158 (11.39%) | 119/458 (25.98%) |
| finance7 | 7/18 (38.89%) | 0/5 (0.00%) |
| Inherited quantity selector | 133/551 (24.14%) | 179/467 (38.33%) |
| Outside quantity selector | 5/528 (0.95%) | 0/43 (0.00%) |
| rational7 | 7/40 (17.50%) | — |
| scope7 | 1/2 (50.00%) | 10/12 (83.33%) |
| timeline7 | 9/19 (47.37%) | 7/14 (50.00%) |

Each [selected output](v7_results/paths.json) row covers the questions routed there. The rows face different problems, so the rates cannot isolate the benefit of any single circuit.

## New independent check

A separate agent wrote [50 story families](v7_blind.py) without access to the model or test data. The [evaluation script](v7_independent.py) checks for 200 distinct prompts and exactly four variants per family. Both models used the same strict numeric scorer. The families are distinct from the development generators by authorship, although individual arithmetic constructions may overlap. Related variants are correlated.

| Suite | V6 | V7 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| New stories | 24/200 (12.00%) | 27/200 (13.50%) | +1.50 | 4 | 1 |

| Model | At least one right | All four right |
|---|---:|---:|
| V6 | 8/50 | 4/50 |
| V7 | 9/50 | 5/50 |

The [stability test](v7_stability.py) resets memory and prefixes the same 200 questions with a sentence. The correct answer stays the same. Changed counts any reply change, even if both replies are wrong. Gained and lost compare each model to its own unmodified answers. These variants add no new independent problems.

| Model | Prefix | Correct | Changed | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| V6 | Please solve this problem. | 24/200 (12.00%) | 0 | 0 | 0 |
| V6 | This is exercise 731. | 0/200 (0.00%) | 182 | 0 | 24 |
| V7 | Please solve this problem. | 27/200 (13.50%) | 0 | 0 | 0 |
| V7 | This is exercise 731. | 0/200 (0.00%) | 186 | 0 | 27 |

## Repeated transfer checks

All three generators were used in V6. Their related variants are correlated. These are repeat checks, with no claim of blind generalization. The [196-item set](v7_unseen.py) includes 176 math items and 20 other tasks. The [200-item set](v7_fresh.py) and [120-item set](v7_finalblind.py) each generate four variants per story structure.

| Suite | V6 | V7 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| 196 set · all | 27/196 (13.78%) | 27/196 (13.78%) | +0.00 | 0 | 0 |
| 196 set · math | 24/176 (13.64%) | 24/176 (13.64%) | +0.00 | 0 | 0 |
| 196 set · other | 3/20 (15.00%) | 3/20 (15.00%) | +0.00 | 0 | 0 |
| 200 set · all | 20/200 (10.00%) | 32/200 (16.00%) | +6.00 | 12 | 0 |
| 120 set · all | 32/120 (26.67%) | 46/120 (38.33%) | +11.67 | 14 | 0 |
| 120 set · inventory | 14/40 (35.00%) | 20/40 (50.00%) | +15.00 | 6 | 0 |
| 120 set · units | 14/40 (35.00%) | 14/40 (35.00%) | +0.00 | 0 | 0 |
| 120 set · mixed | 4/40 (10.00%) | 12/40 (30.00%) | +20.00 | 8 | 0 |

| Story structures | V6 with ≥1 right | V7 with ≥1 right | V6 with all 4 | V7 with all 4 |
|---|---:|---:|---:|---:|
| 50 structures | 5/50 | 8/50 | 5/50 | 8/50 |
| 30 structures | 10/30 | 14/30 | 6/30 | 9/30 |

| Assigned steps in 176 math items | V6 | V7 |
|---|---:|---:|
| 2 | 4/52 (7.69%) | 4/52 (7.69%) |
| 3 | 12/88 (13.64%) | 12/88 (13.64%) |
| 4 | 8/32 (25.00%) | 8/32 (25.00%) |
| 5 | 0/4 (0.00%) | 0/4 (0.00%) |

The generator assigns the step count. A displayed equation can also be a unit conversion or a verification step, so the number of equation lines cannot establish reasoning depth.

| Control on 196 items | Math | Other | Missing reply |
|---|---:|---:|---:|
| Software rules | 0/176 (0.00%) | 0/20 (0.00%) | 28 |
| Compact V7 | 24/176 (13.64%) | 3/20 (15.00%) | 0 |
| Randomized compact V7 | 0/176 (0.00%) | 0/20 (0.00%) | 196 |

The [controls](v7_baselines.py) include a simple rule engine and dense execution of the 44,985,191-coefficient compact version. The randomized control alters weights and thresholds while preserving topology. Missing replies count as failures.

## Development and targeted checks

| Development group | V6 | V7 |
|---|---:|---:|
| balances | 84/84 (100.00%) | 84/84 (100.00%) |
| comparisons | 240/244 (98.36%) | 241/244 (98.77%) |
| concepts and words | 144/144 (100.00%) | 144/144 (100.00%) |
| conversions | 208/208 (100.00%) | 204/208 (98.08%) |
| expression chart | 39/46 (84.78%) | 45/46 (97.83%) |
| finance | 52/52 (100.00%) | 52/52 (100.00%) |
| linear constraints | 0/22 (0.00%) | 22/22 (100.00%) |
| money flows | 43/88 (48.86%) | 88/88 (100.00%) |
| pairing | 67/68 (98.53%) | 67/68 (98.53%) |
| partitions | 236/236 (100.00%) | 236/236 (100.00%) |
| prior math | 186/186 (100.00%) | 185/186 (99.46%) |
| rates | 264/264 (100.00%) | 264/264 (100.00%) |
| rational | 260/268 (97.01%) | 268/268 (100.00%) |
| rational events | 36/66 (54.55%) | 66/66 (100.00%) |
| schedules | 160/160 (100.00%) | 160/160 (100.00%) |
| scopes | 10/24 (41.67%) | 24/24 (100.00%) |
| shares | 352/352 (100.00%) | 352/352 (100.00%) |
| statement | 4/4 (100.00%) | 4/4 (100.00%) |
| stories | 60/60 (100.00%) | 60/60 (100.00%) |
| temporal reasoning | 34/142 (23.94%) | 141/142 (99.30%) |
| units and ledgers | 80/80 (100.00%) | 76/80 (95.00%) |

| Targeted probe | V6 | V7 |
|---|---:|---:|
| adjacency | 40/40 (100.00%) | 40/40 (100.00%) |
| calendar shifts | 40/40 (100.00%) | 40/40 (100.00%) |
| invented plural nouns | 37/40 (92.50%) | 37/40 (92.50%) |
| inventory | 0/40 (0.00%) | 40/40 (100.00%) |
| measurements | 40/40 (100.00%) | 40/40 (100.00%) |
| possessives | 40/40 (100.00%) | 40/40 (100.00%) |

These exercises test specific constructions. On the separate [arithmetic checks](v7_witness_check.py), V7 scored 245/245 (100.00%). The checker supported 245/245 replies including error handling. It examined 960 equations and found 0 chains with invalid arithmetic. An exact calculation can still use the wrong equation.

## Dialogue and memory

V7 matched V6 on 710/710 replies and 355/355 complete conversations in the [topic catalog](v7_results/topics.json). It also matched 30 of 30 [unscored chat transcripts](v7_results/v7-500m-chat.json). Matching wording measures preservation. It cannot establish open-ended chat quality.

The [context check](v7_results/context.json) passed 8/8 accepted probes through 3,072 tokens in one message. The engine rejected 3,073 tokens. Replies are limited to 96 tokens. V7 passed 6/6 [retention checks](v7_results/retention.json), including a run with 128 filler turns and an injected oldest-slot probe. Stored excerpts do not guarantee recall across conversations of that length.

## Resources and reproducibility

| Physical count | V6 | V7 |
|---|---:|---:|
| Synapses | 103,849,814 | 111,857,110 |
| Thresholds | 36,582,380 | 39,747,102 |
| Register links | 438,133 | 443,267 |
| Attention, copying and shifting | 359,129,673 | 347,952,521 |
| Total coefficients | 500,000,000 | 500,000,000 |
| Excerpt slots | 12,465 | 12,449 |
| Excerpt word capacity | 439,728 | 426,031 |

The full V7 weights occupy 317.9 MiB. V7 scored 36.6 correct GSM8K answers per 100 million physical coefficients. The count includes repeated memory wiring.

| V7 suite | Workers | Load (s) | Run (s) | Questions/s | Peak MiB |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 10 | 3.95 | 92.14 | 14.3 | 1871.7 |
| SVAMP | 10 | 4.30 | 49.67 | 20.1 | 1878.9 |
| BIG-Bench Hard by question | 10 | 2.56 | 418.77 | 15.5 | 1913.6 |

| Executor check | Turns | Mismatches | Sparse median ms | Dense median ms |
|---|---:|---:|---:|---:|
| Full | 44 | 0 | 263.4 | 866.5 |
| Compact | 44 | 0 | 163.2 | 168.6 |

Timings include concurrent CPU workloads. Peaks are process working-set high-water marks and may include previous suites. Throughput excludes loading. The executor check compares two ways of running the same weights. Run `py -3.12 -B v7_report.py` to regenerate this report offline.

`v6-500m.npz` SHA-256 is `f8b395b3924a4fb93022f1b05b272abb8cad84bfab00c1838117150829479e61`.

`v7-500m.npz` SHA-256 is `b4a609edad2e767fb47e64663ba33837a0638c6c8b8aad1f49b3ac586832a8af`.
