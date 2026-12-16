# Checking the zero-training claim

The central claim is specific. **The V5 archives can be constructed from the published compiler and its authored definitions without a dataset, a pretrained checkpoint, gradient updates or a call to a teacher model.** Producing the byte-identical files is the strongest check a reader can run. Source review answers a different question about where the constants, rules and output text came from.

## 1. Build independently

Use the Git repository or GitHub's automatic source ZIP. Both omit weights. From the top-level folder on Windows x64 with CPython 3.12.10 installed, run the following commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.5.1
.\.venv\Scripts\python.exe verify_construction.py --out-dir models
```

Disconnect from the network after installing NumPy for a stronger independent check. The compiled chat DLL and the Python test dependencies are unnecessary for construction. A shorter run with `--small` checks just the compact archive. The reference build used zlib 1.3.1. Different ZIP compression and NumPy formats can affect file hashes. The verifier treats every mismatch as a failure. Preserve the original bytes when moving the source files.

The verifier reads the pinned [manifest](v5_results/freeze.json), verifies its SHA-256 and the 45 compiler inputs, then copies only those inputs into an empty temporary folder. It launches isolated Python there. The compiler receives a destination and model-size selection. It receives neither the manifest nor the expected hashes. An audit hook rejects ordinary Python socket operations, subprocess starts and reads of common data and weight formats in the compiler. This hook is a diagnostic. Native calls could bypass it. Use a disconnected, isolated machine if you need a stronger boundary.

After compilation the verifier inspects the serialized threshold rows, counts their input connections, checks the register table and recomputes the attention array size from row lengths. It compares the resulting parameter count and raw archive hash with the recorded values. The script will refuse to overwrite a different model at the chosen destination.

| Archive | Bytes | Count | SHA-256 |
|---|---:|---:|---|
| v5-small.npz | 18,736,877 | 12,907,483 | `0ef7ca23aebfdc6fa9b12d52f66900faca0cb25d9ec2038d641522455be33050` |
| v5-500m.npz | 263,299,968 | 500,000,000 | `d8493af2d257fa4b17dbada3986d44cf1b4d8b4cc3573bd715fd3f5310af1b38` |

[Verifier source](verify_construction.py) · [Original two-size rebuild records](v5_results/rebuild.json) · [Independent rerun log](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/construction-log.txt)

## 2. Review what is being compiled

| Files | What to inspect |
|---|---|
| [Entry point](dialogue_v5/compile_v5.py) and [assembly](dialogue_v5/chat_compile.py) | Selection of capacity, deterministic integer weights and NumPy serialization |
| [Gate definitions](circuits.py) and [arithmetic](arithmetic.py) | Thresholds, addition, subtraction, shifts and register writes |
| [Grammar](dialogue_v5/conversation.py), [dialogue](dialogue_v5/chat5.py) and [knowledge](knowledge.py) | Human-readable rules, topic facts and phrases that supply prior knowledge |
| [Relations](dialogue_v5/graph.py), [quantities](dialogue_v5/semantic_math.py), [calendar](dialogue_v5/civiltime.py) | Domain-specific algorithms translated into gates before inference |
| [Input/readout](v5_engine.py), [base engine](chat_engine.py), [kernel](turn_kernel.c) | Runtime tokenizer, candidate stems, state updates, exact token attention and numerical gate execution |
| [Intermediate projections](dialogue_v5/witness.py) | Which computed values and fixed labels appear in Reasoning |
| [Development](dialogue_v5/dev_math.py), [evaluation](v5_eval.py), [baselines](v5_baselines.py) | Test-only inputs, reference solutions and scoring. Randomizing a control never writes a production weight file. |

The archive has no conventional learned embedding or transformer checkpoint. It includes explicit linguistic choices and prior knowledge. The memory layout intentionally uses the remaining capacity after the reasoning circuits have been allocated. Repeated positional coefficients account for 380,029,981 of the 500,000,000 parameters, and 431,844 additional links have implicit unit gains. Do not interpret that number as the number of distinct learned degrees of freedom.

## 3. Check downloads, run the model and reproduce the scores

Compare the [published release hashes](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v5.0.0/SHA256SUMS.txt) with your downloads before opening them.

```powershell
Get-FileHash -Algorithm SHA256 .\Neural-Lego-V5-Research.zip
Get-FileHash -Algorithm SHA256 .\v5-500m.npz
```

The research ZIP has a directory named `Neural-Lego-V5`. From that directory use the included DLLs for the exact evaluation setup. If you prefer to compile native code, inspect `turn_kernel.c` and run `turn_native.cmd` in a second copy with MSVC installed. The original freeze includes the exact DLL hash. A new native build can have different bytes. The source-only weight check remains independent of that DLL.

```powershell
py -3.12 -m pip install numpy==2.5.1 psutil==7.2.2
py -3.12 v5_freeze.py
py -3.12 v5_rates.py
py -3.12 v5_report.py
py -3.12 v5.py --window
```

`v5_report.py` regenerates tables from archived measurements. To repeat inference on the fresh custom suites, run the following in a copy.

```powershell
py -3.12 v5_eval.py v4-500m chat reasoning easy
py -3.12 v5_eval.py v5-500m chat reasoning easy
py -3.12 v5_eval.py blind
py -3.12 v5_rates.py
py -3.12 v5_witness_check.py
py -3.12 v5_properties.py
```

[All evaluation commands](V5.md#evaluation-and-reporting) include public benchmarks, optional GPU tests and memory checks. The first public benchmark run downloads test files from the original data providers and checks the bytes. This happens in the scoring process. Model construction and chat need no network.

## 4. Understand the evidence limits

- The code and test records were developed with AI assistance. The zero-training claim applies to the model being released. Other models helped write code and judge transcripts. They do not participate in inference.
- Exact reconstruction establishes a sufficient build path. A hash cannot prove the history of the authors' knowledge, rule design or every prior experiment. This repository is a release snapshot, without a backdated commit history.
- Development exercises were used to debug mathematical mechanisms. The new test sets were prepared separately. The release includes the prompts, labels, scoring code, failures, and two AI reviewers' decisions. Treat the published tests as known tests in future development.
- BBH and other public task families were familiar during design. Comparisons to differently prompted models cannot establish a leaderboard position.
- The archived [original V5 package record](release/v5-release.json) describes the earlier local ZIP. The expanded GitHub research ZIP includes additional research history, license notices, this verifier and the source snapshot. Its package hash differs. The model and executable hashes remain the same.
- Older documentation is historical. Earlier executables, build caches, personal files, chat histories and external benchmark datasets are excluded from this release.
