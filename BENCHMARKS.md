# Neural Lego · Experimental record

**Core and Atlas each answered 197 of 224 primary questions correctly (87.95%).** Both achieved 192/192 within the specified grammar and 5/32 on broader questions. More graph memory had a measurable effect on long contexts. It did not raise short-question accuracy. No evidence here establishes general conversation or open-domain competence.

## How the test was separated

A separate evaluation agent received the target task formats and answer conventions. It generated the primary set without inspecting the model or development cases. Its seed commitment and generator hash were returned before the combined model existed. The implementation and evaluation agents share the same underlying assistant, so this is an internal blind test. These are designed examples, with repeated families and small category sizes, and do not sample real user traffic.

The six weight archives, compiler, inference code, primary generator and baseline code were hashed before importing the primary cases for scoring. The supplementary set was written separately after implementation to cover additional abilities. Source and archive hashes remain unchanged. The two evaluation sets have no normalized prompt overlap with each other, the integrated development suite or the language checks. Individual vocabulary, operations, grammar families and factual associations are engineering inputs. Factual recall measures access to those associations.

Exact match ignores case, whitespace differences and trailing question marks, periods and exclamation marks. No semantic judge or partial credit was used. Every answer, including each unsupported response, is retained in [results](results). The primary generator is [holdout.py](holdout.py), and [challenge.py](challenge.py) generates the supplementary set.

## Primary evaluation


| System | Parameters | Public dev | In scope | Broader | Overall | Accuracy | Correct per M parameters |
|---|---|---|---|---|---|---|---|
| seed | 27,285 | 55/283 | 17/192 | 0/32 | 17/224 | 7.59% | 623.05 |
| syntax | 146,252 | 207/283 | 45/192 | 2/32 | 47/224 | 20.98% | 321.36 |
| core | 1,612,874 | 283/283 | 192/192 | 5/32 | 197/224 | 87.95% | 122.14 |
| wide | 9,221,780 | 283/283 | 192/192 | 5/32 | 197/224 | 87.95% | 21.36 |
| long | 46,300,276 | 283/283 | 192/192 | 5/32 | 197/224 | 87.95% | 4.25 |
| atlas | 101,419,828 | 283/283 | 192/192 | 5/32 | 197/224 | 87.95% | 1.94 |
| random | 1,612,874 | — | 0/192 | 0/32 | 0/224 | 0.00% | 0.00 |
| rules | — | — | 73/192 | 0/32 | 73/224 | 32.59% | — |

The per-million column is the number of exact matches in this fixed set divided by millions of parameters. It favors small specialists, including those that guess “unknown” on unrecognized inputs. It should be read together with raw accuracy, supported tasks and context depth.

The random control retains Core topology, connection magnitudes and register copies. It independently randomizes synapse signs and draws integer thresholds from −1 through 2, using seed 619837. This demolishes most token codes and is a sanity check only. The rule baseline uses a restricted expression parser with precedence, first differences and direct one-hop text retrieval. It has no inflection engine, fact database or multi-hop search. It is intentionally modest. These results do not establish an advantage over an equivalently engineered software system.

### Performance by task


| Primary category | Core | Atlas | Rules | Random |
|---|---|---|---|---|
| arithmetic | 20/20 | 20/20 | 16/20 | 0/20 |
| comparison | 20/20 | 20/20 | 5/20 | 0/20 |
| composition | 8/8 | 8/8 | 0/8 | 0/8 |
| deduction | 24/24 | 24/24 | 14/24 | 0/24 |
| error_detection | 6/6 | 6/6 | 3/6 | 0/6 |
| grammar | 4/4 | 4/4 | 0/4 | 0/4 |
| induction | 12/12 | 12/12 | 4/12 | 0/12 |
| inventory | 8/8 | 8/8 | 0/8 | 0/8 |
| knowledge | 16/16 | 16/16 | 0/16 | 0/16 |
| language | 16/16 | 16/16 | 0/16 | 0/16 |
| location | 16/16 | 16/16 | 2/16 | 0/16 |
| memory_color | 8/8 | 8/8 | 8/8 | 0/8 |
| memory_owner | 8/8 | 8/8 | 8/8 | 0/8 |
| open/composition | 0/6 | 0/6 | 0/6 | 0/6 |
| open/induction | 1/4 | 1/4 | 0/4 | 0/4 |
| open/language | 2/6 | 2/6 | 0/6 | 0/6 |
| open/math | 1/6 | 1/6 | 0/6 | 0/6 |
| open/memory | 0/4 | 0/4 | 0/4 | 0/4 |
| open/reasoning | 1/6 | 1/6 | 0/6 | 0/6 |
| planning | 20/20 | 20/20 | 7/20 | 0/20 |
| verification | 6/6 | 6/6 | 6/6 | 0/6 |

**Language coherence.** Exact target sentences matched on all 16 language, 8 transformation-composition and 4 grammar-correction questions. The generated families reuse subjects and verbs. The network passed 2 of 6 broader language prompts. These scores measure agreement with short reference strings. No human fluency rating, sustained dialogue or long-form generation was demonstrated.

**Depth.** The evaluator annotated the number of required operations, links or transformations. A zero can mean no witness. The histogram below covers only the 192 in-scope questions. It does not measure neural layer count.

| Depth | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Correct | 15/15 | 78/78 | 25/25 | 33/33 | 10/10 | 5/5 | 8/8 | 5/5 | 4/4 | 3/3 | 6/6 |

## Supplementary evaluation

The extra set contains 102 targeted tasks and eight changed phrasings. Core and Atlas each scored 106/110 (96.36%), including 4/8 changed phrasings. The rule baseline got 4/110 and the randomized network 0/110. These probes emphasize implemented features and are reported separately.

| Supplementary category | Core | Atlas | Rules | Random |
|---|---|---|---|---|
| additive_sequence | 5/5 | 5/5 | 0/5 | 0/5 |
| conjunction | 12/12 | 12/12 | 4/12 | 0/12 |
| equations | 14/14 | 14/14 | 0/14 | 0/14 |
| interleaved_sequence | 5/5 | 5/5 | 0/5 | 0/5 |
| language_composition | 6/6 | 6/6 | 0/6 | 0/6 |
| median | 4/4 | 4/4 | 0/4 | 0/4 |
| nested_capital | 4/4 | 4/4 | 0/4 | 0/4 |
| nested_color | 4/4 | 4/4 | 0/4 | 0/4 |
| nested_family | 4/4 | 4/4 | 0/4 | 0/4 |
| open/additive_sequence | 1/1 | 1/1 | 0/1 | 0/1 |
| open/equations | 0/2 | 0/2 | 0/2 | 0/2 |
| open/interleaved_sequence | 1/1 | 1/1 | 0/1 | 0/1 |
| open/sorting | 0/2 | 0/2 | 0/2 | 0/2 |
| open/transfer | 2/2 | 2/2 | 0/2 | 0/2 |
| range | 4/4 | 4/4 | 0/4 | 0/4 |
| semantic_roles | 6/6 | 6/6 | 0/6 | 0/6 |
| sorting | 12/12 | 12/12 | 0/12 | 0/12 |
| transfer | 10/10 | 10/10 | 0/10 | 0/10 |
| word_lists | 12/12 | 12/12 | 0/12 | 0/12 |

## Where the network fails

Among the 27 primary misses, 23 outputs were “unknown”, one was “error” and three were other incorrect responses. The averaging request below activates the progression circuit. The transfer example with packs and losses is interpreted as one quantity event. An accepted prompt can be more misleading than a refusal to answer. There is no calibrated confidence estimate.


| Prompt | Reference | Actual |
|---|---|---|
| All fens are rens. No rens are gray. Can a fen be gray? | no | unknown |
| Reverse the letters in planet. | tenalp | planet in letters the |
| If a box holds 4 pens and I have 3 full boxes, then lose 2 pens, how many pens remain? | 10 | 1 |
| Ira is older than Jo but younger than Lin. Who is the oldest? | Lin | unknown |
| Find the average of 14, 24, and 34. | 24 | 44 |
| A green cup sits next to a pink mug. What color is the mug? | pink | unknown |
| Ava has a kite. She loans it to Ben. Who has the kite now? | Ben | unknown |
| The vase was red until I painted it blue. What color is the vase now? | blue | unknown |
| Kai placed the ticket in a book. He put that book in a bag. Where is the book? | bag | unknown |
| Mo is the mother of Ada. Ada is the mother of Ty. Who is Ty's maternal grandmother? | Mo | unknown |

Additional audit examples outside the score show why natural phrasing matters. A parent question can be parsed as a statement with “who” as its subject. Ownership is stored item first, so a subsequent “she” can bind to the item. The ledger returns 7 for “Ada has 5 books. Ada buys 2 apples. How many books does Ada have?” because it has no separate item dimension. The frozen weights retain these faults.

## Memory and reasoning scale

Each nonzero memory size adds physical binding slots, cross-slot equality tests and first-arrival links. The ordered location chain at capacity returned the correct final token in all four full profiles. One extra link evicted the first fact in all four. At the 3,072-token limit, all four kept a fact through empty delimiters and rejected token 3,073. That boundary probe measures input framing. The separate distractor tests carry meaningful clauses. The maximum primary test length was 193 tokens.


| Model | Stored edges | Full chain tokens | Chain ms | Plain route hops | Shuffled proof hops | Cyclic route hops | Facts across two queries |
|---|---|---|---|---|---|---|---|
| core | 48 | 244 | 35.1 | 48 | 16 | 8 | 48 |
| wide | 160 | 804 | 313.5 | 64 | 100 | 48 | 160 |
| long | 384 | 1924 | 1929.6 | 64 | 250 | 64 | 384 |
| atlas | 576 | 2884 | 5224.5 | 64 | 490 | 64 | 576 |

Values are the largest successful probes at the tested sizes. [scaling.py](scaling.py) shuffles implications with a cycle and 12 unrelated edges, adds two looping decoys per route edge and places a second query after intervening facts. Atlas followed 490 implications among 503 edges and planned 64 hops in a 192-edge graph. All models missed the 65-hop route, which exceeds the output bank. These are synthetic probes and reuse fixed patterns. Only the final query in a context is answered.

## Runtime on this machine

Windows 11 x64, Ryzen 9 9950X, Python 3.12.10 and NumPy 2.5.1. The single-thread C engine ran locally on the CPU. Each system was loaded in a fresh process, warmed once, then evaluated with batch size one on the primary set. Times include tokenization and decoding. Throughput divides prompts or input tokens by total prediction time. Load time excludes Python startup, weight hash verification and executable extraction. Peak process working set includes Python, evaluation data and loading overhead. Other project tasks ran during some measurements. Treat these as observed timings, not controlled hardware comparisons.


| System | Load ms | Median ms | p95 ms | Prompts/s | Input tokens/s | Peak MiB |
|---|---|---|---|---|---|---|
| seed | 10.3 | 0.095 | 0.298 | 8207.32 | 251056 | 36.5 |
| syntax | 11.2 | 0.592 | 2.992 | 1061.41 | 32468 | 38.2 |
| core | 21.6 | 4.248 | 20.024 | 147.95 | 4526 | 51.1 |
| wide | 61.3 | 9.512 | 34.258 | 73.11 | 2236 | 118.8 |
| long | 266.4 | 40.446 | 102.885 | 19.88 | 608 | 447.3 |
| atlas | 529.4 | 61.776 | 148.52 | 13.01 | 398 | 935.7 |
| random | 213.1 | 10.296 | 29.494 | 75.43 | 2307 | 91.2 |
| rules | 0 | 0.011 | 0.056 | 54505.2 | 1667275 | 36.3 |

## Circuit verification

The native and independent reference interpreters agreed on 320 synthetic clock and latch tapes (83,520 final wire values) and all 400,792 final wires on each of three Core prompts. The reference executed every padding tick with unbounded Python integer sums and copied state. It shares the tokenizer and framing. See [kernel traces](results/kernel.jsonl).

The component suites passed 5,776 arithmetic checks, 1,320 list checks and 3,422 language checks. Of the latter, 3,265 are lexical self-consistency checks against compiler paradigms. These counts are public development evidence and overlap other checks. The public integrated set includes some of the same language examples.

Both discrete GPUs tested every threshold row with 24 independently generated binary activation patterns. The CPU reference used 64-bit NumPy segmented sums. A passing row audit checks signed arithmetic with the stored coefficients. It does not establish sequential inference speed, convergence or model quality on a GPU.

| Archive | GPU | Rows | Checks | Mismatches |
|---|---|---|---|---|
| core | AMD Radeon AI PRO R9700 | 388,960 | 9,335,040 | 0 |
| core | AMD Radeon RX 7900 XT | 388,960 | 9,335,040 | 0 |
| atlas | AMD Radeon AI PRO R9700 | 25,772,054 | 618,529,296 | 0 |
| atlas | AMD Radeon RX 7900 XT | 25,772,054 | 618,529,296 | 0 |

Weights and source hashes are in [freeze.json](results/freeze.json). Raw per-question evidence is in [Core](results/core.json), [Atlas](results/atlas.json), [rules](results/rules.json), [random](results/random.json) and [supplementary Atlas](results/challenge-atlas.json).
