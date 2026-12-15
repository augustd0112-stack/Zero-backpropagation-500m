# Neural Lego Listener

Double-click [Run-Chat.cmd](Run-Chat.cmd) or [NeuralLegoListener.exe](dist/NeuralLegoListener.exe). If using the research ZIP, extract it first. The 64-bit Windows executable also works by itself. It bundles the neural network, tokenizer, native CPU kernel and desktop chat client. No installation, internet connection, API key or GPU is required.

Press **Enter** to send, **Shift + Enter** to add a line, and **Ctrl + N** or **New chat** to clear the conversation. The client keeps your conversation in memory for this session. Closing the program clears it. It has no account, autosave, microphone or online service.

This is an experimental text chatbot. It can follow a short exchange, ask about something you mentioned, recall facts, follow simple corrections and use a small set of reasoning skills. It often repeats itself or responds to the wrong detail. It cannot reliably discuss arbitrary subjects. Its reasoning is strongest when a message fits one of its supported structures.

## What a conversation sounds like

This is from the [packaged client test](voice_results/app.json), which ran a real Tk window with its display hidden.

> **You** · Hi, my name is Wrenley.  
> **Listener** · Hi, Wrenley! How is your day going?  
> **You** · I like taking photos.  
> **Listener** · What draws you to taking photos, the light or the moment you capture?  
> **You** · the first one  
> **Listener** · Let's focus on the light. One possibility is that a change in viewpoint can lead to a different story about the same place.  
> **You** · what is my name?  
> **Listener** · You asked me to call you Wrenley.

In a [fresh evaluation](voice_results/blind.json), a speaker forgot the word for chair and got “Oh no. Did you find a way around it?” Another speaker shared how good it felt to be recognized at a store. The model asked “How is it going with your name?” and later wandered into comedy. The model can generate a grammatical sentence while failing to follow the speaker.

## What is in the 500 million

The model was built from mathematical gates, explicit linguistic features, manually authored phrase fragments, small factual associations and memory circuitry. No gradients, fitting, training examples, distillation or pretrained weights were used to build it. The earlier model was kept frozen. The new compiler regenerates the network from source and never reads earlier weights. All session updates change activations only.

| Physical coefficient | Count |
| --- | ---: |
| Signed sparse synapses | 75,680,499 |
| Neuron thresholds | 25,909,717 |
| Unit register links | 387,647 |
| Turn attention, value projection and memory shifts | 398,022,137 |
| **Total** | **500,000,000** |

There are **zero trainable parameters**. The count includes repeated fixed coefficients at separate physical locations. A zero threshold counts once. Unit register gains in the sparse link format are implicit. Wire addresses, phase scheduling, vocabulary spellings, activations and repeat uses of a circuit do not count. The archive [models/listener-500m.npz](models/listener-500m.npz) occupies 222,279,553 bytes compressed. The [manifest](voice_results/freeze.json) includes exact hashes and counts by circuit.

**79.6% goes to cross-turn memory alone.** Much of the remainder implements reasoning over a 576-entry relation bank. Many coefficients have identical values. Counting them says little about the independent information in this system. A smaller version produced every reply in the short comparison identically. The demonstrated benefit of the extra space is longer retrieval and room for more relations.

## How the computation works

[The compiler](dialogue_v2/compile_listener.py) selects the [second dialogue grammar](dialogue_v2/conversation.py) and calls [the shared assembler](chat_compile.py). The base [circuit library](circuits.py) emits sparse rows implementing `1[sum(w_i x_i) >= threshold]`. On Boolean inputs a unit-weight row with threshold equal to its fan-in computes AND, and threshold one computes OR. A weight of −1 with cutoff zero computes NOT. Two ANDs and an OR can select one of two signals. A first-match mask for condition i inhibits every matching condition after it. This lets mutually exclusive choices combine through an OR without corrupting a copied token code. Simultaneous register writes carry results across input tokens, reasoning steps and dialogue turns.

The [tokenizer and executor](chat_engine.py) map spelling to 16-bit IDs and present lexical type, numeric bits, phase markers and one-token lookahead. The [native code](turn_kernel.c) evaluates weighted rows, synchronous links and hard attention. The network gets up to 1,157 scheduled padding steps with an early exit on unchanged recurrent state. The host handles spelling, spacing, capitalization and the session loop. Parsing, comparison, reasoning, dialogue selection and output word choice are compiled into the tensors. The older [core circuit notes](ARCHITECTURE.md) explain the arithmetic, language, relation and list modules. Their single-turn runtime and limits refer to the earlier system.

The second design adds a short phrase detector. A determiner opens a three-word window. A right boundary closes a candidate span, and filters reject some unlikely endings. A 16-bit head and a four-token phrase pointer can survive into the next turn. Separate person, emotion, intent and event indicators influence whether the network asks about a story, discusses a topic, recalls a fact or uses a more exact circuit. There are 1,914 persistent dialogue bits and 43,216 persistent graph bits. This mechanism can still confuse a subject with a nearby object. It cannot parse unrestricted English.

The grammar combines a limited inventory of authored clauses with semantic fields for 355 topics, recent state, new words copied from the speaker and computed answers. It does not store whole user questions paired with answers. The model selects up to 65 token slots in parallel. Free-form generation, broad world knowledge and flexible reasoning about arbitrary situations remain unsolved.

### Exact history attention

For each bit x,y, a gate computes `b = 1[x+y >= 2]`. The value `2b − x − y` is zero for agreement and −1 for disagreement. Summing 16 such terms and testing against zero therefore detects equal IDs exactly. In a turn of width K, a head with presence bit p passes if `matches + Kp >= K+1`. It needs a present query and at least one matching word. Eight heads use the latest informative words, with vote weights 10 through 3 and offset −1. Hard attention selects the highest positive score and breaks ties by recency. A zero result supplies no episode.

Each head uses 97 coefficients per candidate word for equality, one pooling coefficient per word and two presence and threshold coefficients. The bank also has nine scoring coefficients per turn and 32 shift and projection coefficients per retained word. Its cost is `8(98K+2) + 9 + 32K = 816K + 25`. The compiler chooses the number and widths of real positions to fit the remaining capacity. Here `816 × 487,357 + 25 × 13,553 = 398,022,137`.

The most recent 6,753 user messages retain their first 48 lexical entries each. One position retains 37 and 6,799 older positions retain 24 each. Entries include numbers and apostrophes. This is a bank of excerpts, with separate dialogue bits for the program's last actions. It does not hold complete chat transcripts. Support for 13,553 positions does not imply coherent 13,553-turn dialogue. More occupied slots also increase retrieval latency.

Each input is limited to 3,072 tokens. Decimal tokens have at most ten digits and must fit an unsigned 32-bit field. The 6,992 base IDs leave 58,543 IDs for new spellings per session. Unknown names can be copied without understanding them. New chat resets the dictionary and memory.

## Evaluation of Listener

A separate assistant authored [20 conversations](voice_blind.py) of four user turns each. The first model's problems motivated a new architecture. These fresh conversations were kept separate from development and their generator hash was committed before the new freeze. Both systems were frozen before comparison. No evaluation answers were used to fit weights. The prompts are scripted and do not adapt to either system's replies. The [first model report](FIRST_CHAT.md) preserves the earlier evaluations separately.

Both networks produced 80 nonempty replies. Listener gave 74 distinct replies and the first version gave 79. Two fresh AI reviewers independently read only the [anonymous transcript](voice_results/blind.json), with side labels randomized for each conversation. They used the same underlying assistant model, so these are two readings with potentially correlated biases. There were no human judges.

| System | Reviewer | Unrelated or serious misreading | Generic, awkward or weakly related | Natural and meaningfully responsive | Mean out of 2 |
| --- | --- | ---: | ---: | ---: | ---: |
| First chat | 1 | 65 | 13 | 2 | 0.213 |
| First chat | 2 | 70 | 8 | 2 | 0.150 |
| Listener | 1 | 30 | 42 | 8 | 0.725 |
| Listener | 2 | 34 | 39 | 7 | 0.663 |

Both reviewers preferred Listener on **20 of 20** whole conversations. They agreed on the individual score in 75 of 80 turns for each system. For Listener they both rated **7 of 80** fully responsive and **30 of 80** seriously off track. On the 60 follow-up turns alone, Listener averaged 0.625 out of 2 across judges. Preference between two weak systems is a relative measure. Read the [first review](voice_results/rater1.json), [second review](voice_results/rater2.json), [assignment key](voice_results/key.json) and [decoded ratings](voice_results/ratings.json). These scores measure a small set of ordinary conversations. They do not establish general intelligence.

### Memory, speed and controls

The following are separate CPU processes on a Ryzen 9 9950X, using Python 3.12.10 and NumPy 2.5.1. Reported latencies time reply generation on the 80 turns and exclude loading, resetting and drawing the window. Peak working set is measured through that run, before the extra retention probe. Other workloads can affect timings. During the earlier paired comparison Listener's median was 70.30 ms.

| Run | Identical to original Listener responses | Load | Median | p95 | Replies/s | Peak MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Listener 500M](voice_results/control_full.json) | 80/80 | 1.67 s | 58.52 ms | 70.59 ms | 16.71 | 1,322 |
| [Listener 5,790,093](voice_results/control_small.json) | 80/80 | 0.04 s | 3.13 ms | 4.12 ms | 319.61 | 60.5 |
| [500M reset each turn](voice_results/control_reset.json) | 38/80 | 1.62 s | 58.88 ms | 71.88 ms | 16.56 | 1,322 |

Resetting changed 42 of 60 follow-ups. This demonstrates state dependence, which includes simple wording rotation. The smaller system has 96 excerpt positions and 48 relation slots. After 110 intervening messages it failed to retrieve a made-up definition that the larger version retrieved verbatim apart from formatting. After 128 intervening messages the full system passed [five targeted probes](voice_results/retention.json) for a name, corrected color, transitive comparison, location and quoted definition. Reset cleared the name. A synthetic test also placed a message directly into the oldest slot and recovered it.

On [public short-answer regression tests](voice_results/regression.json) Listener got 182/224 and 102/110 exact matches with state reset per problem. The primary set gave 20/20 arithmetic, 18/24 deduction and 15/20 planning. It got all six problems marked depth ten. Depth counts required links or operations, not internal reasoning steps. The earlier single-turn [Core](results/core.json) got 197/224, a [rule baseline](results/rules.json) got 73/224 and a [randomized Core](results/random.json) got 0/224. The random baseline alters signs and cutoffs at the smaller Core topology. These are checks on the short-answer suite only. The original evaluation is now public, so this is a regression measurement.

Both AMD boards, the Radeon AI PRO R9700 and RX 7900 XT, produced zero mismatches on [621,833,208 isolated gate checks per board](voice_results/gates.json). On [synthetic attention tests](voice_results/gpu.json), the CPU and each GPU matched the reference on 135,530 scores, 10 winners, 7,680 projected bits and 31,226,112 shifted bits. These checks establish numerical agreement for the tested circuits. The desktop chat runs on CPU.

## Reproduction

Run commands from the extracted project root. For the source version use 64-bit Python 3.12 and install NumPy and psutil. The included Windows library is sufficient. To recompile the library use MSVC with `.\turn_native.cmd` in a separate copy, since the verification manifest checks the distributed DLL's precise hash.

```powershell
py -3 -m pip install numpy==2.5.1 psutil==7.2.2
py -3 voice_freeze.py
py -3 listener.py
py -3 listener.py --terminal
py -3 listener.py --model models/listener-small.npz --terminal
```

In the terminal use `:new` or `:quit`. To reconstruct both networks without overwriting the originals, run the following. The compact build reproduced its archive byte for byte in this environment. Different ZIP libraries may change byte hashes.

```powershell
py -3 dialogue_v2/compile_listener.py --small --out models/rebuilt-small.npz
py -3 dialogue_v2/compile_listener.py --out models/rebuilt-full.npz
py -3 listener.py --model models/rebuilt-full.npz --terminal
```

Run the following in a working copy to preserve the recorded evidence. Scripts rewrite results and timings. The two original qualitative judgments are data. The scoring script verifies the transcript they refer to and recalculates the totals. Re-evaluating the conversations independently requires fresh reviews.

```powershell
py -3 voice_dev.py --full
py -3 compare_chat.py
py -3 rate_chat.py
py -3 voice_controls.py full
py -3 voice_controls.py small
py -3 voice_controls.py reset
py -3 voice_retention.py
py -3 voice_regression.py
py -3 evaluate.py core
py -3 evaluate.py rules
py -3 evaluate.py random
py -3 listener.py --test-client voice_results/client-check.json
```

The `voice_` filenames refer to the second text dialogue design. Optional GPU verification needs two supported OpenCL devices and drivers. To package locally, install PyInstaller. The model and client themselves have no runtime dependency on OpenCL or PyInstaller.

```powershell
py -3 -m pip install -r verification-requirements.txt
py -3 verify_attention.py models/listener-500m.npz voice_results/gpu.json
py -3 gpu_verify.py models/listener-500m.npz voice_results/gates.json
py -3 -m pip install pyinstaller==6.22.3
.\listener_package.cmd
py -3 package_chat.py
```

