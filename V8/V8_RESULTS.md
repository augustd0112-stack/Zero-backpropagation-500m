# Zero-backpropagation-500m V8 evaluation

**GSM8K scored 183/1,319 (13.87%) for V7 and 184/1,319 (13.95%) for V8.** V8 fell short by 278 correct answers for 35% and 344 for 40%. The first count at or above 35% is 462/1,319. The first count at or above 40% is 528/1,319.

[Architecture and commands](V8.md) · [Frozen inputs](v8_results/freeze.json) · [Evaluation logs](v8_results/)

## New independent evaluation

An independent author wrote [160 new tests](v8_sealed.py) without reading project files or prior evaluations. The [scoring code](v8_external.py) was fixed before these results were available. Each test starts a clean session. Only the final answer is scored. Math requires exact numeric equality. Yes/no and unknown labels must be the first word. Other expected phrases must occur with word boundaries. The strict columns require the entire normalized answer to match, with numeric equality for math. A phrase can also occur in an incorrect reply, so both measures are reported.

| Area | V7 | V8 | Strict V7 | Strict V8 |
|---|---:|---:|---:|---:|
| Logic | 3/40 (7.50%) | 13/40 (32.50%) | 3/40 (7.50%) | 13/40 (32.50%) |
| Language | 5/40 (12.50%) | 12/40 (30.00%) | 5/40 (12.50%) | 12/40 (30.00%) |
| Memory | 15/40 (37.50%) | 16/40 (40.00%) | 4/40 (10.00%) | 4/40 (10.00%) |
| Math | 14/40 (35.00%) | 14/40 (35.00%) | 14/40 (35.00%) | 14/40 (35.00%) |
| All | 37/160 (23.12%) | 55/160 (34.38%) | 26/160 (16.25%) | 43/160 (26.88%) |

Each area has 40 cases. These are small authored samples, and several problems share a structure. The [transcripts](v8_results/external.json) contain the unedited replies. No independent item was used to modify V8.

## Full models

| Suite | V7 | V8 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 183/1,319 (13.87%) | 184/1,319 (13.95%) | +0.08 | 1 | 0 |
| SVAMP | 315/1,000 (31.50%) | 316/1,000 (31.60%) | +0.10 | 5 | 4 |
| BIG-Bench Hard by question | 3,101/6,511 (47.63%) | 3,101/6,511 (47.63%) | +0.00 | 0 | 0 |
| Easier English | 51/200 (25.50%) | 60/200 (30.00%) | +4.50 | 9 | 0 |
| Harder English | 21/180 (11.67%) | 21/180 (11.67%) | +0.00 | 1 | 1 |
| V4 English | 35/180 (19.44%) | 36/180 (20.00%) | +0.56 | 2 | 1 |
| V3 English | 37/120 (30.83%) | 39/120 (32.50%) | +1.67 | 2 | 0 |
| Earlier suites | 280/334 (83.83%) | 284/334 (85.03%) | +1.20 | 4 | 0 |
| Formal depth checks | 160/160 (100.00%) | 152/160 (95.00%) | -5.00 | 0 | 8 |

The V7 column uses [archived results](v7_results/). These suites were evaluated previously. Gained counts V7 errors that V8 corrected. Lost counts V7 successes that V8 missed. Changes are percentage points computed before rounding.

The shared [scorer](v5_eval.py) requires a numeric reply of exactly the correct value for GSM8K and SVAMP. Units and extra text fail. English comparisons normalize case, whitespace and final punctuation. BBH normalizes case and whitespace. Formal checks ignore case.

| BBH family average | V7 | V8 |
|---|---:|---:|
| All 23 | 38.71% | 38.71% |
| 11 algorithmic families | 75.25% | 75.25% |
| Other 12 | 5.22% | 5.22% |

The family average first groups variants of logical deduction and tracking shuffled objects, then weights each family equally. The main table weights each question equally.

## Math diagnostics

| V8 errors | Wrong number | No numeric reply | Matching branch | Only wrong branches | No enabled branch |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 848 | 287 | 56 | 574 | 505 |
| SVAMP | 663 | 21 | 129 | 532 | 23 |

The first two columns split misses by the final reply. The last three split the same misses by enabled values across 1,260 integer and 360 fixed-point branches. The [diagnostic](v8_paths.py) records branch addresses during recompilation, checks the archive hash and verifies every correctness flag against the original run. Only the evaluator compares values with the reference answer after inference.

Keeping every current success and crediting every miss with a matching enabled value gives **240/1,319 (18.20%)** on GSM8K. This retrospective limit applies only to selecting among the measured branch values. It includes accidental matches and both signed and unsigned interpretations. It excludes other output modules and separate cents fields in two older percentage operations. It does not measure achievable accuracy or bound future designs.

Even under that assumption, reaching 35% would require 222 additional correct answers beyond the measured alternatives.

| V8 selected output | GSM8K correct / selected | SVAMP correct / selected |
|---|---:|---:|
| affine7 | 3/3 (100.00%) | 0/1 (0.00%) |
| chart7 | 18/156 (11.54%) | 90/413 (21.79%) |
| finance7 | 7/18 (38.89%) | 0/5 (0.00%) |
| focus8 | 0/2 (0.00%) | 43/63 (68.25%) |
| Inherited quantity selector | 134/551 (24.32%) | 166/449 (36.97%) |
| Outside quantity selector | 5/528 (0.95%) | 0/43 (0.00%) |
| rational7 | 7/40 (17.50%) | — |
| scope7 | 1/2 (50.00%) | 10/12 (83.33%) |
| timeline7 | 9/19 (47.37%) | 7/14 (50.00%) |

Each [selected output](v8_results/paths.json) row covers the questions routed there. The rows face different problems, so the rates cannot isolate the benefit of any single circuit.

## Prior independent stories and robustness

V7 used this same set. A separate agent originally wrote [50 story families](v8_blind.py) without access to the model or test data. The [evaluation script](v8_independent.py) checks for 200 distinct prompts and exactly four variants per family. Both models used the same strict numeric scorer. The families are distinct from the development generators by authorship, although individual arithmetic constructions may overlap. Related variants are correlated.

| Suite | V7 | V8 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| V7 comparison stories | 27/200 (13.50%) | 26/200 (13.00%) | -0.50 | 0 | 1 |

| Model | At least one right | All four right |
|---|---:|---:|
| V7 | 9/50 | 5/50 |
| V8 | 9/50 | 5/50 |

The [stability test](v8_stability.py) resets memory and prefixes the same 200 questions with a sentence. The correct answer stays the same. Changed counts any reply change, even if both replies are wrong. Gained and lost compare each model to its own unmodified answers. These variants add no new independent problems.

| Model | Prefix | Correct | Changed | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| V7 | Please solve this problem. | 27/200 (13.50%) | 0 | 0 | 0 |
| V7 | This is exercise 731. | 0/200 (0.00%) | 186 | 0 | 27 |
| V8 | Please solve this problem. | 26/200 (13.00%) | 0 | 0 | 0 |
| V8 | This is exercise 731. | 26/200 (13.00%) | 7 | 0 | 0 |

## Repeated transfer checks

All three generators were used in V7. Their related variants are correlated. These are repeat checks, with no claim of blind generalization. The [196-item set](v8_unseen.py) includes 176 math items and 20 other tasks. The [200-item set](v8_fresh.py) and [120-item set](v8_finalblind.py) each generate four variants per story structure.

| Suite | V7 | V8 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| 196 set · all | 27/196 (13.78%) | 27/196 (13.78%) | +0.00 | 0 | 0 |
| 196 set · math | 24/176 (13.64%) | 24/176 (13.64%) | +0.00 | 0 | 0 |
| 196 set · other | 3/20 (15.00%) | 3/20 (15.00%) | +0.00 | 0 | 0 |
| 200 set · all | 32/200 (16.00%) | 32/200 (16.00%) | +0.00 | 0 | 0 |
| 120 set · all | 46/120 (38.33%) | 44/120 (36.67%) | -1.67 | 0 | 2 |
| 120 set · inventory | 20/40 (50.00%) | 20/40 (50.00%) | +0.00 | 0 | 0 |
| 120 set · units | 14/40 (35.00%) | 12/40 (30.00%) | -5.00 | 0 | 2 |
| 120 set · mixed | 12/40 (30.00%) | 12/40 (30.00%) | +0.00 | 0 | 0 |

| Story structures | V7 with ≥1 right | V8 with ≥1 right | V7 with all 4 | V8 with all 4 |
|---|---:|---:|---:|---:|
| 50 structures | 8/50 | 8/50 | 8/50 | 8/50 |
| 30 structures | 14/30 | 14/30 | 9/30 | 8/30 |

| Assigned steps in 176 math items | V7 | V8 |
|---|---:|---:|
| 2 | 4/52 (7.69%) | 4/52 (7.69%) |
| 3 | 12/88 (13.64%) | 12/88 (13.64%) |
| 4 | 8/32 (25.00%) | 8/32 (25.00%) |
| 5 | 0/4 (0.00%) | 0/4 (0.00%) |

The generator assigns the step count. A displayed equation can also be a unit conversion or a verification step, so the number of equation lines cannot establish reasoning depth.

| Control on 196 items | Math | Other | Missing reply |
|---|---:|---:|---:|
| Software rules | 0/176 (0.00%) | 0/20 (0.00%) | 28 |
| Compact V8 | 24/176 (13.64%) | 3/20 (15.00%) | 0 |
| Randomized compact V8 | 0/176 (0.00%) | 0/20 (0.00%) | 196 |

The [controls](v8_baselines.py) include a simple rule engine and dense execution of the 49,293,669-coefficient compact version. The randomized control alters weights and thresholds while preserving topology. Missing replies count as failures.

## Development and targeted checks

These prompts were written while developing the circuits. They test supported constructions directly. The conversation, logic and language additions use a case-insensitive whole-phrase check for the final answer. Numeric replies are compared by value. Development pass rates can be much higher than independent scores.

| Development group | V7 | V8 |
|---|---:|---:|
| balances | 84/84 (100.00%) | 84/84 (100.00%) |
| comparisons | 241/244 (98.77%) | 241/244 (98.77%) |
| concept reasoning | 46/262 (17.56%) | 262/262 (100.00%) |
| concepts and words | 144/144 (100.00%) | 144/144 (100.00%) |
| conversational memory | 28/111 (25.23%) | 108/111 (97.30%) |
| conversions | 204/208 (98.08%) | 204/208 (98.08%) |
| expression chart | 45/46 (97.83%) | 45/46 (97.83%) |
| finance | 52/52 (100.00%) | 52/52 (100.00%) |
| focused quantities | 30/72 (41.67%) | 72/72 (100.00%) |
| inference | 136/533 (25.52%) | 533/533 (100.00%) |
| linear constraints | 22/22 (100.00%) | 22/22 (100.00%) |
| money flows | 88/88 (100.00%) | 88/88 (100.00%) |
| numeric dialogue | 0/60 (0.00%) | 60/60 (100.00%) |
| pairing | 67/68 (98.53%) | 67/68 (98.53%) |
| partitions | 236/236 (100.00%) | 236/236 (100.00%) |
| prior math | 185/186 (99.46%) | 185/186 (99.46%) |
| rates | 264/264 (100.00%) | 264/264 (100.00%) |
| rational | 268/268 (100.00%) | 268/268 (100.00%) |
| rational events | 66/66 (100.00%) | 66/66 (100.00%) |
| schedules | 160/160 (100.00%) | 160/160 (100.00%) |
| scopes | 24/24 (100.00%) | 24/24 (100.00%) |
| shares | 352/352 (100.00%) | 352/352 (100.00%) |
| statement | 4/4 (100.00%) | 4/4 (100.00%) |
| stories | 60/60 (100.00%) | 60/60 (100.00%) |
| temporal reasoning | 141/142 (99.30%) | 141/142 (99.30%) |
| units and ledgers | 76/80 (95.00%) | 72/80 (90.00%) |

| Targeted probe | V7 | V8 |
|---|---:|---:|
| adjacency | 40/40 (100.00%) | 40/40 (100.00%) |
| calendar shifts | 40/40 (100.00%) | 40/40 (100.00%) |
| invented plural nouns | 37/40 (92.50%) | 40/40 (100.00%) |
| inventory | 40/40 (100.00%) | 40/40 (100.00%) |
| measurements | 40/40 (100.00%) | 40/40 (100.00%) |
| possessives | 40/40 (100.00%) | 40/40 (100.00%) |

These exercises test specific constructions. On the separate [arithmetic checks](v8_witness_check.py), V8 scored 245/245 (100.00%). The checker supported 245/245 replies including error handling. It examined 960 equations and found 0 chains with invalid arithmetic. An exact calculation can still use the wrong equation.

## Dialogue and memory

V8 matched V7 on 710/710 replies and 355/355 complete conversations in the [topic catalog](v8_results/topics.json). It also matched 26 of 30 [unscored chat transcripts](v8_results/v8-500m-chat.json). Matching wording measures preservation. It cannot establish open-ended chat quality.

The [context check](v8_results/context.json) passed 12/12 accepted probes through 8,192 tokens in one message. The engine rejected 8,193 tokens. Replies are limited to 96 tokens. V8 passed 6/6 [retention checks](v8_results/retention.json), including a run with 128 filler turns and an injected oldest-slot probe. Stored excerpts do not guarantee recall across conversations of that length.

## Resources and reproducibility

| Physical count | V7 | V8 |
|---|---:|---:|
| Synapses | 111,857,110 | 115,099,975 |
| Thresholds | 39,747,102 | 40,801,539 |
| Register links | 443,267 | 454,318 |
| Attention, copying and shifting | 347,952,521 | 343,644,168 |
| Total coefficients | 500,000,000 | 500,000,000 |
| Excerpt slots | 12,449 | 11,736 |
| Excerpt word capacity | 426,031 | 420,773 |

The full V8 weights occupy 326.7 MiB. V8 scored 36.8 correct GSM8K answers per 100 million physical coefficients. The count includes repeated memory wiring.

| V8 suite | Workers | Load (s) | Run (s) | Questions/s | Peak MiB |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 10 | 4.11 | 134.32 | 9.8 | 1921.9 |
| SVAMP | 10 | 8.95 | 68.21 | 14.7 | 1928.2 |
| BIG-Bench Hard by question | 10 | 3.24 | 911.09 | 7.1 | 1958.7 |

| Executor check | Turns | Mismatches | Sparse median ms | Dense median ms |
|---|---:|---:|---:|---:|
| Full | 44 | 0 | 469.4 | 1324.1 |
| Compact | 44 | 0 | 244.8 | 300.8 |

These evaluation jobs ran the frozen CPU reference. The [R9700 tests](v8_results/RADEON.md) compare the separate accelerated executor using identical V8 weights. The large suite runs overlapped, and a two-logical-processor affinity limit was applied partway through BBH. Worker count is the number of software threads. These timings cannot establish a speed difference between model versions.

Timings include concurrent CPU workloads. Peaks are process working-set high-water marks and may include previous suites. Throughput excludes loading. The executor check compares two ways of running the same weights. Run `py -3.12 -B v8_report.py` to regenerate this report offline.

`v7-500m.npz` SHA-256 is `b4a609edad2e767fb47e64663ba33837a0638c6c8b8aad1f49b3ac586832a8af`.

`v8-500m.npz` SHA-256 is `f3481c345368b1ba70f478ab11e995cc5216b34e3ebff97c121c9e3bae9cedf9`.
