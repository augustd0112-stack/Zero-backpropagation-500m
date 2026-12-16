# Zero-backpropagation-500m

**Neural Lego** is an offline language model built from hand-designed neural circuits. The compiler turns arithmetic, logic, memory and linguistic rules into fixed weights without training. The newest experimental model is **V9**. [V8 remains the stable release](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v8.0.0).

[**Download V9 for Windows x64**](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/Zero-backpropagation-500m-V9.exe) · [V9 release](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v9.0.0-experimental) · [All scores](SCORES.md) · [Rebuild and verify](VERIFICATION.md) · [All releases](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases)

## V9 results at a glance

V9 scored **35.20% on SVAMP**, up from 33.20% for V8 Experimental. On 100 new prompts targeting the added abilities, V9 answered **41 correctly**, up from 34. Four of the eight gains were on conditional reasoning. The broader blind replay tied at 30/140.

**GSM8K fell from 188 to 185 correct out of 1,319 (14.03%).** The 40% goal remains open. On 1,041 misses the correct value was absent from the recorded math proposals. The harder English suite also fell by two answers. V9 passed all 160 controlled depth tests. Open-ended conversation remains unreliable.

### Download and run

| Version | Windows x64 | Research kit | Weights | Evidence |
|---|---|---|---|---|
| [V9](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v9.0.0-experimental) | [Standalone EXE](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/Zero-backpropagation-500m-V9.exe) | [Source and tests](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/V9-Research.zip) | [v9.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/v9.npz) | [Design](V9/RESEARCH.md) · [Checksums](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/SHA256SUMS.txt) |
| [V8 Experimental](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v8.1.0-experimental) | [Standalone EXE](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/Zero-backpropagation-500m-V8-Experimental.exe) | [Source and tests](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/V8-Experimental-Research.zip) | [v8x.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/v8x.npz) | [Design](V8-Experimental/RESEARCH.md) · [Checksums](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/SHA256SUMS.txt) |

The unsigned Windows app includes its own model. Run it with `--window` for the desktop chat or `--terminal` for a console. For a Python installation, extract the matching research kit and put the numerical archive in its `models` folder. The two experimental kits include the native libraries, compiler, tests and results. The numerical archives are separate. GitHub's automatic source downloads omit the native libraries and weights.

[Windows and Python instructions](V9/README.md) · [V8 Experimental setup](V8-Experimental/README.md) · [Preview and optional controls](VERIFICATION.md#preview-and-control-models)

### How the model changed

The packed V8 Experimental memory bank uses 22,166,164 coefficients, down from 343,644,168 in V8. V9 then shares products across alternative arithmetic operations. The sharing-only model freed **112,514,984** coefficients while matching all 519 recorded development replies. V9 used this capacity for quantity tracking, grouped arithmetic, verification, conditionals, word sequences and cross-turn relations. About 70% of the new allocation went to math.

V9 has **499,960,863 physical coefficients**, or 499,961,663 when every scheduling mask is charged separately. The input limit is **8,192 tokens per turn**. The 11,752 memory slots retain short excerpts. The Windows launcher caps CPU use at two logical processors. On the reference machine the Radeon AI PRO R9700 handled active graphs and long histories. The sequential math benchmarks ran on the CPU.

[Compiler](V9/dialogue_v8/compile_experimental.py) · [Architecture](V9/RESEARCH.md) · [Runtime](V9/v8_radeon.py) · [Machine-readable results](V9/results/) · [Checks and limitations](V9/AUDIT.md)

## Benchmark scores

| Benchmark · cases | V5 | V6 | V7 | V8 | V8 Exp. | V9 preview | V9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| GSM8K · 1,319 | 4.09% | 12.21% | 13.87% | 13.95% | 14.25% | 13.95% | 14.03% |
| SVAMP · 1,000 | 25.70% | 32.60% | 31.50% | 31.60% | 33.20% | 35.70% | 35.20% |
| BIG-Bench Hard · 6,511 | 47.63% | 47.63% | 47.63% | 47.63% | — | — | — |
| Easier English · 200 | 24.00% | 25.50% | 25.50% | 30.00% | 28.50% | 29.00% | 29.00% |
| Harder English · 180 | 8.33% | 12.22% | 11.67% | 11.67% | 11.11% | 9.44% | 10.00% |
| Formal depth · 160 | 100% | 100% | 100% | 95% | 100.00% | 100.00% | 100.00% |

A dash means there is no recorded run for that build. BIG-Bench Hard uses question-weighted accuracy across 6,511 items. The two English suites and formal depth checks are project tests. The public math benchmarks are repeated evaluations. Both require a bare numeric answer.

### Independent and repeated tests

| Test | V8 | V8 Experimental | V9 preview | V9 |
|---|---:|---:|---:|---:|
| V8 independent | 55/160 | 53/160 | 53/160 | 53/160 |
| V8 independent · strict | 43/160 | 41/160 | 41/160 | 41/160 |
| V8 Experimental independent | 51/120 | 49/120 | 50/120 | 50/120 |
| V8 Experimental independent · strict | 42/120 | 40/120 | 41/120 | 41/120 |
| V9 blind replay | — | 30/140 | 30/140 | 30/140 |
| V9 blind replay · strict | — | 22/140 | 22/140 | 22/140 |
| Targeted transfer | — | 34/100 | — | 41/100 |
| Targeted transfer · strict | — | 31/100 | — | 38/100 |

The primary language score can accept an expected term in a longer reply or a leading yes, no or unknown. Strict scoring checks the normalized whole reply. Each test keeps the same items across its reported versions. The targeted transfer set measures selected abilities on new wordings. Its gains do not establish broad conversational fluency.

[All score tables and scoring methods](SCORES.md) · [V9 gains and losses](V9/RESULTS.md) · [Transfer by category](V9/TRANSFER.md) · [Preview and final audit](V9/AUDIT.md) · [V8 Experimental results](V8-Experimental/RESULTS.md)

## Stable V8 · Multi-turn reasoning and Radeon support

V8 can revise a calculation, follow changes to personal facts, order a short list of tasks and draw deductions from several statements. It accepts up to 8,192 tokens per message. The Windows app uses the AMD Radeon AI PRO R9700 for active graph reasoning and long memory searches when available.

On 160 newly authored tests V8 scored 55 correct versus 37 for V7. Requiring the whole answer to match gave 43 versus 26. GSM8K moved from 183 to 184 correct out of 1,319. Formal depth checks fell from 160 to 152 out of 160.

### Start a chat

1. Download the **V8 research ZIP** below and extract it. GitHub’s automatic source archives omit the weights and executables.
2. Open **Run-V8-Window.cmd** for the desktop window or **Run-V8.cmd** for the terminal. No Python installation or external model is needed to chat.
3. In the terminal, use `:new` to clear the conversation, `:why` to replay available intermediate results and `:quit` to exit.

The app limits chat to two logical CPU processors. It uses the CPU for reading tokens, producing output and shorter lookups, which measured faster on the reference machine. The [R9700 checks](V8/v8_results/RADEON.md) compare latency and exact output across 44 turns. Use `Run-V8-R9700.cmd` to require the card or `Run-V8.cmd --cpu` to run the reference implementation.

### A conversation with V8

| You | Model |
|---|---|
| 23 * 8 | 184 |
| Use 10 instead of 8. | 230 |
| Divide that by 5 then add 12. | 58 |
| Undo that. | 230 |

The [unedited conversations](V8/v8_results/DIALOGUES.md) include ordinary mistakes. In one exchange the user asks how to improve a windy audio recording and the model starts talking about rainfall. The 8,192-token limit is per input, with at most 96 output tokens. V8 keeps short excerpts and working registers across turns. Its 11,736 excerpt slots are fewer than V7’s 12,449.

## Stable and earlier downloads

| Release | Complete package | App only | Weights | Documentation | Checksums |
|---|---|---|---|---|---|
| [V8](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v8.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/Zero-backpropagation-500m-V8.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/Zero-backpropagation-500m-V8.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/v8-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/v8-small.npz) | [Design](V8/V8.md) · [Results](V8/V8_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/SHA256SUMS.txt) |
| [V7](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v7.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/Zero-backpropagation-500m-V7.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/Zero-backpropagation-500m-V7.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/v7-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/v7-small.npz) | [Design](V7/V7.md) · [Results](V7/V7_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/SHA256SUMS.txt) |
| [V6](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v6.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/v6-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/v6-small.npz) | [Design](V6/V6.md) · [Results](V6/V6_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/SHA256SUMS.txt) |
| [V5](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v5.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Neural-Lego-V5-Research.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Zero-backpropagation-500m-V5.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-small.npz) | [Design](V5.md) · [Results](V5_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/SHA256SUMS.txt) |

Each V5–V8 research ZIP includes complete weights, source, launchers, a comparison model, test scripts and recorded results. The app contains its own copy of the full model. The NPZ files use this project’s circuit format. Use the matching runtime for each version.

## How to inspect V8

Start with the [V8 design](V8/V8.md), [compiler](V8/dialogue_v8/compile_v8.py), [inference engine](V8/v5_engine.py), [test records](V8/v8_results/) and [source-only reconstruction log](V8/v8_results/CONSTRUCTION.md). The physical count includes repeated memory wiring. It cannot be compared directly with the number of independently learned values in a transformer.

The project used AI-assisted programming and authored knowledge. Construction requires no pretrained weights, gradient updates, fitted training data or benchmark answer table. [Verification](VERIFICATION.md) explains what the hashes establish and where the evidence ends.

### Earlier work

The repository root preserves V5 and earlier work. Newer releases have versioned source folders. Use the corresponding release assets for binaries and weights. Run a version's commands from its folder. The ZIP is the easiest way to run the evaluation scripts with all native components and reference models in place.

[V5 overview](V5_README.md) · [V4](V4.md) · [V3](V3.md) · [Initial architecture](ARCHITECTURE.md) · [Early benchmarks](BENCHMARKS.md) · [First chat](FIRST_CHAT.md) · [Dialogue experiments](CHAT.md) · [Component notices](V8/third_party/)
