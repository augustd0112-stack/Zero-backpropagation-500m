# V8 word problem coverage

This post-freeze analysis pairs the full V7 and V8 archives by question index. Gained means V8 alone got the question right. Lost means V7 alone got it right. Each V8 miss falls into one of two groups. Wrong number means the full reply was numeric. No number includes text, empty replies and errors.

The count of numeric literals ignores spelled-out numbers. A grouped thousands value or decimal counts once. A written numeric fraction counts twice. The language cues overlap. They describe wording and can be ambiguous. For instance, an ordinal can trigger the fraction cue. Counts of literals and cues cannot establish which operations a problem requires or why an answer failed.

The evaluator counts displayed V8 lines containing an equals sign surrounded by spaces. Several lines can come from scaling a currency amount or checking a result. A high count does not establish independent reasoning steps or a valid derivation. Only V8 counters are shown here. Treat small subgroups as descriptive only.

## GSM8K

V7 answered 183/1319 correctly (13.87%). V8 answered 184/1319 correctly (13.95%). V8 gained 1 answers and lost 0. Of 1135 misses, 848 (74.71%) were incorrect numeric answers and 287 lacked a numeric answer. The largest number of misses occurred among questions with 3 numeric literals (301 misses in 368 questions).

V8 emitted two or more equation lines on 698/1319 questions. It got 172 of these right (24.64%) and 526 wrong.

### Explicit numbers

| Literals | N | V7 correct | V8 correct | V8 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 23 | 1 | 1 | 4.35% | 0 | 0 | 22 | 19 | 3 | 10 | 1 |
| 1 | 107 | 22 | 22 | 20.56% | 0 | 0 | 85 | 61 | 24 | 59 | 21 |
| 2 | 257 | 48 | 48 | 18.68% | 0 | 0 | 209 | 171 | 38 | 151 | 45 |
| 3 | 368 | 67 | 67 | 18.21% | 0 | 0 | 301 | 234 | 67 | 234 | 64 |
| 4 | 271 | 29 | 29 | 10.70% | 0 | 0 | 242 | 182 | 60 | 153 | 27 |
| 5 | 148 | 9 | 9 | 6.08% | 0 | 0 | 139 | 93 | 46 | 61 | 9 |
| 6 | 91 | 5 | 5 | 5.49% | 0 | 0 | 86 | 57 | 29 | 29 | 4 |
| 7 | 25 | 1 | 2 | 8.00% | 1 | 0 | 23 | 13 | 10 | 1 | 1 |
| 8 | 13 | 0 | 0 | 0.00% | 0 | 0 | 13 | 7 | 6 | 0 | 0 |
| 9 | 9 | 1 | 1 | 11.11% | 0 | 0 | 8 | 7 | 1 | 0 | 0 |
| 10 | 3 | 0 | 0 | 0.00% | 0 | 0 | 3 | 1 | 2 | 0 | 0 |
| 11 | 2 | 0 | 0 | 0.00% | 0 | 0 | 2 | 2 | 0 | 0 | 0 |
| 12 | 1 | 0 | 0 | 0.00% | 0 | 0 | 1 | 0 | 1 | 0 | 0 |
| 13 | 1 | 0 | 0 | 0.00% | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| All | 1319 | 183 | 184 | 13.95% | 1 | 0 | 1135 | 848 | 287 | 698 | 172 |

### Overlapping language cues

| Cue | N | V7 correct | V8 correct | V8 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Percent | 183 | 18 | 19 | 10.38% | 1 | 0 | 164 | 108 | 56 | 76 | 18 |
| Fraction | 331 | 39 | 39 | 11.78% | 0 | 0 | 292 | 187 | 105 | 115 | 33 |
| Money | 423 | 57 | 57 | 13.48% | 0 | 0 | 366 | 285 | 81 | 216 | 52 |
| Rate | 701 | 72 | 72 | 10.27% | 0 | 0 | 629 | 490 | 139 | 393 | 67 |
| Multiples | 328 | 40 | 40 | 12.20% | 0 | 0 | 288 | 197 | 91 | 126 | 36 |
| Comparison | 358 | 52 | 52 | 14.53% | 0 | 0 | 306 | 217 | 89 | 173 | 48 |
| Remainder | 210 | 34 | 35 | 16.67% | 1 | 0 | 175 | 141 | 34 | 113 | 31 |
| Decimal | 127 | 11 | 11 | 8.66% | 0 | 0 | 116 | 74 | 42 | 33 | 8 |
| No cue above | 72 | 10 | 10 | 13.89% | 0 | 0 | 62 | 43 | 19 | 44 | 10 |

### V8 equation display

| Lines | N | Correct | Accuracy | Wrong number | No number |
|---|---:|---:|---:|---:|---:|
| 0 | 571 | 12 | 2.10% | 272 | 287 |
| 1 | 50 | 0 | 0.00% | 50 | 0 |
| 2+ | 698 | 172 | 24.64% | 526 | 0 |

## SVAMP

V7 answered 315/1000 correctly (31.50%). V8 answered 316/1000 correctly (31.60%). V8 gained 5 answers and lost 4. Of 684 misses, 663 (96.93%) were incorrect numeric answers and 21 lacked a numeric answer. The largest number of misses occurred among questions with 3 numeric literals (403 misses in 491 questions).

V8 emitted two or more equation lines on 635/1000 questions. It got 123 of these right (19.37%) and 512 wrong.

### Explicit numbers

| Literals | N | V7 correct | V8 correct | V8 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 351 | 213 | 213 | 60.68% | 0 | 0 | 138 | 134 | 4 | 40 | 27 |
| 3 | 491 | 91 | 88 | 17.92% | 1 | 4 | 403 | 391 | 12 | 448 | 81 |
| 4 | 155 | 11 | 15 | 9.68% | 4 | 0 | 140 | 136 | 4 | 145 | 15 |
| 5 | 3 | 0 | 0 | 0.00% | 0 | 0 | 3 | 2 | 1 | 2 | 0 |
| All | 1000 | 315 | 316 | 31.60% | 5 | 4 | 684 | 663 | 21 | 635 | 123 |

### Overlapping language cues

| Cue | N | V7 correct | V8 correct | V8 accuracy | Gained | Lost | Misses | Wrong number | No number | 2+ lines | Correct with 2+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Percent | 0 | 0 | 0 | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Fraction | 4 | 0 | 0 | 0.00% | 0 | 0 | 4 | 0 | 4 | 0 | 0 |
| Money | 88 | 24 | 24 | 27.27% | 0 | 0 | 64 | 63 | 1 | 54 | 7 |
| Rate | 297 | 106 | 104 | 35.02% | 0 | 2 | 193 | 192 | 1 | 183 | 40 |
| Multiples | 6 | 0 | 0 | 0.00% | 0 | 0 | 6 | 1 | 5 | 0 | 0 |
| Comparison | 448 | 101 | 101 | 22.54% | 0 | 0 | 347 | 337 | 10 | 299 | 29 |
| Remainder | 178 | 76 | 79 | 44.38% | 3 | 0 | 99 | 97 | 2 | 109 | 35 |
| Decimal | 0 | 0 | 0 | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| No cue above | 144 | 47 | 47 | 32.64% | 2 | 2 | 97 | 89 | 8 | 88 | 30 |

### V8 equation display

| Lines | N | Correct | Accuracy | Wrong number | No number |
|---|---:|---:|---:|---:|---:|
| 0 | 58 | 4 | 6.90% | 33 | 21 |
| 1 | 307 | 189 | 61.56% | 118 | 0 |
| 2+ | 635 | 123 | 19.37% | 512 | 0 |

## Reproduction

Run `py -3.12 -B v8_coverage.py` from the project root after both suites have been cached. The [diagnostic](../v8_coverage.py) uses [V5 loading and checksum checks](../v5_eval.py) and the stored correctness flags in [V7](../v7_results/) and [V8](./). The model hashes in the result files must match their respective freeze records. This analysis leaves the compiler, weights and scores unchanged.
