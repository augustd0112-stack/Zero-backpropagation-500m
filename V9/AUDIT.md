# V9 audit

Sealed numerical archive SHA-256 is 9e5a8d656ef5d92511423ae026c13c5da288870ef3a5dfbeb557e59e2da19bf7. Both the full compiler and a separate assembly from a regenerated graph prefix produced these bytes. The preserved preview has a different fingerprint. See results/preview_manifest.json and the five changed source files in results/preview/source.

## Accounting

| Item | Count |
|---|---:|
| Sparse coefficients | 340,249,218 |
| Biases and thresholds | 137,034,779 |
| Recurrent links | 510,702 |
| Episodic bank including codec | 22,166,164 |
| Physical total | 499,960,863 |
| Masks charged separately | 800 |
| Total if each mask is charged | 499,961,663 |

The sharing control saved 112,514,984. V9 reinvested 112,515,675. The net change relative to the previous 499,960,172-coefficient model was +691. It leaves 38,337 free after counting scheduling masks.

Direct math additions including new chart splits cost 78,867,652 (70.09% of the net change from the control). Relation, logic and sequence additions cost 33,548,084 (29.82%). The residual +99,939 comes from interactions with existing circuits. These figures follow compiler module boundaries. The requested 80/20 split was approximate. V9 allocates a larger fraction to general abilities than that target.

The earlier packed base used 67,595,336 coefficients. The unshared V8 Experimental compiler attributed 346,738,295 to math and 85,626,541 to other extensions. Charging the sharing reduction against math gives an estimated cumulative math fraction of 72.41%. This attribution changes if shared components are assigned in a different order.

| Compiler component | Direct count |
|---|---:|
| strings9 | 6,981,403 |
| discourse9 | 17,953,118 |
| deduce9 | 8,613,563 |
| xlogic | 14,263,551 |
| logic | 72,586,975 |
| story9 | 46,780,991 |
| proportion9 | 75,291 |
| batches9 | 30,971,568 |
| xcomparative | 1,356,004 |
| xratio | 29,893,629 |
| xunits | 43,865,205 |
| xevents | 9,373,332 |
| xsearch | 149,614,393 |
| verify9 | 368,075 |
| people | 949,285 |
| companion | 219,636 |

## Strengths and gaps

| Suite | V8 Experimental | Preview | Revised V9 |
|---|---:|---:|---:|
| gsm | 188/1319 | 184/1319 | 185/1319 |
| svamp | 332/1000 | 357/1000 | 352/1000 |
| easy | 57/200 | 58/200 | 58/200 |
| stress | 160/160 | 160/160 | 160/160 |
| reasoning | 20/180 | 17/180 | 18/180 |
| external | 53/160 | 53/160 | 53/160 |
| fresh | 49/120 | 50/120 | 50/120 |
| blind | 30/140 | 30/140 | 30/140 |

For each math test, consider an oracle that preserves the current correct replies and salvages every other prompt where a recorded quantity equals the reference. It cannot invent a new value. This is a diagnostic ceiling for reranking this recorded set, with no oracle available to the actual model.

- **gsm** has 185 correct, 93 misses with a matching proposal, and 1041 without one. The optimistic total is 278/1319 (21.08%). There were 268 replies without a bare number.
- **svamp** has 352 correct, 143 misses with a matching proposal, and 505 without one. The optimistic total is 495/1000 (49.50%). There were 17 replies without a bare number.

The 40% GSM8K target requires at least 528 correct answers. Even after perfect recovery of all observed candidates, at least 250 more problems would need new answers. Missing candidates include failures to parse quantities, representation gaps, suppressed proposals and missing equation forms. This measurement does not identify a unique cause.

Two external software controls use the same numerical scoring. The cue rule picks a percentage, product, difference or sum based on lexical cues. Each of 32 random-weight controls uses a six-input, four-output linear selector on those same choices. These are weak sanity checks with no comparable language capacity. They do not represent randomization of the 500M network.

| Test | Rule | Mean random correct ± sample SD | V9 |
|---|---:|---:|---:|
| gsm | 30/1319 | 14.19 ± 9.36 of 1319 | 185/1319 |
| svamp | 121/1000 | 52.56 ± 38.92 of 1000 | 352/1000 |

## Older development prompts

Developer probes only. The revision used these forms to diagnose structural errors. A reverse query can have more than one valid answer even when the scoring key accepts only one owner.

| Group | V8 Experimental | Preview | Revised V9 |
|---|---:|---:|---:|
| search | 18/18 | 18/18 | 18/18 |
| events | 40/42 | 38/42 | 40/42 |
| fraction | 44/44 | 44/44 | 44/44 |
| other | 96/96 | 93/96 | 93/96 |
| units | 33/35 | 30/35 | 33/35 |
| comparison | 38/38 | 18/38 | 38/38 |
| order | 26/26 | 26/26 | 26/26 |
| Total | 295/299 | 267/299 | 292/299 |

## Controlled reasoning depth

Depth is defined by the test generator. It counts expression height, the length of a comparison path or the number of implication rules. The controlled vocabulary and repeated forms make these tests much easier than open-ended language.

| Task | Depth 2 | Depth 4 | Depth 8 | Depth 16 |
|---|---:|---:|---:|---:|
 | age | 8/8 | 8/8 | 8/8 | 8/8 |
 | age_reworded | 8/8 | 8/8 | 8/8 | 8/8 |
 | boolean | 8/8 | 8/8 | 8/8 | 8/8 |
 | deduction | 8/8 | 8/8 | 8/8 | 8/8 |
 | integer | 8/8 | 8/8 | 8/8 | 8/8 |

## Context and execution

Native guarded execution and Radeon hybrid execution agreed with the unguarded path on 49 turns. The replay used AMD Radeon AI PRO R9700 with driver 3686.0 (PAL,LC), 6 graph calls and 5 attention calls. See results/parity-v9.json for the individual observations. The 54 same-length bank comparisons, exhaustive ID round-trip and 81 CPU versus GPU memory tests check the storage path. They do not test semantic understanding.

The input tests place a two-hop comparison before repeated filler words. Each row is a single prompt. Passing this test alone cannot establish broad long-context reasoning.

| Tokens | Expected | Accepted | Output |
|---|---|---|---|
| 64 | yes | True | Yes |
| 64 | no | True | No |
| 512 | yes | True | Yes |
| 512 | no | True | No |
| 1536 | yes | True | Yes |
| 1536 | no | True | No |
| 3072 | yes | True | Yes |
| 3072 | no | True | No |
| 4096 | yes | True | Yes |
| 4096 | no | True | No |
| 8192 | yes | True | Yes |
| 8192 | no | True | No |
| 8193 | reject | False | Turn exceeds 8192 tokens |

Weight archive 1,126,689,142 bytes. Unpacked sparse rows 4,366,411,092 bytes. Activation arena 196,340,717 bytes. The history bank and other runtime allocations are additional. Timings include concurrent activity and a two-logical-processor cap.

| Suite | Graph calls | Median ms | p95 ms | Peak process bytes |
|---|---:|---:|---:|---:|
| gsm | 0 | 116.30 | 276.93 | 5,128,667,136 |
| svamp | 0 | 93.48 | 319.64 | 5,123,919,872 |
| easy | 9 | 99.56 | 184.32 | 5,128,667,136 |
| stress | 96 | 153.35 | 348.35 | 5,123,919,872 |
| reasoning | 7 | 138.84 | 296.72 | 5,123,919,872 |
| external | 31 | 116.64 | 271.98 | 5,123,919,872 |
| fresh | 11 | 129.13 | 317.54 | 5,123,919,872 |
| blind | 12 | 109.51 | 305.57 | 5,123,919,872 |

The sequential text scan and final math readout use native CPU execution. A GPU-backed client can have zero graph calls on a single-turn suite. OpenCL is used for active graphs, history search from 1,024 excerpts, and shifts from 8,192. The isolated storage test in results/memory.json is more representative of a single running client than results/memory_concurrent.json, where competing evaluations severely delayed the GPU queue.

The microbenchmarks below use resident device weights and the same initial states on both devices. Read is one token tick. Final bypass is one final tick with conditional blocks bypassed. The microbenchmarks exclude host transfers.

| Stage | GPU ms | CPU ms | Differing activations |
|---|---:|---:|---:|
| read | 5.586 | 1.626 | 0 |
| final_bypass | 157.735 | 17.838 | 0 |
