# Zero-backpropagation-500m V8 Experimental

This is a local branch of V8. The original program remains available alongside it. This branch tests simultaneous compression of text memory, arithmetic and graph matching, then uses that space for larger reasoning circuits. The new model has 499,960,172 physical coefficients. No training was performed.

See [the paired tests](RESULTS.md), [circuit descriptions and limitations](RESEARCH.md), [the parameter ledger](results/accounting.json) and [the frozen manifest](results/locked.json).

### Chat on this Windows computer

Double-click **Run-V8-Experimental-Window.cmd** for the session-only desktop application. Use **Run-V8-Experimental.cmd** for the terminal. Enter `:new` to clear the conversation, `:think on` for available mathematical readouts, `:why` to repeat the last readout and `:quit` to close. These readouts show selected quantities and operations from the model. The model does not provide a trace for every answer.

The portable Windows x64 executable is **dist/Zero-backpropagation-500m-V8-Experimental.exe**. It contains the model. Use `--window` or `--terminal` at launch. It extracts its bundled files on startup. No cloud connection or LM Studio setup is used. An AMD driver exposing the Radeon AI PRO R9700 through OpenCL enables the hybrid backend. The window reports the chosen backend. The experimental activation arena occupies 222,926,320 bytes. Inference also loads about 4.38 GB of row data and other arrays. Allow at least 8 GB of free RAM for a single copy. The Windows chat launcher limits execution to two logical processors. The sequential stages run on the CPU.

### From the source kit

The research ZIP and the full weights are separate. Extract the ZIP to an empty directory, then either copy the weights to `models/v8x.npz` or run the compiler below. Files in the original project are already laid out this way. The reproducibility checks expect files with their original line endings. The included DLLs target Windows x64. Run from this directory in PowerShell with Python 3.12. NumPy is needed for the compiler and client. Evaluation also uses psutil. The R9700 path uses PyOpenCL. The prepared workstation already has these dependencies.

```powershell
py -3.12 -m pip install numpy psutil pyopencl
py -3.12 -B v8_radeon.py --require-gpu --window
py -3.12 -B v8_radeon.py --cpu --terminal
```

### Rebuild and verify

The compiler builds the complete model without an earlier archive. Use a separate output file for a verification run. The full construction requires several gigabytes of working memory and free disk space. All the final weights in this project were regenerated from source. A second compilation reused the unchanged, independently compiled graph prefix to check assembly. Both produced the fingerprint below.

```powershell
py -3.12 -B dialogue_v8/compile_experimental.py --out models/rebuilt.npz
Get-FileHash -Algorithm SHA256 models/rebuilt.npz
py -3.12 -B x_lock.py
```

The expected SHA-256 for the frozen model is `43a92535a56c8c32b5418291d2c7a3f6b193de498b7136467c04210fa2791ab8`. If you only have the source kit, copy the verified rebuilt file to `models/v8x.npz` before running x_lock.py. Different ZIP or NumPy versions can affect the byte hash.

To regenerate native libraries with the MSVC x64 build tools, run `native.cmd`, `turn_native.cmd`, `graph_native.cmd` and `count_native.cmd` in a scratch copy. Local recompilation may change the compiled DLL hashes. The frozen evaluation scripts intentionally check the distributed runtime. For a Windows package, install PyInstaller and PyOpenCL including its DLLs in the build environment, then run `py -3.12 -B v8_pack_gpu.py`.

### Reproduce the tests

The following PowerShell settings limit the command session and its children on this computer. The test programs run sequentially unless launched in multiple shells. Start from a copy if you want to preserve the supplied reports. Scoring scripts replace their corresponding local results. The two public math datasets are downloaded and hash-checked by v5_eval.py if missing. Only the evaluation step needs those datasets.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
[System.Diagnostics.Process]::GetCurrentProcess().ProcessorAffinity=[intptr]5
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
py -3.12 -B x_arith_test.py --native
py -3.12 -B x_parity.py v8x
py -3.12 -B x_development.py v8x
py -3.12 -B x_eval.py v8x gsm svamp easy reasoning stress external fresh
```

V8, the pre-change control and the new model stay in separate directories. Comparisons to the earlier projects require the original adjacent **V8** directory, with its archived reports and run files. The first experiment lives in the adjacent **V8X-Control** directory. A clean source-only build of the final model does not need these earlier folders. x_ablate.py uses the original V8 sources for the controlled comparisons.

```powershell
py -3.12 -B x_ablate.py base
py -3.12 -B x_ablate.py other
py -3.12 -B x_account.py
py -3.12 -B x_memory.py
py -3.12 -B x_parity.py base
py -3.12 -B x_eval.py reference fresh
py -3.12 -B x_eval.py control fresh
py -3.12 -B x_dev_reference.py
py -3.12 -B x_report.py
```

The x-prefixed programs document this experiment. Older numbered evaluation and release scripts remain for their imported utilities and the history of the original V8 project. Use the commands above with the packed archive.

