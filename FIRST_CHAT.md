# The first chat model with 500 million parameters

`models/chat-500m.npz` is an experimental offline dialogue system. It demonstrated direct name recall, some structured reasoning and
retrieval across intervening turns. It failed most conversational tasks. **All 112 replies in the four-turn evaluation matched the much
smaller model word for word.**

## Run locally

From the project root on 64-bit Windows, use Python 3.12, NumPy and the supplied `turn.dll`. The benchmark scripts also use psutil. To
rebuild the CPU library, run `.\turn_native.cmd` with the Microsoft C++ build tools installed. The first command below checks the existing
freeze manifest.

```powershell
py -3 chat_freeze.py
py -3 chat.py --terminal
```

Enter one message per line. Use `:new` to clear session state and `:quit` to exit. For a quick check, enter `Hi, my name is Sunwell.`, then
`What is my name?`. Repeat the question after `:new`. In the local test the model returned Sunwell, then asked for a new name after reset.

## What runs

`chat_compile.py` constructs sparse recurrent threshold circuits and an eight-head memory bank. `conversation.py` compiles authored
linguistic rules and 355 topic records into a dialogue encoder and a response generator. The generator selects and combines authored phrase
fragments, copied spans and outputs from the arithmetic, grammar, list and graph circuits. This limits its vocabulary and sentence
structures. Construction uses no pretrained weights, training examples or weight fitting.

`chat_engine.py` tokenizes input, assigns 16-bit IDs, encodes decimal literals and supplies one token of lookahead. It schedules the native
CPU layers in `turn_kernel.c`, carries state between turns and renders selected tokens with spacing and capitalization. Each threshold unit
emits one when its weighted input sum reaches its cutoff. Registers update simultaneously. The network can stop repeated reasoning steps
early when state no longer changes.

| Stored coefficient group | Count |
| --- | ---: |
| Threshold network synapses | 75,619,414 |
| Unit thresholds | 25,881,685 |
| Recurrent register links | 387,339 |
| Episodic attention, projections and shifts | 398,111,562 |
| **Total** | **500,000,000** |

These counts include repeated coefficients in separately stored positions. They exclude wiring indices, vocabulary strings and live
activations. The bank occupies **79.6%** of the parameter budget. The bank stores `816 * 487457 + 25 * 13866` signed byte coefficients, counting 816 per word position and 25 per turn.
Adding positions expands addressable history without adding new language rules. The compressed archive occupies 222,026,700 bytes. See [the frozen counts and hashes](chat_results/freeze.json).

## What the memory retains

The input ceiling is 3,072 tokens per message and the response has 65 token slots. Each user turn contributes its first 48 words, numbers
or apostrophes to episodic memory. The newest 6,444 positions retain 48 entries each, one retains 41 and the oldest 7,421 retain 24. Up to
eight recent content tokens vote by exact ID matches. The highest positive score wins, with recent entries winning ties. Separate state
carries 576 relation slots, a discourse subject and 1,810 bits of dialogue context.

After 128 intervening topic turns, [five targeted checks](chat_results/retention.json) passed for a name, a corrected color, a comparison,
a location and a quoted definition. A separate test placed an episode directly in the oldest slot and retrieved it. No natural 13,866-turn
conversation was tested.

## Evaluation

The [scripted probes](chat_blind.py) use 28 conversations of four turns each. A lexical pass means the response contained specified cues.
In dialogue 16 every turn passed, yet the system kept repeating fragments about mugs without identifying washing, drying and packing in
order.

| Recorded run | Cue passes / 112 | Follow-ups / 84 | All four turns pass / 28 | Median latency |
| --- | ---: | ---: | ---: | ---: |
| [Chat 500M](chat_results/chat-500m.json) | 50 | 29 | 1 | 83.61 ms |
| [Chat 5,741,741 parameters](chat_results/chat-small.json) | 50 | 29 | 1 | 3.33 ms |
| [Chat 500M reset every turn](chat_results/reset.json) | 47 | 26 | 0 | 79.76 ms |
| [Earlier single-turn core](chat_results/old-core.json) | 0 | 0 | 0 | 2.79 ms |

The 500M run loaded in 1.98 s, averaged 12.11 replies/s and had 95th percentile latency of 95.60 ms. Its process peaked at 1,321 MiB. These
are local CPU measurements on short scripted conversations. On [previously public short-answer regressions](chat_results/regression.json)
it matched 182/224 primary and 102/110 supplementary answers after resetting between problems.

One project assistant [reviewed the 28 dialogues](chat_results/review.json) without seeing cue grades. Mean scores out of two were 0.179
for relevance and correctness, 0.214 for continuity, 0.893 for tone and respect, and 0.143 for usefulness and clarity. The total was
40/224. The model recalled Zorvi but missed the snail's name on the very next turn. It also repeated superseded information.

On [16 separate casual conversations](chat_results/casual.json), a project assistant [rated 80 replies](chat_results/casual_review.json).
Five were meaningfully responsive, 37 generic or weakly related and 38 unrelated or incoherent. The mean was 0.5875/2. Each review used one
AI assistant who knew the system identity. Neither included human ratings or an independent second rater.

## Reproduce the runs

Use a working copy to preserve the original JSON files and their review hashes. The evaluation scripts rewrite the corresponding results.
The earlier core comparison also needs `neural.dll`.

```powershell
py -3 chat_compile.py --out models/rebuilt-chat-500m.npz
py -3 chat_compile.py --small --out models/rebuilt-chat-small.npz
py -3 chat_eval.py chat-500m
py -3 chat_eval.py chat-small
py -3 chat_eval.py reset
py -3 chat_eval.py old-core
py -3 chat_retention.py
py -3 chat_regression.py
py -3 chat_casual_run.py
```

The two optional builds write separate archives. Evaluation uses the original frozen filenames. The qualitative judgments are recorded
separately and require reading the transcripts.
