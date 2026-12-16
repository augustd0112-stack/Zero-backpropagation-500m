# Zero-backpropagation-500m

**Neural Lego** is an offline language model built from hand-designed neural circuits. Its compiler turns arithmetic, logic, language rules and memory operations into 500 million fixed coefficients. You can rebuild the weights from the source without training.

[**Download V6 for Windows x64**](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.zip) · [Standalone app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.exe) · [Verify the build](VERIFICATION.md) · [Full results](V6/V6_RESULTS.md) · [All releases](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases)

## V6 · Ordered ledgers, units and rates

V6 adds circuits for following transactions in order, matching units, and working with fractions and rates. This is build 4. The report covers all four builds.

GSM8K improved from 54 to 161 correct out of 1,319. SVAMP rose from 257 to 326 out of 1,000. The earlier 334-item suite fell from 294 correct to 290.

### Start a chat

1. Download the **research ZIP** above and extract it. GitHub’s automatic source archives omit the weights and executables.
2. Open **Run-V6-Window.cmd** for the desktop window or **Run-V6.cmd** for the terminal. No Python installation or external model is needed to chat.
3. In the terminal, use `:new` to clear the conversation, `:why` to replay available intermediate results and `:quit` to exit.

This release runs on a CPU. It accepts up to 3,072 tokens per message.



## Downloads and research

| Release | Complete package | App only | Weights | Documentation | Checksums |
|---|---|---|---|---|---|
| [V6](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v6.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/Zero-backpropagation-500m-V6.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/v6-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/v6-small.npz) | [Design](V6/V6.md) · [Results](V6/V6_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v6.0.0/SHA256SUMS.txt) |
| [V5](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v5.0.0) | [Research ZIP](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Neural-Lego-V5-Research.zip) | [Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Zero-backpropagation-500m-V5.exe) | [Full](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-500m.npz) · [Compact](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-small.npz) | [Design](V5.md) · [Results](V5_RESULTS.md) | [SHA-256](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/SHA256SUMS.txt) |

The ZIP includes complete weights, source, launchers, a comparison model, test scripts and recorded results. The app contains its own copy of the full model. The NPZ files use this project’s circuit format. Use the matching runtime for each version.

## How the versions compare

| Evaluation · items | V5 | V6 |
|---|---:|---:|
| GSM8K · 1,319 | 4.09% | 12.21% |
| SVAMP · 1,000 | 25.70% | 32.60% |
| BIG-Bench Hard · 6,511 | 47.63% | 47.63% |
| Easier English · 200 | 24.00% | 25.50% |
| Harder English · 180 | 8.33% | 12.22% |
| Formal depth · 160 | 100% | 100% |

The [GSM8K](https://github.com/openai/grade-school-math), [SVAMP](https://github.com/arkilpatel/SVAMP) and [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) scores are public benchmark retests. BBH here counts individual questions. The English and depth checks are project tests. Repeated tests informed development priorities, so they cannot measure performance on entirely new problems. The project has yet to reach 35% on GSM8K. Open-ended conversation remains unreliable.



## How to inspect the model

Start with the [V6 design](V6/V6.md), [compiler](V6/dialogue_v6/compile_v6.py), [inference engine](V6/v5_engine.py), [test records](V6/v6_results/) and [source-only reconstruction log](V6/v6_results/CONSTRUCTION.md). The physical count includes repeated memory wiring. It cannot be compared directly with the number of independently learned values in a transformer.

The project used AI-assisted programming and authored knowledge. Construction requires no pretrained weights, gradient updates, fitted training data or benchmark answer table. [Verification](VERIFICATION.md) explains what the hashes establish and where the evidence ends.

### Earlier work

The repository root preserves V5 and earlier work. Each newer release has a self-contained source folder so its exact input files stay together. Run a version's commands from its folder. The ZIP is the easiest way to run the evaluation scripts with all native components and reference models in place.

[V5 overview](V5_README.md) · [V4](V4.md) · [V3](V3.md) · [Initial architecture](ARCHITECTURE.md) · [Early benchmarks](BENCHMARKS.md) · [First chat](FIRST_CHAT.md) · [Dialogue experiments](CHAT.md) · [Component notices](V6/third_party/)
