# Zero-backpropagation-500m V4 | Evaluation

**Strong on some formal tasks, weak on broad language.** V4 gained on constrained ordering, tracking swaps and sorting. It still missed most fresh English problems. A class-leading general model has not been demonstrated.

See the [guide and reproduction commands](V4.md), [source and weight hashes](v4_results/freeze.json) and [raw records](v4_results/). All V4 scores below are for the frozen full model unless labeled otherwise.

| Suite | V3 | V4 |
|---|---:|---:|
| Fresh English reasoning | 15/180 (8.33%) | 20/180 (11.11%) |
| Structured regression | 128/160 (80.00%) | 160/160 (100.00%) |
| [SVAMP](https://github.com/arkilpatel/SVAMP) | 142/1,000 (14.20%) | 182/1,000 (18.20%) |
| [GSM8K](https://github.com/openai/grade-school-math) test | 51/1,319 (3.87%) | 53/1,319 (4.02%) |
| [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) pooled | 1,144/6,511 (17.57%) | 2,698/6,511 (41.44%) |
| BBH mean over 27 tasks | 16.95% | 39.97% |
| V3 English regression | 18/120 (15.00%) | 21/120 (17.50%) |
| Legacy primary | 191/224 (85.27%) | 190/224 (84.82%) |
| Legacy supplementary | 106/110 (96.36%) | 102/110 (92.73%) |

The first three V3 comparisons were rerun with the V4 harness. The remaining V3 figures come from the archived V3 evaluations. The two legacy suites together fell from 297 to 292 correct out of 334. Each suite measures a different ability. There is no combined intelligence score.

### Test design

The fresh suite was authored separately and pinned by hash before scoring. It includes 180 problems across 15 categories and 30 four-turn conversations. One session per problem or conversation. Only raw prompts enter inference. The English scorer ignores case, spacing and final punctuation. It can reject a correct paraphrase. Structured tests use case-insensitive exact answers. Public tests use raw inputs with zero demonstrations. BBH uses the entire answer after case and whitespace normalization. SVAMP and GSM8K require the entire answer to be numeric and equal in value. Explanations are excluded from scoring.

The older and public tasks are familiar task families, including ones covered by the circuit design. Treat those as capability tests. They cannot establish blind generalization. The compiler has no answer file input. No weights were fit, and the production hashes were checked again after scoring. This does not establish a lack of prior familiarity with public tasks.

For scale, the [SmolLM2 comparison](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct#instruction-model) lists SmolLM2-360M-Instruct and Qwen2.5-0.5B-Instruct at 27.3% and 30.7% on 3-shot BBH, and 7.43% and 26.8% on 5-shot GSM8K. The prompts, demonstrations, model types and scoring protocols differ. Those published results cannot rank V4 against either trained model. Neither model ran here.

## Fresh English reasoning

| Category | V3 | V4 |
|---|---:|---:|
| calendar | 3/12 (25.00%) | 3/12 (25.00%) |
| clock | 2/12 (16.67%) | 2/12 (16.67%) |
| comparison | 1/12 (8.33%) | 2/12 (16.67%) |
| conditions | 0/12 (0.00%) | 0/12 (0.00%) |
| correction | 0/12 (0.00%) | 0/12 (0.00%) |
| family | 0/12 (0.00%) | 0/12 (0.00%) |
| household | 1/12 (8.33%) | 1/12 (8.33%) |
| logic | 1/12 (8.33%) | 1/12 (8.33%) |
| money | 1/12 (8.33%) | 1/12 (8.33%) |
| ordering | 0/12 (0.00%) | 1/12 (8.33%) |
| practical | 2/12 (16.67%) | 3/12 (25.00%) |
| rates | 1/12 (8.33%) | 2/12 (16.67%) |
| reference | 0/12 (0.00%) | 0/12 (0.00%) |
| spatial | 3/12 (25.00%) | 4/12 (33.33%) |
| tracking | 0/12 (0.00%) | 0/12 (0.00%) |


| Author-assigned depth | V3 | V4 |
|---|---:|---:|
| 1 | 1/8 (12.50%) | 1/8 (12.50%) |
| 2 | 5/40 (12.50%) | 7/40 (17.50%) |
| 3 | 9/124 (7.26%) | 12/124 (9.68%) |
| 4 | 0/8 (0.00%) | 0/8 (0.00%) |

With identical prompts, 5 cases switched to correct and 0 switched to incorrect. Depth is a property of the problem generator. It does not count internal neural updates.

### Controls

| Control | Exact | Invalid replies |
|---|---:|---:|
| Expression calculator and simple retrieval | 2/180 (1.11%) | 0 |
| V4 compact, dense | 20/180 (11.11%) | 0 |
| V4 compact, randomized | 0/180 (0.00%) | 180 |

The rule baseline joins turns into one string. The randomized control preserves network topology and weight magnitudes, randomizes synapse and attention signs and resamples gate thresholds. It often generates undecodable token IDs, counted as incorrect. This weak control tests the need for constructed weights. It gives no comparison to a trained model.

## Conversation quality

| Blind reviewer | V3 preferred | Tie | V4 preferred | V3 follow-up / 2 | V4 follow-up / 2 |
|---|---:|---:|---:|---:|---:|
| rater1 | 2 | 19 | 9 | 0.189 | 0.267 |
| rater2 | 4 | 17 | 9 | 0.167 | 0.256 |


| Version | Mean / 2 | Both scored 2 | Both scored 0 |
|---|---:|---:|---:|
| V3 | 0.304 | 2/120 | 85/120 |
| V4 | 0.392 | 7/120 | 79/120 |

Two AI reviewers separately scored the same anonymized A/B conversations, with randomized positions, after inference. They agreed on 28/30 preferences. They scored each turn from 0 for a miss, through 1 for a generic or weak response, to 2 for a specific, coherent and natural reply. These are subjective ratings from agents of the same family. No human raters participated. Follow-ups are turns two through four. See the [packet](v4_results/blind.json) and [scores](v4_results/ratings.json).

## Reasoning display

On 245 arithmetic probes, 245 answers were correct and 245 met the trace check. There were 960 displayed equations and 0 chains with an invalid equation. This set has 240 generated expressions of a common form and five error cases. The test checks each recognized equation independently and compares the last result to the answer. It checks for a diagnostic on the error cases. This targeted test measures arithmetic.

On replay, each of the 346 answers matched its original evaluation record. V4 displayed steps for 47/180 final English answers and 0/120 casual chat turns. Only 15/47 traced English answers and 5/133 untraced answers matched their keys. Of 57 arithmetic lines in that replay, 0 failed independent numeric checks. A valid equation does not establish a valid interpretation.

> I baked five trays of 9 rolls apiece. Two stuck to each tray and I ate one of the loose ones. How many loose rolls remain?

V4 displayed `5 * 9 = 45`, `2 * 1 = 2`, `45 + 2 = 47`. It returned **47**. The expected answer is **34**. Two rolls per tray were stuck, leaving 5 × (9 − 2) − 1. V4 lost the per-tray relationship and the direction of the change.

## Capacity and measured speed


| CPU run | Load (s) | Median (ms) | p95 (ms) | Replies/s | Peak MiB | Same as full |
|---|---:|---:|---:|---:|---:|---:|
| full | 1.96 | 19.03 | 25.55 | 51.1 | 1454.9 | 120/120 |
| small | 0.11 | 12.99 | 17.84 | 75.8 | 110.4 | 120/120 |
| reset | 1.60 | 19.01 | 30.66 | 50.0 | 1454.9 | 54/120 |

Single-session inference on an AMD Ryzen 9 9950X, one process per run, using the same 120 short chat turns. Timing covers the reply call including readout. It excludes app extraction, GUI, resets and model load. Peak process working set includes load. Reset clears the full model before each turn. Changes in replies demonstrate state dependence, with no implication of correctness.

The compact version uses 10,774,793 parameters, 46.4 times fewer than the full network. It tied on the fresh English suite and reproduced the short chat outputs. The extra capacity primarily buys memory. After 110 filler messages, the full version said “You told me: “the word kervinox means a lake above the clouds”.” The compact version said “I can't place kervinox yet. What would you like me to know about it?”

The same two-hop comparison and its reverse were correct on 8/8 probes padded with a repeated word to 64, 512, 1,536 and 3,072 input tokens. A 3,073-token message was rejected. The longest accepted messages took 6.82 and 6.86 seconds under concurrent load. This says little about comprehension of long documents.

5/5 selected memory checks passed after 128 actual filler turns. A separate synthetic check placed one recorded excerpt at row 13,146 and recovered it. No complete conversation of that length was tested. The appendix [retention.json](v4_results/retention.json) distinguishes the two.

## Task breakdowns

| Structured regression family | V3 | V4 |
|---|---:|---:|
| age | 32/32 (100.00%) | 32/32 (100.00%) |
| age reworded | 0/32 (0.00%) | 32/32 (100.00%) |
| boolean | 32/32 (100.00%) | 32/32 (100.00%) |
| deduction | 32/32 (100.00%) | 32/32 (100.00%) |
| integer | 32/32 (100.00%) | 32/32 (100.00%) |


| Expression height or chain length | V3 | V4 |
|---|---:|---:|
| 2 | 32/40 (80.00%) | 40/40 (100.00%) |
| 4 | 32/40 (80.00%) | 40/40 (100.00%) |
| 8 | 32/40 (80.00%) | 40/40 (100.00%) |
| 16 | 32/40 (80.00%) | 40/40 (100.00%) |


| SVAMP source label | V3 | V4 |
|---|---:|---:|
| Addition | 29/195 (14.87%) | 41/195 (21.03%) |
| Common-Division | 22/165 (13.33%) | 32/165 (19.39%) |
| Common-Divison | 0/1 (0.00%) | 0/1 (0.00%) |
| Multiplication | 21/108 (19.44%) | 20/108 (18.52%) |
| Subtraction | 70/531 (13.18%) | 89/531 (16.76%) |

The original division labels include one spelling variant. No relabeling was applied.

BBH had 15 tasks with zero correct. Perfect scores in several formal tasks coexist with those misses. Multiple-choice questions can also be missed when the answer is rendered in the wrong format.

| BBH task | V3 | V4 |
|---|---:|---:|
| boolean expressions | 250/250 (100.00%) | 250/250 (100.00%) |
| causal judgement | 0/187 (0.00%) | 0/187 (0.00%) |
| date understanding | 0/250 (0.00%) | 0/250 (0.00%) |
| disambiguation qa | 0/250 (0.00%) | 0/250 (0.00%) |
| dyck languages | 250/250 (100.00%) | 250/250 (100.00%) |
| formal fallacies | 0/250 (0.00%) | 0/250 (0.00%) |
| geometric shapes | 0/250 (0.00%) | 0/250 (0.00%) |
| hyperbaton | 0/250 (0.00%) | 0/250 (0.00%) |
| logical deduction five objects | 0/250 (0.00%) | 204/250 (81.60%) |
| logical deduction seven objects | 0/250 (0.00%) | 196/250 (78.40%) |
| logical deduction three objects | 0/250 (0.00%) | 198/250 (79.20%) |
| movie recommendation | 0/250 (0.00%) | 0/250 (0.00%) |
| multistep arithmetic two | 250/250 (100.00%) | 250/250 (100.00%) |
| navigate | 0/250 (0.00%) | 0/250 (0.00%) |
| object counting | 144/250 (57.60%) | 145/250 (58.00%) |
| penguins in a table | 0/146 (0.00%) | 0/146 (0.00%) |
| reasoning about colored objects | 0/250 (0.00%) | 0/250 (0.00%) |
| ruin names | 0/250 (0.00%) | 0/250 (0.00%) |
| salient translation error detection | 0/250 (0.00%) | 0/250 (0.00%) |
| snarks | 0/178 (0.00%) | 0/178 (0.00%) |
| sports understanding | 0/250 (0.00%) | 0/250 (0.00%) |
| temporal sequences | 0/250 (0.00%) | 0/250 (0.00%) |
| tracking shuffled objects five objects | 0/250 (0.00%) | 239/250 (95.60%) |
| tracking shuffled objects seven objects | 0/250 (0.00%) | 243/250 (97.20%) |
| tracking shuffled objects three objects | 0/250 (0.00%) | 238/250 (95.20%) |
| web of lies | 250/250 (100.00%) | 250/250 (100.00%) |
| word sorting | 0/250 (0.00%) | 235/250 (94.00%) |

## Integrity and implementation checks

Both archives reproduced byte for byte in a temporary folder containing construction source only. Full weights SHA-256 `37c8606db2b92819fff016c9714d4d78df7467dea4d47ae817a9581e709c4b4b`. [Rebuild log](v4_results/rebuild.json). The hidden desktop test checked recall and reset and verified that hiding and reopening one reasoning panel preserved the answer and earlier sections.

In 67 development conversations, dense and conditionally scheduled inference differed on 0/295 turns for replies, two persistent state arrays, history and recall index. Median times were 151.93 ms dense and 21.78 ms conditional. The compact schedule check also had 0 mismatches. This is sampled equivalence. The reference path does not render steps.

The AMD Radeon AI PRO R9700 and RX 7900 XT each agreed with a CPU reference on 721,322,016 isolated threshold outputs across 24 random binary inputs. Each also matched 131,460 attention scores, 10 winners, 7,680 readout bits and 30,288,384 shift bits on synthetic histories. These are component checks. The shipping chat runs on CPU.

The largest outstanding problems are interpretation across paraphrases, connecting quantities to events, tracking references, broad knowledge and producing useful original replies. A larger memory alone did not fix these failures.
