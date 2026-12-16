# Rebuild the fixed weights

This experiment asks whether the published compiler and its definitions suffice to construct the released weights. The source-only procedure needs Python and NumPy. It does not need an existing model, the compiled inference DLLs, benchmarks, a GPU, a network connection during construction or a training run.

## Verify the V9 and V8 Experimental releases

Download the version's research ZIP, its matching model archive and SHA256SUMS.txt to the same directory. Keep each version's downloads in its own directory. The standalone Windows executables include the full model. The research ZIPs include the native libraries. The Git source tree contains reviewable source and reports, with native binaries and large weights distributed as release assets.

| Version | Research kit | Model | SHA-256 links |
|---|---|---|---|
| V9 | [V9-Research.zip](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/V9-Research.zip) | [v9.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/v9.npz) | [Release](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/SHA256SUMS.txt) · [Git copy](release/v9-SHA256SUMS.txt) |
| V8 Experimental | [V8-Experimental-Research.zip](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/V8-Experimental-Research.zip) | [v8x.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/v8x.npz) | [Release](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/SHA256SUMS.txt) · [Git copy](release/v8x-SHA256SUMS.txt) |

Run this in the V9 downloads directory using Windows PowerShell with Python 3.12. For a byte-level rebuild the reference versions were Python 3.12.10, NumPy 2.5.1 and zlib 1.3.1. Run from a clean directory and keep the original line endings.

~~~powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\V9-Research.zip, .\v9.npz
Get-Content .\SHA256SUMS.txt
~~~

After checking the digests, extract the source and place the archive in the expected location.

~~~powershell
Expand-Archive -LiteralPath .\V9-Research.zip -DestinationPath .\V9
New-Item -ItemType Directory -Force -Path .\V9\models
Copy-Item -LiteralPath .\v9.npz -Destination .\V9\models\v9.npz
Set-Location .\V9
py -3.12 -B v9_lock.py
py -3.12 -m pip install numpy==2.5.1 psutil pyopencl
py -3.12 -B v8_radeon.py --cpu --terminal
~~~

Use `:quit` to exit. For V8 Experimental extract the matching ZIP to `V8-Experimental`, place the archive at `models/v8x.npz` inside that folder and use `x_lock.py`. Both models can be constructed without any supplied weights. Run the following from either extracted directory to write a **separate** model file.

~~~powershell
py -3.12 -B dialogue_v8/compile_experimental.py --out models/rebuilt.npz
Get-FileHash -Algorithm SHA256 models/rebuilt.npz
~~~

| Model | Expected archive SHA-256 |
|---|---|
| V9 | `9e5a8d656ef5d92511423ae026c13c5da288870ef3a5dfbeb557e59e2da19bf7` |
| V8 Experimental | `43a92535a56c8c32b5418291d2c7a3f6b193de498b7136467c04210fa2791ab8` |

[Sealed V9 inputs](V9/results/locked.json) · [Compiler log](V9/build/final9.log) · [Separate assembly](V9/build/recheck.log) · [Accounting](V9/AUDIT.md) · [V8 Experimental inputs](V8-Experimental/results/locked.json) · [Evaluation instructions](V9/README.md)

The compiler builds deterministic circuits from handwritten definitions. Its construction entry point takes no training corpus or pretrained tensors. Benchmark loaders and graders operate outside the model. The two V9 assemblies matched byte for byte. Rebuilding demonstrates that the provided sources suffice to generate these artifacts. Hashes cannot establish the full history of a design.

## Preview and control models

These are optional comparisons. Keep the two principal models in their own directories.

| Download | Location within experiments | Purpose |
|---|---|---|
| [v9-preview.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/v9-preview.npz) | `V9-Preview/models/v9.npz` | Original V9 preview with 499,954,727 coefficients |
| [share.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v9.0.0-experimental/share.npz) | `V9/models/share.npz` | Shared chart before new abilities |
| [base.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/base.npz) | `V8-Experimental/models/base.npz` | Packed-only V8 control |
| [other.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/other.npz) | `V8-Experimental/models/other.npz` | Packed base plus non-math extensions |
| [trial.npz](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/trial.npz) | `V8X-Control/models/trial.npz` | Earlier 159M memory experiment using the [control kit](https://github.com/augustd0112-stack/Zero-backpropagation-500m/releases/download/v8.1.0-experimental/V8X-Control-Research.zip) |

For the preview, extract a **fresh copy** of V9-Research.zip to a separate V9-Preview directory. Copy the contents of [results/preview/source](V9/results/preview/source/) over their matching paths there. Copy `results/preview_manifest.json` over `results/locked.json` only in the preview copy. Place the preview weights at the path in the table and run `py -3.12 -B v9_lock.py` inside the preview. Its score records are under [results/preview](V9/results/preview/). The revision changed three compiler modules, the device cutoffs and the parity test.

The earlier controls use the workspaces described in the [V8 Experimental](V8-Experimental/README.md), [V8X-Control](V8X-Control/README.md) and [V9](V9/README.md) guides. Keep adjacent version folders for cross-build comparisons.

## Check V8 and earlier releases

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
