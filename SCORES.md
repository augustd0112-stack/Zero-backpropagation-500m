# Neural Lego scores

[Downloads and overview](README.md) · [Validation and reconstruction](VERIFICATION.md) · [Raw V9 evaluations](V9/results/) · [Raw V8 Experimental evaluations](V8-Experimental/results/)

| Benchmark · cases | V5 | V6 | V7 | V8 | V8 Exp. | V9 preview | V9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| GSM8K · 1,319 | 4.09% | 12.21% | 13.87% | 13.95% | 14.25% | 13.95% | 14.03% |
| SVAMP · 1,000 | 25.70% | 32.60% | 31.50% | 31.60% | 33.20% | 35.70% | 35.20% |
| BIG-Bench Hard · 6,511 | 47.63% | 47.63% | 47.63% | 47.63% | — | — | — |
| Easier English · 200 | 24.00% | 25.50% | 25.50% | 30.00% | 28.50% | 29.00% | 29.00% |
| Harder English · 180 | 8.33% | 12.22% | 11.67% | 11.67% | 11.11% | 9.44% | 10.00% |
| Formal depth · 160 | 100% | 100% | 100% | 95% | 100.00% | 100.00% | 100.00% |

A dash means no run was recorded for the indicated version. BBH is weighted by question. The 2026 experimental iterations did not repeat BBH. The public tests are [GSM8K](https://github.com/openai/grade-school-math), [SVAMP](https://github.com/arkilpatel/SVAMP) and [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard). Project tests cover English, controlled depth and independent sets. Public benchmark retests and developer checks cannot establish a class ranking.

## Correct answers by build

| Test | V8 | V8 Experimental | V9 preview | V9 |
|---|---:|---:|---:|---:|
| GSM8K | 184/1,319 | 188/1,319 | 184/1,319 | 185/1,319 |
| SVAMP | 316/1,000 | 332/1,000 | 357/1,000 | 352/1,000 |
| Easier English | 60/200 | 57/200 | 58/200 | 58/200 |
| Harder English | 21/180 | 20/180 | 17/180 | 18/180 |
| Formal depth | 152/160 | 160/160 | 160/160 | 160/160 |
| V8 independent | 55/160 | 53/160 | 53/160 | 53/160 |
| V8 independent · strict | 43/160 | 41/160 | 41/160 | 41/160 |
| V8 Experimental independent | 51/120 | 49/120 | 50/120 | 50/120 |
| V8 Experimental independent · strict | 42/120 | 40/120 | 41/120 | 41/120 |
| V9 blind replay | — | 30/140 | 30/140 | 30/140 |
| V9 blind replay · strict | — | 22/140 | 22/140 | 22/140 |
| Targeted transfer | — | 34/100 | — | 41/100 |
| Targeted transfer · strict | — | 31/100 | — | 38/100 |

Each prompt starts with a clean session. Multi-turn prompts keep their history until the final reply. The numeric grader accepts a bare signed number equal to the reference. English and depth use their original project scoring scripts. The independent test scorer accepts the requested term inside a reply or an initial yes, no or unknown. Strict scoring requires a normalized whole-answer match. The sequence tasks in the transfer set always use exact normalized answers.

The V8 independent, V8 Experimental independent and V9 blind sets were authored for different builds and then replayed. The 100-case transfer set was written separately after the preview freeze. It targets the new abilities. It includes 40 math cases, 20 conditional questions, 20 word tasks and 20 sequence tasks. Strict results improved from 31 to 38. The 140-case blind replay stayed at 22 strict matches. See [test definitions](V9/v9_transfer.py) and [the scorer](V9/transfer_eval.py).

## Paired gains and losses

Each cell shows newly correct answers followed by previously correct answers that became incorrect. Each comparison uses the same prompts on both sides.

| Test | V8 → V8 Experimental | V8 Experimental → V9 |
|---|---:|---:|
| GSM8K | +35 / −31 | +6 / −9 |
| SVAMP | +41 / −25 | +31 / −11 |
| Easier English | +0 / −3 | +1 / −0 |
| Harder English | +1 / −2 | +0 / −2 |
| Formal depth | +8 / −0 | +0 / −0 |
| V8 independent | +1 / −3 | +3 / −3 |
| V8 Experimental independent | +5 / −7 | +2 / −1 |
| V9 blind replay | — | +2 / −2 |
| Targeted transfer | — | +8 / −1 |

### What limited GSM8K

V9 solved 185 problems. Of the misses, 93 already had a matching number in the recorded quantity proposals and 1,041 did not. Even if an oracle fixed all 93 selections while preserving every correct response, that would give 278/1,319 (21.08%). The 40% goal needs at least 528. Missing proposals can come from parsing, representation, routing or equation construction. A numerical match can also be coincidental.

[Proposal diagnostics](V9/results/comparison.json) · [Baselines and depth by task](V9/AUDIT.md) · [Runtime and memory](V9/results/accounting.json)

## Transfer by category

| Group | V8 Experimental | V9 | Earlier exact | V9 exact | Gained | Lost |
|---|---:|---:|---:|---:|---:|---:|
| bool_chain | 1/7 | 4/7 | 1/7 | 4/7 | 3 | 0 |
| bool_direct | 1/6 | 2/6 | 1/6 | 2/6 | 1 | 0 |
| bool_undetermined | 6/7 | 6/7 | 6/7 | 6/7 | 0 | 0 |
| math_difference | 4/5 | 4/5 | 4/5 | 4/5 | 0 | 0 |
| math_distractor | 3/6 | 4/6 | 3/6 | 4/6 | 1 | 0 |
| math_price | 2/5 | 2/5 | 2/5 | 2/5 | 0 | 0 |
| math_prior | 2/7 | 1/7 | 2/7 | 1/7 | 0 | 1 |
| math_rate | 4/5 | 4/5 | 4/5 | 4/5 | 0 | 0 |
| math_ratio | 2/5 | 2/5 | 2/5 | 2/5 | 0 | 0 |
| math_transfer | 1/7 | 2/7 | 1/7 | 2/7 | 1 | 0 |
| seq_edit | 0/5 | 0/5 | 0/5 | 0/5 | 0 | 0 |
| seq_reverse | 0/5 | 1/5 | 0/5 | 1/5 | 1 | 0 |
| seq_select | 0/5 | 0/5 | 0/5 | 0/5 | 0 | 0 |
| seq_sort | 2/5 | 2/5 | 2/5 | 2/5 | 0 | 0 |
| word_correction | 4/7 | 4/7 | 2/7 | 2/7 | 0 | 0 |
| word_kinship | 0/7 | 1/7 | 0/7 | 1/7 | 1 | 0 |
| word_reference | 2/6 | 2/6 | 1/6 | 1/6 | 0 | 0 |
| All | 34/100 | 41/100 | 31/100 | 38/100 | 8 | 1 |

## Development only

These probes informed design and debugging. They overrepresent familiar forms. The first suite is the 299-case comparison across the V8 and V9 builds. The second checks new mechanisms, and was run on V8 Experimental, the preview and final V9.

| Suite | V8 | V8 Experimental | V9 preview | V9 |
|---|---:|---:|---:|---:|
| Older development | 124/299 | 295/299 | 267/299 | 292/299 |
| V9 mechanism checks | — | 115/262 | 254/262 | 227/262 |

| Group | V8 Experimental | Preview | Revised V9 |
|---|---:|---:|---:|
| events | 40/100 | 98/100 | 68/100 |
| composition | 20/36 | 30/36 | 33/36 |
| relations | 26/42 | 42/42 | 42/42 |
| conditions | 25/43 | 43/43 | 43/43 |
| sequences | 4/41 | 41/41 | 41/41 |

The final revision recovered 25 older development cases from the preview, including all 20 lost comparison cases. The event tests fell from 98 to 68. SVAMP fell by five from the preview while staying 20 above V8 Experimental. [Full revision audit](V9/AUDIT.md)

## Controls

The 159M memory control had 490,520,208 coefficients. It achieved 48/120 on the V8 Experimental independent set, 39/120 strict and 190/200 on its own development probes. Those 200 prompts form a different test. [Control scores and design](V8X-Control/README.md)

The 387,445,188-coefficient sharing control produced zero changed replies in 519 turns across 299 development cases. Its last readouts matched as well. [Sharing replay](V9/results/sharing.json) · [Cell-level parity](V9/results/cell.json)

| Test | Rule | Mean random correct ± sample SD | V9 |
|---|---:|---:|---:|
| gsm | 30/1319 | 14.19 ± 9.36 of 1319 | 185/1319 |
| svamp | 121/1000 | 52.56 ± 38.92 of 1000 | 352/1000 |

The random columns summarize 32 small untrained linear selectors over four numerical choices. The rule control uses lexical cues to select among those choices. Neither is an equivalent-size language model. [Control code](V9/v9_baselines.py)

## Version reports

[V9](V9/RESULTS.md) · [V9 preview](V9/results/preview/comparison.json) · [V8 Experimental](V8-Experimental/RESULTS.md) · [V8](V8/V8_RESULTS.md) · [V7](V7/V7_RESULTS.md) · [V6](V6/V6_RESULTS.md) · [V5](V5_RESULTS.md) · [V4](V4_RESULTS.md) · [V3](V3_RESULTS.md) · [Early benchmarks](BENCHMARKS.md)
