# Zero-backpropagation-500m V6 evaluation

**GSM8K went from 54/1,319 (4.09%) to 161/1,319 (12.21%).** The 40% target requires 528 correct answers. It fell 367 correct answers short. See the [architecture and commands](V6.md), [frozen input hashes](v6_results/freeze.json) and [evaluation logs](v6_results/).

## Full models

| Architecture | GSM8K | SVAMP | BBH | Earlier suites |
|---|---:|---:|---:|---:|
| V5 | 54/1,319 (4.09%) | 257/1,000 (25.70%) | 3,101/6,511 (47.63%) | 294/334 (88.02%) |
| V6 build 1 | 117/1,319 (8.87%) | 308/1,000 (30.80%) | 3,101/6,511 (47.63%) | 290/334 (86.83%) |
| V6 build 2 | 155/1,319 (11.75%) | 327/1,000 (32.70%) | 3,101/6,511 (47.63%) | 288/334 (86.23%) |
| V6 build 3 | 160/1,319 (12.13%) | 325/1,000 (32.50%) | 3,101/6,511 (47.63%) | 288/334 (86.23%) |
| V6 build 4 | 161/1,319 (12.21%) | 326/1,000 (32.60%) | 3,101/6,511 (47.63%) | 290/334 (86.83%) |

All five models use 500 million physical coefficients. The first V6 build expanded English arithmetic, share and rate calculations, and the concept hierarchy. The second added comparison graphs, financial and partition circuits, and unit tracking. The third added type matching for receipts, scheduling and fractional conversions. The fourth adds ordered transaction ledgers and dimensional conversion. The [earlier summaries](v6_results/experiments.json) identify the three previous V6 archives by digest. Repeated public scores informed the direction of work. They are unsuitable as blind estimates.

| Suite | V5 | V6 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 54/1,319 (4.09%) | 161/1,319 (12.21%) | +8.11 | 119 | 12 |
| SVAMP | 257/1,000 (25.70%) | 326/1,000 (32.60%) | +6.90 | 85 | 16 |
| BIG-Bench Hard by question | 3,101/6,511 (47.63%) | 3,101/6,511 (47.63%) | +0.00 | 0 | 0 |
| V5 easier English | 48/200 (24.00%) | 51/200 (25.50%) | +1.50 | 3 | 0 |
| V5 harder English | 15/180 (8.33%) | 22/180 (12.22%) | +3.89 | 8 | 1 |
| V4 English | 22/180 (12.22%) | 32/180 (17.78%) | +5.56 | 10 | 0 |
| V3 English | 26/120 (21.67%) | 35/120 (29.17%) | +7.50 | 10 | 1 |
| Earlier suites | 294/334 (88.02%) | 290/334 (86.83%) | -1.20 | 0 | 4 |
| Formal depth checks | 160/160 (100.00%) | 160/160 (100.00%) | +0.00 | 0 | 0 |

Gained and lost count individual questions that changed from wrong to right or from right to wrong. The public and inherited suites are repeat evaluations. V5 comes from its archived run. Each row uses the same inputs and scoring convention for both models. A higher total can hide regressions. Scores across suites are kept separate.

The [V5 scorer](v5_eval.py) requires an entirely numeric reply with the exact value on GSM8K and SVAMP. Units and extra text fail. The English tests normalize capitalization, spacing and final punctuation. BBH normalizes case and whitespace. Formal checks ignore case. Calculation traces are scored separately.

| V6 | Wrong number | No numeric reply | 2+ equation lines | Correct among these |
|---|---:|---:|---:|---:|
| GSM8K test | 831 | 327 | 682 | 156 |
| SVAMP | 651 | 23 | 614 | 129 |

A valid arithmetic step can follow an incorrect interpretation of the story. The number of displayed equations can include unit conversions and checks, so it cannot establish reasoning depth.

| BBH family average | V5 | V6 |
|---|---:|---:|
| All 23 | 38.71% | 38.71% |
| 11 algorithmic families | 75.25% | 75.25% |
| Other 12 | 5.22% | 5.22% |

The BBH family score first averages the variants of logical deduction and tracking shuffled objects. It then gives each family equal weight. The main table gives each question equal weight.

## Transfer and controls

The [fourth build test](v6_finalblind.py) was created by an agent with no access to the model, test prompts or scores after this model revision was fixed. It deliberately emphasizes inventory and units. Each family has four related variants. Labels and scores were kept out of model construction. This targeted test has a different distribution from GSM8K.

| Suite | V5 | V6 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| All 120 | 16/120 (13.33%) | 32/120 (26.67%) | +13.33 | 16 | 0 |
| Inventory | 8/40 (20.00%) | 14/40 (35.00%) | +15.00 | 6 | 0 |
| Units | 8/40 (20.00%) | 14/40 (35.00%) | +15.00 | 6 | 0 |
| Mixed | 0/40 (0.00%) | 4/40 (10.00%) | +10.00 | 4 | 0 |

A separate agent wrote a [second transfer suite](v6_fresh.py) after the third compiler revision was complete. It received no prior questions, model source or measurements. We pinned the generator and both model hashes before scoring. This fourth run reuses the suite. Each of 50 story structures has four numerical variants. The four variants are correlated. The set is small and its difficulty may differ from GSM8K.

| Suite | V5 | V6 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| Second transfer set | 4/200 (2.00%) | 20/200 (10.00%) | +8.00 | 16 | 0 |

| Template coverage | V5 | V6 |
|---|---:|---:|
| At least one variant right | 1/50 | 5/50 |
| All four right | 1/50 | 5/50 |

A separate author generated the transfer set. It was held out for the first V6 freeze only. Later builds reuse this set. The 176 math questions share 44 templates, each with four variants. The other 20 items cover knowledge, vocabulary, logic and memory. Treat these as correlated probes.

| Suite | V5 | V6 | Change in points | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| Transfer math | 8/176 (4.55%) | 24/176 (13.64%) | +9.09 | 16 | 0 |
| Other transfer | 3/20 (15.00%) | 3/20 (15.00%) | +0.00 | 0 | 0 |

| Assigned math depth | V5 | V6 |
|---|---:|---:|
| 2 | 4/52 (7.69%) | 4/52 (7.69%) |
| 3 | 4/88 (4.55%) | 12/88 (13.64%) |
| 4 | 0/32 (0.00%) | 8/32 (25.00%) |
| 5 | 0/4 (0.00%) | 0/4 (0.00%) |

| Transfer control | Math | Other | Missing or invalid |
|---|---:|---:|---:|
| Simple software rules | 0/176 (0.00%) | 0/20 (0.00%) | 28 |
| Compact V6 | 24/176 (13.64%) | 3/20 (15.00%) | 0 |
| Randomized compact V6 | 0/176 (0.00%) | 0/20 (0.00%) | 196 |

The [controls](v6_baselines.py) include a single-operation heuristic with basic retrieval and a dense execution of the 33,808,101-coefficient compact build. The randomized control changes signs and gate thresholds while preserving topology. Invalid outputs count as failures.

## Where the math fails

The [diagnostic](v6_paths.py) identified 993 integer and 275 fixed-point input branches of the quantity selector. It recovered their addresses by observing a compilation that produced exactly the same archive hash. For each question, the network made its normal prediction first. Only the evaluator compared the enabled quantities in that pass against the label. The diagnostic stores counts only.

| V6 misses | Matching alternative | Only wrong alternatives | No active quantity |
|---|---:|---:|---:|
| GSM8K | 56 | 540 | 562 |
| SVAMP | 106 | 534 | 34 |

Even if all current successes were kept and every available matching quantity were selected, the count would be at most 217/1319 (16.45%) on this run. This is a retrospective limit for choosing among those already enabled candidate values only. It excludes other modules and separate cent fields of two older percentage operations. It counts accidental matches, disregards output priority and allows either signed or unsigned interpretation of the same 32 bits. It is neither a measured model score nor a bound on different circuits or future designs. See the [aggregate counts](v6_results/paths.json).

Reaching 40% would still require 311 additional correct answers beyond this limit. The missing capability is generating the right quantity relationships from new wording. For example, in the third build before the [current checks](v6_results/examples.json), distributing six items per neighbor from an initial stock of 97 produced 97 × 6 − 7 instead of 97 − 6 × 7.

## Development and targeted checks

| Development group | V5 | V6 |
|---|---:|---:|
| balances | 16/84 (19.05%) | 84/84 (100.00%) |
| comparisons | 51/244 (20.90%) | 240/244 (98.36%) |
| concepts and words | 0/144 (0.00%) | 144/144 (100.00%) |
| conversions | 48/208 (23.08%) | 208/208 (100.00%) |
| finance | 5/52 (9.62%) | 52/52 (100.00%) |
| pairing | 24/68 (35.29%) | 67/68 (98.53%) |
| partitions | 8/236 (3.39%) | 236/236 (100.00%) |
| prior math | 186/186 (100.00%) | 186/186 (100.00%) |
| rates | 54/264 (20.45%) | 264/264 (100.00%) |
| rational | 13/268 (4.85%) | 260/268 (97.01%) |
| schedules | 5/160 (3.12%) | 160/160 (100.00%) |
| shares | 134/352 (38.07%) | 352/352 (100.00%) |
| statement | 4/4 (100.00%) | 4/4 (100.00%) |
| stories | 24/60 (40.00%) | 60/60 (100.00%) |
| units and ledgers | 36/80 (45.00%) | 80/80 (100.00%) |

| Targeted probe | V5 | V6 |
|---|---:|---:|
| adjacency | 40/40 | 40/40 |
| calendar shifts | 40/40 | 40/40 |
| invented plural nouns | 37/40 | 37/40 |
| inventory | 2/40 | 0/40 |
| measurements | 40/40 | 40/40 |
| possessives | 40/40 | 40/40 |

These exercises target particular constructions. Their scores do not estimate open-ended accuracy. On the separate [arithmetic checks](v6_witness_check.py), V6 scored 245/245 (100.00%). The trace checker supported 245/245 replies including error handling. It examined 960 equations and found 0 chains with invalid arithmetic.

## Dialogue and memory

On the authored topic catalog, V6 matched V5 on 708/710 replies and 354/355 whole conversations. The [chat log](v6_results/v6-500m-chat.json) has 30 unscored sessions. V6 matched the full V5 transcript on 30 of them. Matching wording measures preservation. Open-ended dialogue quality and broad factual accuracy remain unverified.

The [context check](v6_results/context.json) passed 8/8 accepted probes through 3,072 tokens in one message. The engine rejected 3,073 tokens. The answer limit is 96 tokens. V6 passed 6/6 [retention checks](v6_results/retention.json). These include 128 filler turns and a separate injected oldest-slot probe. The 12,465 excerpt slots do not establish reliable recall across that many real exchanges.

## Cost and reproducibility

The full model counts 103,849,814 synapses, 36,582,380 thresholds, 438,133 register links and 359,129,673 attention, copying and shifting coefficients. Total physical coefficients are **500,000,000**. The archive is 294.4 MiB. On GSM8K this gives 32.2 correct answers per 100 million physical coefficients. This accounting includes repeated memory wiring.

| V6 suite | Workers | Load (s) | Run (s) | Questions/s | Peak MiB |
|---|---:|---:|---:|---:|---:|
| GSM8K test | 10 | 3.06 | 58.62 | 22.5 | 1748.2 |
| SVAMP | 10 | 5.26 | 31.21 | 32.0 | 1748.2 |
| BIG-Bench Hard by question | 10 | 2.59 | 314.49 | 20.7 | 1800.9 |

| Executor check | Turns | Mismatches | Sparse median ms | Dense median ms |
|---|---:|---:|---:|---:|
| Full | 44 | 0 | 151.8 | 603.9 |
| Compact | 44 | 0 | 38.7 | 39.9 |

These CPU timings include concurrent workloads. Peaks are process working-set high-water marks and may include previous suites. Throughput excludes model loading. The executor check compares two ways of running the same weights. Regenerate this report offline with `py -3.12 -B v6_report.py`.

Full V6 archive SHA-256 is `f8b395b3924a4fb93022f1b05b272abb8cad84bfab00c1838117150829479e61`.
