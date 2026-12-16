# Zero-backpropagation-500m

**Neural Lego** is an offline language model built from hand-designed neural circuits. Its compiler turns arithmetic, logic, language rules and memory operations into 500 million fixed coefficients. You can rebuild the weights from the source without training.

[**Download V8 for Windows x64**](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/Zero-backpropagation-500m-V8.zip) · [Standalone app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/Zero-backpropagation-500m-V8.exe) · [Verify the build](VERIFICATION.md) · [Full results](V8/V8_RESULTS.md) · [All releases](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases)

## V8 · Multi-turn reasoning and Radeon support

V8 can revise a calculation, follow changes to personal facts, order a short list of tasks and draw deductions from several statements. It accepts up to 8,192 tokens per message. The Windows app uses the AMD Radeon AI PRO R9700 for active graph reasoning and long memory searches when available.

On 160 newly authored tests V8 scored 55 correct versus 37 for V7. Requiring the whole answer to match gave 43 versus 26. GSM8K moved from 183 to 184 correct out of 1,319. Formal depth checks fell from 160 to 152 out of 160.

### Start a chat

1. Download the **research ZIP** above and extract it. GitHub’s automatic source archives omit the weights and executables.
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

## Downloads and research

| Release | Complete package | App only | Weights | Documentation | Checksums |
|---|---|---|---|---|---|
| [V8](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v8.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/Zero-backpropagation-500m-V8.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/Zero-backpropagation-500m-V8.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/v8-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/v8-small.npz) | [Design](V8/V8.md) · [Results](V8/V8_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/SHA256SUMS.txt) |
| [V7](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v7.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/Zero-backpropagation-500m-V7.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/Zero-backpropagation-500m-V7.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/v7-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/v7-small.npz) | [Design](V7/V7.md) · [Results](V7/V7_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v7.0.0/SHA256SUMS.txt) |
| [V6](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v6.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/v6-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/v6-small.npz) | [Design](V6/V6.md) · [Results](V6/V6_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/SHA256SUMS.txt) |
| [V5](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v5.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Neural-Lego-V5-Research.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Zero-backpropagation-500m-V5.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-small.npz) | [Design](V5.md) · [Results](V5_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/SHA256SUMS.txt) |

The ZIP includes complete weights, source, launchers, a comparison model, test scripts and recorded results. The app contains its own copy of the full model. The NPZ files use this project’s circuit format. Use the matching runtime for each version.

## How the versions compare

| Evaluation · items | V5 | V6 | V7 | V8 |
|---|---:|---:|---:|---:|
| GSM8K · 1,319 | 4.09% | 12.21% | 13.87% | 13.95% |
| SVAMP · 1,000 | 25.70% | 32.60% | 31.50% | 31.60% |
| BIG-Bench Hard · 6,511 | 47.63% | 47.63% | 47.63% | 47.63% |
| Easier English · 200 | 24.00% | 25.50% | 25.50% | 30.00% |
| Harder English · 180 | 8.33% | 12.22% | 11.67% | 11.67% |
| Formal depth · 160 | 100% | 100% | 100% | 95% |

The [GSM8K](https://github.com/openai/grade-school-math), [SVAMP](https://github.com/arkilpatel/SVAMP) and [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) scores are public benchmark retests. BBH here counts individual questions. The English and depth checks are project tests. Repeated tests informed development priorities, so they cannot measure performance on entirely new problems. The project has yet to reach 35% on GSM8K. Open-ended conversation remains unreliable.

The clearest V8 gains in the [new evaluation](V8/v8_results/external.json) were in logic (3 to 13 correct out of 40) and language (5 to 12). The math group stayed at 14/40. The main scorer can accept a phrase inside a longer reply. Strict scoring looks at the entire response. [Read the scoring rules and regressions](V8/V8_RESULTS.md).

Of V8’s 500 million coefficients, 343,644,168 (68.73%) implement excerpt attention, copying and shifting. The rest comprise 115,099,975 synapse weights, 40,801,539 thresholds and 454,318 register links.

## How to inspect the model

Start with the [V8 design](V8/V8.md), [compiler](V8/dialogue_v8/compile_v8.py), [inference engine](V8/v5_engine.py), [test records](V8/v8_results/) and [source-only reconstruction log](V8/v8_results/CONSTRUCTION.md). The physical count includes repeated memory wiring. It cannot be compared directly with the number of independently learned values in a transformer.

The project used AI-assisted programming and authored knowledge. Construction requires no pretrained weights, gradient updates, fitted training data or benchmark answer table. [Verification](VERIFICATION.md) explains what the hashes establish and where the evidence ends.

### Earlier work

The repository root preserves V5 and earlier work. Each newer release has a self-contained source folder so its exact input files stay together. Run a version's commands from its folder. The ZIP is the easiest way to run the evaluation scripts with all native components and reference models in place.

[V5 overview](V5_README.md) · [V4](V4.md) · [V3](V3.md) · [Initial architecture](ARCHITECTURE.md) · [Early benchmarks](BENCHMARKS.md) · [First chat](FIRST_CHAT.md) · [Dialogue experiments](CHAT.md) · [Component notices](V8/third_party/)
