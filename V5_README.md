# Zero-backpropagation-500m V5

**Can a neural network solve unfamiliar problems without being trained?** Neural Lego is a working experiment in building a network from explicit mathematical rules. It runs offline and can show selected intermediate results for calculations and deductions. It is strongest at structured tasks. Open-ended conversation is still unreliable.

[Download V5 for Windows](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Neural-Lego-V5-Research.zip) · [All release files](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/tag/v5.0.0) · [Verify the build](VERIFICATION.md) · [Test results](V5_RESULTS.md) · [How the circuits work](V5.md)

## Try it locally

Extract **Neural-Lego-V5-Research.zip** on Windows x64 and double-click **Run-V5-Window.cmd**. Choose **Run-V5.cmd** for a terminal. The bundle includes the Windows executable, weights, source code, Python test scripts, comparison weights and test records. GitHub's automatic source archives contain the repository files only.

| Download | Purpose |
|---|---|
| [Standalone Windows app](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/Zero-backpropagation-500m-V5.exe) | Open a local terminal chat. Add `--window` for the desktop interface. |
| [Full weights](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-500m.npz) | 500,000,000 fixed parameters, 263,299,968 bytes |
| [Compact weights](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/v5-small.npz) | 12,907,483 fixed parameters, 18,736,877 bytes |
| [SHA-256 checksums](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/SHA256SUMS.txt) | Compare your downloads with the release artifacts. |

The weights use the custom NumPy archive format interpreted by [v5_engine.py](v5_engine.py). The chat runs on CPU, without LM Studio, a hosted API or another model. It accepts 3,072 tokenizer tokens per message and produces up to 96 answer tokens plus a separate optional reasoning display.

Try this sequence in one session. The arrows below separate the input from the observed answer.

```text
(12 + 5) * 3    → 51
double that     → 102
```

Enter `:why` in the terminal or expand **Reasoning** in the window to inspect the available operations. Use `:new` before trying a new problem.

## Rebuild without downloading a model

The [source-only verifier](verify_construction.py) checks the source hashes, copies just 45 compiler files into a temporary directory, invokes an isolated interpreter and compares the generated weights with the published hashes. It independently recounts the gate, link and memory coefficients. No existing model archive, benchmark data or native inference DLL is needed for this test.

On the reference Windows x64 environment with CPython 3.12.10, run from the repository root.

```powershell
py -3.12 -m pip install numpy==2.5.1
py -3.12 verify_construction.py --small
py -3.12 verify_construction.py --out-dir models
```

The final command rebuilds both sizes and saves them. The reference full-model SHA-256 is

```text
d8493af2d257fa4b17dbada3986d44cf1b4d8b4cc3573bd715fd3f5310af1b38
```

**What this establishes** is that the published sources are sufficient to produce these exact weights. Anyone can inspect the [compiler](dialogue_v5/compile_v5.py), [gate primitives](circuits.py), [scheduler](v5_engine.py), [native code](turn_kernel.c) and [evidence limits](VERIFICATION.md). A matching hash alone cannot prove the entire history of a project.

## Design and limits

The compiler translates arithmetic, logical operations, grammar, factual material, dialogue patterns and bounded memory into recurrent threshold gates and attention coefficients. The design used AI coding assistance. The constructed model has no pretrained checkpoint, optimization loop, teacher outputs fitted as targets or benchmark answer table. Many facts, rules and sentence fragments are authored explicitly. Test solutions and evaluation code are separate from the compiler.

The 500M figure counts 88,779,826 synapse weights, 30,758,349 gate thresholds, 431,844 unit-gain register links and 380,029,981 attention and memory coefficients. About **76%** of the total is repeated memory circuitry. Parameter counts here are a physical circuit accounting convention and cannot be compared directly with the number of learned values in a transformer.

## Results and failures

The public tasks use raw questions without demonstrations. The English test sets were written separately for this version. The same new sets were used for both V4 and V5. [Full procedure, breakdowns and failures](V5_RESULTS.md) · [Raw V5 records](v5_results/) · [V4 records](v4_results/)

| Evaluation | V4 | V5 |
|---|---:|---:|
| [BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard), 6,511 questions | 41.44% | **47.63%** |
| BBH, equal weights for [23 task families](https://arxiv.org/pdf/2210.09261#page=8) | 31.64% | **38.71%** |
| [SVAMP](https://github.com/arkilpatel/SVAMP), 1,000 questions | 18.20% | **25.70%** |
| [GSM8K](https://github.com/openai/grade-school-math), 1,319 questions | 4.02% | **4.09%** |
| Easier English, 200 questions | 20.00% | **24.00%** |
| Harder English, 180 questions | 6.11% | **8.33%** |

Navigation accounted for 250 of the 403 additional correct BBH answers. Recognizing list punctuation helped the existing solver. A targeted inventory test still scored only 2/40. Two blind AI reviewers preferred V5 in three conversations and tied the other 27. These results do not establish class leadership.

## Research archive

- [V5 design and reproduction](V5.md), [graph inference](dialogue_v5/GRAPH.md) and [word-problem arithmetic](dialogue_v5/semantic_math.md)
- [V4 design](V4.md) and [results](V4_RESULTS.md)
- [V3 design](V3.md) and [results](V3_RESULTS.md)
- [Early architecture](ARCHITECTURE.md), [early benchmarks](BENCHMARKS.md), [first chat](FIRST_CHAT.md) and [dialogue research](CHAT.md)
- [Reproduction guide](VERIFICATION.md), [component notices](third_party/) and [archived build manifests](release/)

Historical guides refer to their original local packages. The release here distributes V5 and the V4 comparison weights. The benchmark scripts fetch the public evaluation sets from their original sources when first run. Those downloads are separate from chat and weight construction.
