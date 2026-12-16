# V7 word problem coverage

This post-freeze analysis pairs the full V6 and V7 archives by question index. Gained means V7 alone got the question right. Lost means V6 alone got it right. Each V7 miss falls into one of two groups. Wrong number means the full reply was numeric. No number includes text, empty replies and errors.

The count of numeric literals ignores spelled-out numbers. A grouped thousands value or decimal counts once. A written numeric fraction counts twice. The language cues overlap. They describe wording and can be ambiguous. For instance, an ordinal can trigger the fraction cue. Counts of literals and cues cannot establish which operations a problem requires or why an answer failed.

The evaluator counts displayed V7 lines containing an equals sign surrounded by spaces. Several lines can come from scaling a currency amount or checking a result. A high count does not establish independent reasoning steps or a valid derivation. Only V7 counters are shown here. Treat small subgroups as descriptive only.

## GSM8K

V6 answered 161/1319 correctly (12.21%). V7 answered 183/1319 correctly (13.87%). V7 gained 26 answers and lost 4. Of 1136 misses, 849 (74.74%) were incorrect numeric answers and 287 lacked a numeric answer. The largest number of misses occurred among questions with 3 numeric literals (301 misses in 368 questions).

V7 emitted two or more equation lines on 698/1319 questions. It got 171 of these right (24.50%) and 527 wrong.

### Explicit numbers

| Literals | N | V6 correct | V7 correct | V7 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 23 | 1 | 1 | 4.35% | 0 | 0 | 22 | 19 | 3 | 10 | 1 |
| 1 | 107 | 19 | 22 | 20.56% | 3 | 0 | 85 | 61 | 24 | 59 | 21 |
| 2 | 257 | 45 | 48 | 18.68% | 4 | 1 | 209 | 171 | 38 | 151 | 45 |
| 3 | 368 | 57 | 67 | 18.21% | 12 | 2 | 301 | 234 | 67 | 234 | 64 |
| 4 | 271 | 24 | 29 | 10.70% | 5 | 0 | 242 | 182 | 60 | 153 | 27 |
| 5 | 148 | 8 | 9 | 6.08% | 2 | 1 | 139 | 94 | 45 | 62 | 9 |
| 6 | 91 | 5 | 5 | 5.49% | 0 | 0 | 86 | 57 | 29 | 29 | 4 |
| 7 | 25 | 1 | 1 | 4.00% | 0 | 0 | 24 | 13 | 11 | 0 | 0 |
| 8 | 13 | 0 | 0 | 0.00% | 0 | 0 | 13 | 7 | 6 | 0 | 0 |
| 9 | 9 | 1 | 1 | 11.11% | 0 | 0 | 8 | 7 | 1 | 0 | 0 |
| 10 | 3 | 0 | 0 | 0.00% | 0 | 0 | 3 | 1 | 2 | 0 | 0 |
| 11 | 2 | 0 | 0 | 0.00% | 0 | 0 | 2 | 2 | 0 | 0 | 0 |
| 12 | 1 | 0 | 0 | 0.00% | 0 | 0 | 1 | 0 | 1 | 0 | 0 |
| 13 | 1 | 0 | 0 | 0.00% | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| All | 1319 | 161 | 183 | 13.87% | 26 | 4 | 1136 | 849 | 287 | 698 | 171 |

### Overlapping language cues

| Cue | N | V6 correct | V7 correct | V7 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Percent | 183 | 17 | 18 | 9.84% | 1 | 0 | 165 | 108 | 57 | 75 | 17 |
| Fraction | 331 | 36 | 39 | 11.78% | 4 | 1 | 292 | 187 | 105 | 115 | 33 |
| Money | 423 | 53 | 57 | 13.48% | 4 | 0 | 366 | 285 | 81 | 216 | 52 |
| Rate | 701 | 59 | 72 | 10.27% | 14 | 1 | 629 | 490 | 139 | 393 | 67 |
| Multiples | 328 | 38 | 40 | 12.20% | 3 | 1 | 288 | 197 | 91 | 126 | 36 |
| Comparison | 358 | 44 | 52 | 14.53% | 9 | 1 | 306 | 217 | 89 | 173 | 48 |
| Remainder | 210 | 30 | 34 | 16.19% | 5 | 1 | 176 | 142 | 34 | 113 | 30 |
| Decimal | 127 | 10 | 11 | 8.66% | 1 | 0 | 116 | 74 | 42 | 33 | 8 |
| No cue above | 72 | 8 | 10 | 13.89% | 2 | 0 | 62 | 43 | 19 | 44 | 10 |

### V7 equation display

| Lines | N | Correct | Accuracy | Wrong number | No number |
|---|---:|---:|---:|---:|---:|
| 0 | 571 | 12 | 2.10% | 272 | 287 |
| 1 | 50 | 0 | 0.00% | 50 | 0 |
| 2+ | 698 | 171 | 24.50% | 527 | 0 |

## SVAMP

V6 answered 326/1000 correctly (32.60%). V7 answered 315/1000 correctly (31.50%). V7 gained 34 answers and lost 45. Of 685 misses, 664 (96.93%) were incorrect numeric answers and 21 lacked a numeric answer. The largest number of misses occurred among questions with 3 numeric literals (400 misses in 491 questions).

V7 emitted two or more equation lines on 627/1000 questions. It got 117 of these right (18.66%) and 510 wrong.

### Explicit numbers

| Literals | N | V6 correct | V7 correct | V7 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 351 | 211 | 213 | 60.68% | 14 | 12 | 138 | 134 | 4 | 32 | 22 |
| 3 | 491 | 101 | 91 | 18.53% | 16 | 26 | 400 | 388 | 12 | 449 | 84 |
| 4 | 155 | 13 | 11 | 7.10% | 4 | 6 | 144 | 140 | 4 | 144 | 11 |
| 5 | 3 | 1 | 0 | 0.00% | 0 | 1 | 3 | 2 | 1 | 2 | 0 |
| All | 1000 | 326 | 315 | 31.50% | 34 | 45 | 685 | 664 | 21 | 627 | 117 |

### Overlapping language cues

| Cue | N | V6 correct | V7 correct | V7 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Percent | 0 | 0 | 0 | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fraction | 4 | 0 | 0 | 0.00% | 0 | 0 | 4 | 0 | 4 | 0 | 0 |
| Money | 88 | 23 | 24 | 27.27% | 1 | 0 | 64 | 63 | 1 | 54 | 7 |
| Rate | 297 | 105 | 106 | 35.69% | 13 | 12 | 191 | 190 | 1 | 184 | 42 |
| Multiples | 6 | 0 | 0 | 0.00% | 0 | 0 | 6 | 1 | 5 | 0 | 0 |
| Comparison | 448 | 122 | 101 | 22.54% | 7 | 28 | 347 | 337 | 10 | 298 | 29 |
| Remainder | 178 | 75 | 76 | 42.70% | 8 | 7 | 102 | 100 | 2 | 106 | 29 |
| Decimal | 0 | 0 | 0 | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| No cue above | 144 | 45 | 47 | 32.64% | 7 | 5 | 97 | 89 | 8 | 83 | 28 |

### V7 equation display

| Lines | N | Correct | Accuracy | Wrong number | No number |
|---|---:|---:|---:|---:|---:|
| 0 | 58 | 4 | 6.90% | 33 | 21 |
| 1 | 315 | 194 | 61.59% | 121 | 0 |
| 2+ | 627 | 117 | 18.66% | 510 | 0 |

## Reproduction

Run `py -3.12 -B v7_coverage.py` from the project root after both suites have been cached. The [diagnostic](../v7_coverage.py) uses [V5 loading and checksum checks](../v5_eval.py) and the stored correctness flags in [V6](../v6_results/) and [V7](./). The model hashes in the result files must match their respective freeze records. This analysis leaves the compiler, weights and scores unchanged.
