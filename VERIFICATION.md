# Rebuild the fixed weights

This experiment asks whether the published compiler and its definitions suffice to construct the released weights. The source-only procedure needs Python and NumPy. It does not need an existing model, the compiled inference DLLs, benchmarks, a GPU, a network connection during construction or a training run.

## Check a release

For a downloaded ZIP, run `Get-FileHash .\Zero-backpropagation-500m-V8.zip -Algorithm SHA256` in PowerShell and compare it with the [published checksums](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.0.0/SHA256SUMS.txt). Inside an extracted research ZIP, `SHA256.json` lists each bundled file. Each file's integrity can be checked independently. A checksum from the same publisher verifies file identity, not authorship.

## Reconstruct V8 from source

Use a fresh checkout or GitHub’s source ZIP on Windows x64 with CPython 3.12.10 and zlib 1.3.1. From the repository root, run the following in PowerShell. If you already extracted a research ZIP, start in the folder containing `v8_verify_construction.py` and skip the directory change.

~~~powershell
Set-Location V8
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.5.1
.\.venv\Scripts\python.exe -B v8_verify_construction.py --small
.\.venv\Scripts\python.exe -B v8_verify_construction.py --out-dir models
Get-FileHash .\models\v8-500m.npz -Algorithm SHA256
~~~

The compact pass is optional. Use a fresh output directory. For V6 or V7, substitute the desired number in both folder and file names. For V5, follow [the original guide](VERIFICATION_V5.md). Once NumPy is installed, you can disconnect the machine before running the verifier. Preserve line endings. Changes in Python, NumPy or compression libraries may change archive bytes and fail the check.

| Full model and build record | Expected SHA-256 |
|---|---|
| [V8](V8/v8_results/CONSTRUCTION.md) | `f3481c345368b1ba70f478ab11e995cc5216b34e3ebff97c121c9e3bae9cedf9` |
| [V7](V7/v7_results/CONSTRUCTION.md) | `b4a609edad2e767fb47e64663ba33837a0638c6c8b8aad1f49b3ac586832a8af` |
| [V6](V6/v6_results/CONSTRUCTION.md) | `f8b395b3924a4fb93022f1b05b272abb8cad84bfab00c1838117150829479e61` |

The [V8 verifier](V8/v8_verify_construction.py) checks the [manifest](V8/v8_results/freeze.json), copies an explicit set of compiler sources into an empty temporary directory, runs the compiler in an isolated interpreter, recounts coefficients and checks both hashes. Its audit hook rejects common data files, network operations and subprocess launches. The verifier is an inspection aid and cannot intercept every possible native operation.

A matching reconstruction demonstrates a complete route to these exact weights from the published inputs. It cannot prove every event in development. Review the [compiler](V8/dialogue_v8/), [threshold operations](V8/circuits.py), [execution loop](V8/v5_engine.py) and [native kernel](V8/turn_kernel.c) to examine the assumptions, authored knowledge, fixed templates and limits. The [benchmark report](V8/V8_RESULTS.md) documents both gains and regressions. Evaluation can fetch external public datasets separately from the build.
