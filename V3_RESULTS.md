# Zero-backpropagation-500m V3 • Evaluation

**V3 improved formal reasoning while casual conversation remained weak.** It can follow deep chains in restricted language but fails many ordinary rephrasings. There is no basis for calling it the best 500M model. [Run it locally or inspect the math](V3.md).

| Test | Listener 500M | Zero-backpropagation-500m V3 |
| --- | --- | --- |
| New reasoning cases | 2/120 (1.67%) | 18/120 (15.00%) |
| GSM8K test | 15/1,319 (1.14%) | 51/1,319 (3.87%) |
| BIG-Bench Hard, pooled | 250/6,511 (3.84%) | 1,144/6,511 (17.57%) |
| BIG-Bench Hard, unweighted mean across files | 3.70% | 16.95% |
| Mean chat rating out of 2 | 0.458 | 0.422 |
| Both judges gave full marks | 4/96 (4.17%) | 4/96 (4.17%) |
| Earlier primary regression | 182/224 (81.25%) | 191/224 (85.27%) |
| Earlier supplementary regression | 102/110 (92.73%) | 106/110 (96.36%) |

## Independence and reproducibility

The new local prompts were authored separately from the model and hashed before scoring. [The manifest](v3_results/freeze.json) pins both versions, compiler and inference inputs, local held-out questions and public test runners. V3 was kept fixed through these evaluations. The earlier regression suites were already known. Public task types were known, and dedicated circuits target their underlying operations. Treat these results as engineering measurements, with no guarantee of prior task blindness.

No training, distillation, pretrained weights or benchmark-answer lookup was used. A separate source review found no benchmark reader or gold-answer path in inference. The compiler includes handcrafted rules, facts and reply fragments. [The independent rebuild](v3_results/rebuild.json) produced byte-identical small and full archives from 25 source files without the original weights or benchmark files in its working directory. Its Python audit hook blocked common data reads and network operations. These local checks are reproducible evidence, not a secure sandbox or third-party certification.

Full model SHA-256 is `ed76af9e66edf48a9079806afc2d544221252f8b4941ff617ff0bb88fd9dc8f9`.

## Unfamiliar reasoning and language

The [120 problems](v3_results/reasoning.json) have 20 examples per category, including multi-turn sessions. Only the final answer counts. Case and trailing sentence punctuation are ignored. Additional explanations, incorrect units and missing answers fail. Depth is an annotation of the problem, independent of observed inference steps.

| Category | Listener | V3 |
| --- | --- | --- |
| deduction | 0/20 (0.00%) | 1/20 (5.00%) |
| location | 0/20 (0.00%) | 5/20 (25.00%) |
| money and percentages | 0/20 (0.00%) | 5/20 (25.00%) |
| ordering | 2/20 (10.00%) | 5/20 (25.00%) |
| quantities | 0/20 (0.00%) | 2/20 (10.00%) |
| references | 0/20 (0.00%) | 0/20 (0.00%) |

| Intended depth | Listener | V3 |
| --- | --- | --- |
| 1 | 0/3 (0.00%) | 0/3 (0.00%) |
| 2 | 1/63 (1.59%) | 12/63 (19.05%) |
| 3 | 1/50 (2.00%) | 5/50 (10.00%) |
| 4 | 0/4 (0.00%) | 1/4 (25.00%) |

### Baselines on these same 120 cases

| System | Final answers correct | Undefined final token IDs |
| --- | --- | --- |
| Rule calculator and one-hop retrieval | 0/120 (0.00%) | 0 |
| Randomized V3 small | 0/120 (0.00%) | 120 |
| Constructed V3 small | 18/120 (15.00%) | 0 |
| Zero-backpropagation-500m V3 | 18/120 (15.00%) | 0 |

The [baseline script](v3_baselines.py) joins the earlier user messages for the simple rules. The random control scrambles signs of synapses and memory coefficients and resamples thresholds on the 9M circuit, preserving topology, registers and magnitudes of the connections. Invalid decoder IDs count as failures. This is a weak negative control. The previous 500M Listener is the more informative comparison.

On these 120 items, the small circuit achieved 1.990 correct answers per million counted parameters and the large one 0.036. This efficiency measure depends on test size. More history slots did not help this short test.

## How far the circuits generalize

An independent [generator](v3_stress.py) created 160 post-freeze prompts, eight per depth and family, before loading the weights. Scores require the entire response to match after case folding and trimming. Expressions use tree height. Chains use the number of links. Deduction trials balance answer polarity and include a distractor. See [every trial](v3_results/stress.json).

| Family | 2 | 4 | 8 | 16 | All |
| --- | --- | --- | --- | --- | --- |
| age | 8/8 | 8/8 | 8/8 | 8/8 | 32/32 (100.00%) |
| age reworded | 0/8 | 0/8 | 0/8 | 0/8 | 0/32 (0.00%) |
| boolean | 8/8 | 8/8 | 8/8 | 8/8 | 32/32 (100.00%) |
| deduction | 8/8 | 8/8 | 8/8 | 8/8 | 32/32 (100.00%) |
| integer | 8/8 | 8/8 | 8/8 | 8/8 | 32/32 (100.00%) |

Result across the selected families was **128/160 (80.00%)**. The age questions shared the same facts. Changing “Who is older, X or Y?” to “Which of X and Y is older?” changed the score from 32/32 to 0/32. An uncertain fallback repeated the names. Simply checking for the right name anywhere in the answer would be misleading.

A [separate paired test](v3_results/counter.json) changes one number or word, or inserts a negation. Both expected answers must differ. The test permits a specified plural unit in some numeric answers and one terminal period or exclamation mark.

| Family | Both variants correct | Individual correct | Reply changed |
| --- | --- | --- | --- |
| arithmetic | 20/20 (100.00%) | 40/40 (100.00%) | 20 |
| comparison | 20/20 (100.00%) | 40/40 (100.00%) | 20 |
| compass | 0/20 (0.00%) | 0/40 (0.00%) | 0 |
| groups | 20/20 (100.00%) | 40/40 (100.00%) | 20 |
| logic | 0/20 (0.00%) | 20/40 (50.00%) | 20 |
| overall | 60/100 (60.00%) | 140/200 (70.00%) | 80 |

## Conversation

Two AI reviewers scored [24 anonymous four-turn conversations](v3_results/blind.json). The authors assigned A and B randomly per dialogue. Each reviewer used 0 for a miss, 1 for a generic or weak response and 2 for natural, meaningful engagement. The replies are fixed and the same user turns are replayed regardless of the response. These are subjective AI ratings on a small sample, with no human panel.

| Judge | Prefer Listener | Prefer V3 | Tie | Listener follow-ups / 2 | V3 follow-ups / 2 |
| --- | --- | --- | --- | --- | --- |
| rater1 | 9 | 10 | 5 | 0.319 | 0.292 |
| rater2 | 11 | 8 | 5 | 0.417 | 0.361 |

Judges agreed on the preferred side or tie in 21/24 conversations. Both scored 58/96 V3 replies as misses and 52/96 for Listener. The small mean decline gives no evidence of better conversation. In D01 a user wanted a short message about a family truck. Both systems saw the word toast and switched to breakfast. [Rating details](v3_results/ratings.json) and [assignment key](v3_results/key.json) are included.

Separate [development logs](v3_results/development.json) cover 53 scripted dialogues and 251 messages. In one, the model compared a train and a bus, recommended the cheaper bus, explained why and switched to the train for speed. These scripts helped check mechanisms and are excluded from the blind score.

## Public tests

On the [GSM8K test split](https://github.com/openai/grade-school-math) only raw questions were submitted. A fresh session had to return a number equal to the reference with no prose. V3 gave 743 numeric replies and 51 correct. Listener gave 642 numeric replies and 15 correct. The [scoring record](v3_results/v3-500m-gsm.json) retains numeric answers and pass flags.

For [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) every input was sent directly in a reset session with no examples. Only case and whitespace are normalized. There is no answer extraction, special multiple-choice formatting, retry or partial credit. Some failures may reflect the output format. [V3 scores by item](v3_results/v3-500m-bbh.json) use 1 for success, 0 for mismatch and −1 for invalid. The pooled result counts all questions equally.

| Task file | Listener | V3 | Cases |
| --- | --- | --- | --- |
| boolean expressions | 0 | 250 | 250 |
| causal judgement | 0 | 0 | 187 |
| date understanding | 0 | 0 | 250 |
| disambiguation qa | 0 | 0 | 250 |
| dyck languages | 0 | 250 | 250 |
| formal fallacies | 0 | 0 | 250 |
| geometric shapes | 0 | 0 | 250 |
| hyperbaton | 0 | 0 | 250 |
| logical deduction five objects | 0 | 0 | 250 |
| logical deduction seven objects | 0 | 0 | 250 |
| logical deduction three objects | 0 | 0 | 250 |
| movie recommendation | 0 | 0 | 250 |
| multistep arithmetic two | 250 | 250 | 250 |
| navigate | 0 | 0 | 250 |
| object counting | 0 | 144 | 250 |
| penguins in a table | 0 | 0 | 146 |
| reasoning about colored objects | 0 | 0 | 250 |
| ruin names | 0 | 0 | 250 |
| salient translation error detection | 0 | 0 | 250 |
| snarks | 0 | 0 | 178 |
| sports understanding | 0 | 0 | 250 |
| temporal sequences | 0 | 0 | 250 |
| tracking shuffled objects five objects | 0 | 0 | 250 |
| tracking shuffled objects seven objects | 0 | 0 | 250 |
| tracking shuffled objects three objects | 0 | 0 | 250 |
| web of lies | 0 | 250 | 250 |
| word sorting | 0 | 0 | 250 |

For context, [Hugging Face’s published instruction-model table](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct#instruction-model) reports 7.43% and 26.8% on five-shot GSM8K, and 27.3% and 30.7% on three-shot BBH, for SmolLM2-360M-Instruct and Qwen2.5-0.5B-Instruct respectively. The prompts, scoring and parameter conventions differ from this run. Those models were not loaded or tested here. This is insufficient to rank the systems head to head.

## Earlier suites

| System | Primary regression |
| --- | --- |
| random | 0/224 (0.00%) |
| rules | 73/224 (32.59%) |
| core | 197/224 (87.95%) |
| Listener | 182/224 (81.25%) |
| Zero-backpropagation-500m V3 | 191/224 (85.27%) |

The older random baseline uses the Core graph. Core is the earlier 1,612,874-parameter single-turn model. Its higher score on the primary regression illustrates the cost of routing queries among conversational and formal modules. [All V3 regression cases](v3_results/regression.json) include the model responses and labels.

## Memory and performance

| V3 configuration | Load s | Median ms | p95 ms | Replies/s | Peak MiB | Matches full chat |
| --- | --- | --- | --- | --- | --- | --- |
| full | 1.55 | 71.19 | 77.13 | 13.98 | 1405.3 | 96/96 |
| small | 0.11 | 7.88 | 9.34 | 127.58 | 89.3 | 96/96 |
| reset | 1.72 | 69.49 | 74.94 | 14.29 | 1405.3 | 50/96 |

Sequential runs on a Ryzen 9 9950X in separate Python processes. The 96 short turns exclude model loading, UI and the subsequent memory probe. The process peak includes loading. Reset mode clears the full model before every turn. Changed responses demonstrate state dependence, without establishing that the changes helped. Longer messages and longer histories cost more time.

After 110 intervening messages the [full version](v3_results/control_full.json) recalled the made-up definition of kervinox while [small](v3_results/control_small.json) had evicted it. After 128 intervening topic turns the full system passed five substring probes on its name memory, corrected preference, transitive order, nested location and a novel word. [Retention tests](v3_results/retention.json) also verify reset. The oldest-slot test moves a record there directly. A real 13,411-turn session was not tested.

The [input boundary check](v3_results/context.json) pads a two-link comparison with one repeated word and reverses the question. Blank or invalid answers get no credit. This probes propagation across filler, with much lower semantic complexity than long prose.

| Input tokens | Expected | Observed | Seconds |
| --- | --- | --- | --- |
| 64 | yes | Yes | 0.120 |
| 64 | no | No | 0.114 |
| 512 | yes | Yes | 0.472 |
| 512 | no | No | 0.475 |
| 1536 | yes | Yes | 1.289 |
| 1536 | no | No | 1.240 |
| 3072 | yes | Yes | 2.426 |
| 3072 | no | No | 2.512 |
| 3073 | reject | Turn exceeds 3072 tokens | 0.000 |

Each of the Radeon AI PRO R9700 and RX 7900 XT passed 687,044,592 [isolated threshold comparisons](v3_results/gates.json) over 24 synthetic inputs with zero mismatches. Both also matched [the attention reference](v3_results/gpu.json) for 134,110 scores, 10 winners, 7,680 projected bits and 30,898,944 shifted bits per device. These checks establish numerical agreement on the sampled data. All language inference used the CPU.

