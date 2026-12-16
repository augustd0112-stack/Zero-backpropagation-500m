# V6 word problem coverage

This post-freeze analysis pairs the full V5 and V6 archives by question index. Gained means V6 alone got the question right. Lost means V5 alone got it right. Each V6 miss falls into one of two groups. Wrong number means the full reply was numeric. No number includes text, empty replies and errors.

The count of numeric literals ignores spelled-out numbers. A grouped thousands value or decimal counts once. A written numeric fraction counts twice. The language cues overlap. They describe wording and can be ambiguous. For instance, an ordinal can trigger the fraction cue. Counts of literals and cues cannot establish which operations a problem requires or why an answer failed.

The evaluator counts displayed V6 lines containing an equals sign surrounded by spaces. Several lines can come from scaling a currency amount or checking a result. A high count does not establish independent reasoning steps or a valid derivation. V5 did not archive this counter. Treat small subgroups as descriptive only.

## GSM8K

V5 answered 54/1319 correctly (4.09%). V6 answered 161/1319 correctly (12.21%). V6 gained 119 answers and lost 12. Of 1158 misses, 831 (71.76%) were incorrect numeric answers and 327 lacked a numeric answer. The largest number of misses occurred among questions with 3 numeric literals (311 misses in 368 questions).

V6 emitted two or more equation lines on 682/1319 questions. It got 156 of these right (22.87%) and 526 wrong.

### Explicit numbers

| Literals | N | V5 correct | V6 correct | V6 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 23 | 1 | 1 | 4.35% | 0 | 0 | 22 | 17 | 5 | 8 | 1 |
| 1 | 107 | 3 | 19 | 17.76% | 17 | 1 | 88 | 61 | 27 | 62 | 19 |
| 2 | 257 | 15 | 45 | 17.51% | 34 | 4 | 212 | 164 | 48 | 150 | 45 |
| 3 | 368 | 23 | 57 | 15.49% | 40 | 6 | 311 | 235 | 76 | 230 | 56 |
| 4 | 271 | 9 | 24 | 8.86% | 15 | 0 | 247 | 182 | 65 | 150 | 22 |
| 5 | 148 | 2 | 8 | 5.41% | 7 | 1 | 140 | 86 | 54 | 53 | 8 |
| 6 | 91 | 0 | 5 | 5.49% | 5 | 0 | 86 | 56 | 30 | 29 | 5 |
| 7 | 25 | 0 | 1 | 4.00% | 1 | 0 | 24 | 12 | 12 | 0 | 0 |
| 8 | 13 | 0 | 0 | 0.00% | 0 | 0 | 13 | 7 | 6 | 0 | 0 |
| 9 | 9 | 1 | 1 | 11.11% | 0 | 0 | 8 | 7 | 1 | 0 | 0 |
| 10 | 3 | 0 | 0 | 0.00% | 0 | 0 | 3 | 1 | 2 | 0 | 0 |
| 11 | 2 | 0 | 0 | 0.00% | 0 | 0 | 2 | 2 | 0 | 0 | 0 |
| 12 | 1 | 0 | 0 | 0.00% | 0 | 0 | 1 | 0 | 1 | 0 | 0 |
| 13 | 1 | 0 | 0 | 0.00% | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| All | 1319 | 54 | 161 | 12.21% | 119 | 12 | 1158 | 831 | 327 | 682 | 156 |

### Overlapping language cues

| Cue | N | V5 correct | V6 correct | V6 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Percent | 183 | 8 | 17 | 9.29% | 10 | 1 | 166 | 105 | 61 | 76 | 17 |
| Fraction | 331 | 5 | 36 | 10.88% | 34 | 3 | 295 | 174 | 121 | 122 | 36 |
| Money | 423 | 17 | 53 | 12.53% | 38 | 2 | 370 | 282 | 88 | 211 | 49 |
| Rate | 701 | 21 | 59 | 8.42% | 45 | 7 | 642 | 490 | 152 | 379 | 55 |
| Multiples | 328 | 6 | 38 | 11.59% | 33 | 1 | 290 | 181 | 109 | 127 | 36 |
| Comparison | 358 | 10 | 44 | 12.29% | 35 | 1 | 314 | 208 | 106 | 167 | 43 |
| Remainder | 210 | 13 | 30 | 14.29% | 20 | 3 | 180 | 141 | 39 | 110 | 29 |
| Decimal | 127 | 3 | 10 | 7.87% | 8 | 1 | 117 | 74 | 43 | 31 | 8 |
| No cue above | 72 | 3 | 8 | 11.11% | 5 | 0 | 64 | 43 | 21 | 42 | 8 |

### V6 equation display

| Lines | N | Correct | Accuracy | Wrong number | No number |
|---|---:|---:|---:|---:|---:|
| 0 | 590 | 5 | 0.85% | 258 | 327 |
| 1 | 47 | 0 | 0.00% | 47 | 0 |
| 2+ | 682 | 156 | 22.87% | 526 | 0 |

## SVAMP

V5 answered 257/1000 correctly (25.70%). V6 answered 326/1000 correctly (32.60%). V6 gained 85 answers and lost 16. Of 674 misses, 651 (96.59%) were incorrect numeric answers and 23 lacked a numeric answer. The largest number of misses occurred among questions with 3 numeric literals (390 misses in 491 questions).

V6 emitted two or more equation lines on 614/1000 questions. It got 129 of these right (21.01%) and 485 wrong.

### Explicit numbers

| Literals | N | V5 correct | V6 correct | V6 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 351 | 181 | 211 | 60.11% | 33 | 3 | 140 | 136 | 4 | 37 | 25 |
| 3 | 491 | 58 | 101 | 20.57% | 51 | 8 | 390 | 377 | 13 | 432 | 90 |
| 4 | 155 | 17 | 13 | 8.39% | 1 | 5 | 142 | 137 | 5 | 143 | 13 |
| 5 | 3 | 1 | 1 | 33.33% | 0 | 0 | 2 | 1 | 1 | 2 | 1 |
| All | 1000 | 257 | 326 | 32.60% | 85 | 16 | 674 | 651 | 23 | 614 | 129 |

### Overlapping language cues

| Cue | N | V5 correct | V6 correct | V6 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Percent | 0 | 0 | 0 | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fraction | 4 | 0 | 0 | 0.00% | 0 | 0 | 4 | 0 | 4 | 0 | 0 |
| Money | 88 | 17 | 23 | 26.14% | 7 | 1 | 65 | 64 | 1 | 57 | 7 |
| Rate | 297 | 76 | 105 | 35.35% | 30 | 1 | 192 | 189 | 3 | 187 | 43 |
| Multiples | 6 | 0 | 0 | 0.00% | 0 | 0 | 6 | 1 | 5 | 0 | 0 |
| Comparison | 448 | 77 | 122 | 27.23% | 51 | 6 | 326 | 316 | 10 | 290 | 42 |
| Remainder | 178 | 72 | 75 | 42.13% | 9 | 6 | 103 | 101 | 2 | 99 | 33 |
| Decimal | 0 | 0 | 0 | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| No cue above | 144 | 38 | 45 | 31.25% | 9 | 2 | 99 | 91 | 8 | 80 | 24 |

### V6 equation display

| Lines | N | Correct | Accuracy | Wrong number | No number |
|---|---:|---:|---:|---:|---:|
| 0 | 75 | 9 | 12.00% | 43 | 23 |
| 1 | 311 | 188 | 60.45% | 123 | 0 |
| 2+ | 614 | 129 | 21.01% | 485 | 0 |

## Reproduction

Run `py -3.12 -B v6_coverage.py` from the project root after both suites have been cached. The [diagnostic](../v6_coverage.py) uses [V5 loading and checksum checks](../v5_eval.py) and the stored correctness flags in [V5](../v5_results/) and [V6](./). The model hashes in the result files must match their respective freeze records. This analysis leaves the compiler, weights and scores unchanged.
