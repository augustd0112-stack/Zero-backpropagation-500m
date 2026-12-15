# Zero-backpropagation-500m V5 | Evaluation

**V5 improved on specific operations. It remains unreliable on ordinary language.** The comparison uses the same full V4 and V5 weights for every row. See the [architecture and commands](V5.md), [test and weight hashes](v5_results/freeze.json) and [raw records](v5_results/).

## Main results

I treated the requested improvements as gains of 20–30 percentage points on easier questions and 3–5 points on harder ones. I used the two new English suites for that assessment. All changes in tables are percentage points. A positive change can still fall short of the target.

| Suite | V4 | V5 | Change |
|---|---:|---:|---:|
| Fresh easier English | 40/200 (20.00%) | 48/200 (24.00%) | +4.00 |
| Fresh harder English | 11/180 (6.11%) | 15/180 (8.33%) | +2.22 |
| [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) by question | 2,698/6,511 (41.44%) | 3,101/6,511 (47.63%) | +6.19 |
| [GSM8K](https://github.com/openai/grade-school-math) test | 53/1,319 (4.02%) | 54/1,319 (4.09%) | +0.08 |
| [SVAMP](https://github.com/arkilpatel/SVAMP) | 182/1,000 (18.20%) | 257/1,000 (25.70%) | +7.50 |
| Formal depth regression | 160/160 (100.00%) | 160/160 (100.00%) | +0.00 |
| V4 English regression | 20/180 (11.11%) | 22/180 (12.22%) | +1.11 |
| V3 English regression | 21/120 (17.50%) | 26/120 (21.67%) | +4.17 |
| Earlier suites | 292/334 (87.43%) | 294/334 (88.02%) | +0.60 |

The public BBH gain came from navigation (+250 correct), calendar dates (+79), colored objects (+69) and table questions (+5). On navigation, the inherited V4 solver could already execute many walks. The new grammar allows bullet punctuation without mistaking it for a negative step count. This is a large practical formatting gain. Some of the arithmetic gains are still small. V5 solved just one more GSM8K problem.

The primary targets were missed. V5 needed 80/200 correct to gain 20 points on the easier set and 17/180 to gain at least 3 points on the harder set. The two sets use different formats and cover different skills. Their difficulty labels reflect the author’s intent.

### BIG-Bench Hard scoring

| Averaging method | V4 | V5 | Change |
|---|---:|---:|---:|
| 27 files weighted equally | 39.97% | 45.99% | +6.02 |
| 23 task families weighted equally | 31.64% | 38.71% | +7.07 |
| 11 algorithmic families | 66.16% | 75.25% | +9.09 |
| 12 language families | 0.00% | 5.22% | +5.22 |

The main table counts every question once. The [original BBH study, Table 3](https://arxiv.org/pdf/2210.09261#page=8) groups the three sizes of logical deduction and the three sizes of tracking into two families. Averaging that way reduces the impact of these strong areas. All four aggregations use the same recorded replies.

For reference, the [SmolLM2 model card](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct#instruction-model) reports 27.3% and 30.7% on three-shot BBH, and 7.43% and 26.8% on five-shot GSM8K, for SmolLM2-360M-Instruct and Qwen2.5-0.5B-Instruct respectively. The protocols, prompting, answer extraction and parameter conventions differ. No trained competitor was run here. These numbers cannot establish a class ranking.

## How the tests were run

A separate agent authored the fresh sets without access to the model source or output, using a common evaluation interface and specified categories. The harder set contains 15 categories of 12 cases. The easier set contains 10 categories of 20. A session starts empty for each case. Only the raw turns enter inference, with no examples or keys. The top-level V4 baseline was available during development. V5 production code, both models, evaluation logic and prompts were pinned before V5 scoring. There was no fitting or post-test weight revision. Only evaluation and reporting code reads the tests.

English scoring ignores capitalization, extra whitespace and final sentence punctuation. It can reject correct paraphrases, extra units or an otherwise correct long answer. The formal suite compares case-insensitively. BBH compares the complete answer after normalizing whitespace and case. GSM8K and SVAMP require an entirely numeric reply matching the gold value. Displayed steps are separate. The public and older tasks are familiar to the design team and are capability checks. Unseen questions from the new suites are stronger evidence about transfer. The V4 public and regression results came from its archived run. The new V4 English and chat results were measured here.

## Fresh easier English

| Category | V4 | V5 | Change |
|---|---:|---:|---:|
| arithmetic | 9/20 (45.00%) | 9/20 (45.00%) | +0.00 |
| calendar and time | 7/20 (35.00%) | 7/20 (35.00%) | +0.00 |
| comparisons | 5/20 (25.00%) | 7/20 (35.00%) | +10.00 |
| family | 0/20 (0.00%) | 0/20 (0.00%) | +0.00 |
| memory | 0/20 (0.00%) | 2/20 (10.00%) | +10.00 |
| ordered collections | 1/20 (5.00%) | 2/20 (10.00%) | +5.00 |
| spatial | 4/20 (20.00%) | 4/20 (20.00%) | +0.00 |
| syllogism | 0/20 (0.00%) | 0/20 (0.00%) | +0.00 |
| vocabulary and grammar | 0/20 (0.00%) | 0/20 (0.00%) | +0.00 |
| word problems | 14/20 (70.00%) | 17/20 (85.00%) | +15.00 |


| Assigned depth | V4 | V5 | Change |
|---|---:|---:|---:|
| 1 | 31/128 (24.22%) | 34/128 (26.56%) | +2.34 |
| 2 | 9/72 (12.50%) | 14/72 (19.44%) | +6.94 |

12 previously incorrect problems became correct and 4 changed in the opposite direction. Depth labels measure problem construction. Repeated templates mean the individual scores are correlated.

## Fresh harder English

| Category | V4 | V5 | Change |
|---|---:|---:|---:|
| calendar | 2/12 (16.67%) | 2/12 (16.67%) | +0.00 |
| clock | 0/12 (0.00%) | 0/12 (0.00%) | +0.00 |
| comparison | 0/12 (0.00%) | 1/12 (8.33%) | +8.33 |
| conditions | 1/12 (8.33%) | 1/12 (8.33%) | +0.00 |
| correction | 0/12 (0.00%) | 1/12 (8.33%) | +8.33 |
| family | 0/12 (0.00%) | 0/12 (0.00%) | +0.00 |
| household | 4/12 (33.33%) | 4/12 (33.33%) | +0.00 |
| logic | 0/12 (0.00%) | 0/12 (0.00%) | +0.00 |
| money | 2/12 (16.67%) | 1/12 (8.33%) | -8.33 |
| ordering | 1/12 (8.33%) | 1/12 (8.33%) | +0.00 |
| practical | 0/12 (0.00%) | 1/12 (8.33%) | +8.33 |
| rates | 0/12 (0.00%) | 2/12 (16.67%) | +16.67 |
| reference | 0/12 (0.00%) | 0/12 (0.00%) | +0.00 |
| spatial | 0/12 (0.00%) | 0/12 (0.00%) | +0.00 |
| tracking | 1/12 (8.33%) | 1/12 (8.33%) | +0.00 |


| Assigned depth | V4 | V5 | Change |
|---|---:|---:|---:|
| 1 | 1/5 (20.00%) | 1/5 (20.00%) | +0.00 |
| 2 | 6/41 (14.63%) | 7/41 (17.07%) | +2.44 |
| 3 | 3/116 (2.59%) | 6/116 (5.17%) | +2.59 |
| 4 | 1/18 (5.56%) | 1/18 (5.56%) | +0.00 |

5 previously incorrect problems became correct and 1 changed in the opposite direction. Depth labels measure problem construction. Repeated templates mean the individual scores are correlated.

### Real failures from the frozen model

On the easy set V5 returned 13 for the product of 9 and 4. The arithmetic circuit added two correctly identified quantities after an incorrect choice of operation. In a separate memory case V5 answered “Named Toby” when asked for the name of a puppy. The strict scorer counted that wording wrong. These two misses reflect different failure modes.

### Controls on the fresh harder set

| Control | Exact | Invalid replies |
|---|---:|---:|
| Calculator with simple retrieval | 2/180 (1.11%) | 0 |
| V5 compact, dense | 15/180 (8.33%) | 0 |
| V5 compact, randomized | 0/180 (0.00%) | 180 |

The rule baseline joins the input turns. The randomized control keeps compact topology and weight magnitudes, randomizes signs including attention coefficients and resamples gate thresholds. Undecodable outputs count as misses. These controls test the value of the construction and of the larger memory.

## Targeted component checks

| Mechanism | V4 | V5 |
|---|---:|---:|
| adjacency | 0/40 | 40/40 |
| calendar shifts | 0/40 | 40/40 |
| invented plural nouns | 0/40 | 37/40 |
| inventory | 2/40 | 2/40 |
| measurements | 0/40 | 40/40 |
| possessives | 40/40 | 40/40 |

The [probe generator](v5_properties.py) was written after the freeze to exercise specific new operations. Some use two or three turns. The shapes repeat with different names, amounts and dates. These diagnostics are excluded from the headline targets. In particular, the inventory results show that combining a per-box count with later gains and losses remains fragile.

## Conversation quality

| Blind reviewer | V4 preferred | Tie | V5 preferred | V4 follow-up / 2 | V5 follow-up / 2 |
|---|---:|---:|---:|---:|---:|
| rater1 | 0 | 27 | 3 | 0.300 | 0.356 |
| rater2 | 0 | 27 | 3 | 0.300 | 0.356 |


| Version | Mean / 2 | Both scored 2 | Both scored 0 |
|---|---:|---:|---:|
| V4 | 0.388 | 6/120 | 79/120 |
| V5 | 0.438 | 7/120 | 74/120 |

Two AI reviewers of the same family separately read anonymous conversations with randomized A/B labels and agreed on 30/30 preferences. A score of 0 indicates a miss, 1 a plausible but weak reply and 2 a specifically responsive, natural and coherent reply. Follow-ups cover turns two through four. These are subjective judgments, with no human raters. See the [packet](v5_results/blind.json) and [decoded ratings](v5_results/ratings.json).

## Reasoning display

On 245 arithmetic probes, 245 answers were correct and 245 met the trace check. There were 960 displayed equations and 0 chains with an invalid equation. This set has 240 generated expressions of a common form and five error cases. The test checks each recognized equation independently and compares the last result to the answer. It checks for a diagnostic on the error cases. This targeted test measures arithmetic.

On replay, each of the 345 answers matched its original evaluation record. V5 displayed steps for 46/180 final English answers and 6/120 casual chat turns. Only 12/46 traced English answers and 3/134 untraced answers matched their keys. Of 65 arithmetic lines in that replay, 0 failed independent numeric checks. A valid equation does not establish a valid interpretation.

## Capacity and measured speed


| CPU run | Load (s) | Median (ms) | p95 (ms) | Replies/s | Peak MiB | Same as full |
|---|---:|---:|---:|---:|---:|---:|
| full | 1.97 | 22.44 | 29.92 | 43.9 | 1451.6 | 120/120 |
| small | 0.14 | 15.84 | 19.72 | 62.9 | 132.2 | 120/120 |
| reset | 1.90 | 21.71 | 27.10 | 45.6 | 1451.8 | 56/120 |

Single-session inference on an AMD Ryzen 9 9950X, one process per run, using the same 120 short chat turns. Timing covers the reply call including readout. It excludes app extraction, GUI, resets and model load. Peak process working set includes load. Reset clears the full model before each turn. Changes in replies demonstrate state dependence, with no implication of correctness.

The compact version uses 12,907,483 parameters, 38.7 times fewer than the full network. It tied on the fresh harder English suite. The reply agreement column measures how many short turns were identical. The extra capacity primarily buys memory. After 110 filler messages, the full version said “You told me: “the word kervinox means a lake above the clouds”.” The compact version said “I can't place kervinox yet. What would you like me to know about it?”

The same two-hop comparison and its reverse were correct on 8/8 probes padded with a repeated word to 64, 512, 1,536 and 3,072 input tokens. A 3,073-token message was rejected. The longest accepted messages took 9.08 and 10.70 seconds under concurrent load. This says little about comprehension of long documents.

5/5 selected memory checks passed after 128 actual filler turns. A separate synthetic check placed one recorded excerpt at row 13,285 and recovered it. No complete conversation of that length was tested. The appendix [retention.json](v5_results/retention.json) distinguishes the two.

## Task breakdowns

| STRESS category | V4 | V5 | Change |
|---|---:|---:|---:|
| age | 32/32 (100.00%) | 32/32 (100.00%) | +0.00 |
| age reworded | 32/32 (100.00%) | 32/32 (100.00%) | +0.00 |
| boolean | 32/32 (100.00%) | 32/32 (100.00%) | +0.00 |
| deduction | 32/32 (100.00%) | 32/32 (100.00%) | +0.00 |
| integer | 32/32 (100.00%) | 32/32 (100.00%) | +0.00 |


| SVAMP category | V4 | V5 | Change |
|---|---:|---:|---:|
| Addition | 41/195 (21.03%) | 69/195 (35.38%) | +14.36 |
| Common-Division | 32/165 (19.39%) | 45/165 (27.27%) | +7.88 |
| Common-Divison | 0/1 (0.00%) | 0/1 (0.00%) | +0.00 |
| Multiplication | 20/108 (18.52%) | 28/108 (25.93%) | +7.41 |
| Subtraction | 89/531 (16.76%) | 115/531 (21.66%) | +4.90 |


| BBH category | V4 | V5 | Change |
|---|---:|---:|---:|
| boolean expressions | 250/250 (100.00%) | 250/250 (100.00%) | +0.00 |
| causal judgement | 0/187 (0.00%) | 0/187 (0.00%) | +0.00 |
| date understanding | 0/250 (0.00%) | 79/250 (31.60%) | +31.60 |
| disambiguation qa | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| dyck languages | 250/250 (100.00%) | 250/250 (100.00%) | +0.00 |
| formal fallacies | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| geometric shapes | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| hyperbaton | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| logical deduction five objects | 204/250 (81.60%) | 204/250 (81.60%) | +0.00 |
| logical deduction seven objects | 196/250 (78.40%) | 196/250 (78.40%) | +0.00 |
| logical deduction three objects | 198/250 (79.20%) | 198/250 (79.20%) | +0.00 |
| movie recommendation | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| multistep arithmetic two | 250/250 (100.00%) | 250/250 (100.00%) | +0.00 |
| navigate | 0/250 (0.00%) | 250/250 (100.00%) | +100.00 |
| object counting | 145/250 (58.00%) | 145/250 (58.00%) | +0.00 |
| penguins in a table | 0/146 (0.00%) | 5/146 (3.42%) | +3.42 |
| reasoning about colored objects | 0/250 (0.00%) | 69/250 (27.60%) | +27.60 |
| ruin names | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| salient translation error detection | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| snarks | 0/178 (0.00%) | 0/178 (0.00%) | +0.00 |
| sports understanding | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| temporal sequences | 0/250 (0.00%) | 0/250 (0.00%) | +0.00 |
| tracking shuffled objects five objects | 239/250 (95.60%) | 239/250 (95.60%) | +0.00 |
| tracking shuffled objects seven objects | 243/250 (97.20%) | 243/250 (97.20%) | +0.00 |
| tracking shuffled objects three objects | 238/250 (95.20%) | 238/250 (95.20%) | +0.00 |
| web of lies | 250/250 (100.00%) | 250/250 (100.00%) | +0.00 |
| word sorting | 235/250 (94.00%) | 235/250 (94.00%) | +0.00 |


| LEGACY category | V4 | V5 | Change |
|---|---:|---:|---:|
| primary | 190/224 (84.82%) | 192/224 (85.71%) | +0.89 |
| supplementary | 102/110 (92.73%) | 102/110 (92.73%) | +0.00 |


| Expression height or chain length | V4 | V5 | Change |
|---|---:|---:|---:|
| 2 | 40/40 (100.00%) | 40/40 (100.00%) | +0.00 |
| 4 | 40/40 (100.00%) | 40/40 (100.00%) | +0.00 |
| 8 | 40/40 (100.00%) | 40/40 (100.00%) | +0.00 |
| 16 | 40/40 (100.00%) | 40/40 (100.00%) | +0.00 |

BBH had 11 files with zero correct. The spelling variants in SVAMP division labels are preserved as supplied.

## Integrity and implementation checks

Both archives reproduced byte for byte in a temporary folder containing construction source only. Full weights SHA-256 `d8493af2d257fa4b17dbada3986d44cf1b4d8b4cc3573bd715fd3f5310af1b38`. [Rebuild log](v5_results/rebuild.json). The hidden desktop test checked recall and reset and verified that hiding and reopening one reasoning panel preserved the answer and earlier sections.

In 67 development conversations, dense and conditionally scheduled inference differed on 0/295 turns for replies, two persistent state arrays, history and recall index. Median times were 160.64 ms dense and 24.34 ms conditional. The compact schedule check also had 0 mismatches. This is sampled equivalence. The reference path does not render steps.

The AMD Radeon AI PRO R9700 and RX 7900 XT each agreed with a CPU reference on 738,200,376 isolated threshold outputs across 24 random binary inputs. Each also matched 132,850 attention scores, 10 winners, 7,680 readout bits and 30,608,640 shift bits on synthetic histories. These are component checks. The shipping chat runs on CPU.

The largest outstanding problems are interpretation across paraphrases, connecting quantities to events, tracking references, broad knowledge and producing useful original replies. A larger memory alone did not fix these failures.
