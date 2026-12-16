# V8X-Control

This is the earlier 159 million parameter memory experiment for Zero-backpropagation-500m. It has 490,520,208 parameters in total, including a 159,000,000-coefficient memory bank with 11,752 age-dependent excerpts and 422,341 retained word positions. The later V8 Experimental release uses a different 22,166,164-coefficient bank. Their internal display names coincide. Check the archive hash and total count to identify this control. Other circuits changed between builds, so the score difference cannot be attributed to memory alone.

## Recorded results

The independent 120-case test measured **48/120 (40%)** under its published scorer and **39/120 (32.5%)** on strict answers. Math requires a bare number. For other prompts the primary scorer can accept the expected term in a sentence or a leading yes, no or unknown.

| Category | Primary | Strict |
|---|---:|---:|
| Math | 19/60 | 19/60 |
| Language | 7/20 | 4/20 |
| Logic | 12/20 | 12/20 |
| Memory | 10/20 | 4/20 |

Developer checks scored 190/200 across search (10/18), events (40/42), fractions (44/44) and other exercises (96/96). These use developer-authored forms. Results from the later 299-case development suite are not comparable. See [independent results](results/control-fresh.json), [development results](results/trial-development.json), [memory checks](results/memory.json) and [the original compiler log](build/trial.log).

## Run on Windows x64

Extract this archive into a directory named `V8X-Control` next to the separate `V8-Experimental` directory. Supply the original numerical archive separately as `V8X-Control/models/trial.npz`. The ZIP contains no model weights. Its SHA-256 should be `2e5fa5ce80a77e79043ee2f295a3d3b662b46ade426e2de4b00cb0f31b2091c2`. The hash is also in `SHA256SUMS.txt`. Never substitute the later `v8x.npz` file.

Run from `V8X-Control` in PowerShell with Python 3.12 x64. The sample limits work on the original Windows workstation to logical processors 0 and 2. Adjust the mask if your CPU has fewer processors.

```powershell
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
[System.Diagnostics.Process]::GetCurrentProcess().ProcessorAffinity=[intptr]5
py -3.12 -m pip install numpy pyopencl psutil
New-Item -ItemType Directory -Force models
Get-FileHash -Algorithm SHA256 models/trial.npz
py -3.12 -B v8_radeon.py --model models/trial.npz --cpu --terminal
```

Use `--require-gpu` in place of `--cpu` to require the Radeon AI PRO R9700 OpenCL path. The included native DLLs are Windows x64 binaries. To rebuild with MSVC x64, use `native.cmd`, `turn_native.cmd` and `build/ggraph.cmd`.

To construct a candidate archive from source, create the models directory as above and run the following. The original compiler log and scores refer to the recorded hash. Rebuilding on a different setup can change archive bytes. Verify the hash before using a rebuild as the historical control.

```powershell
py -3.12 -B dialogue_v8/compile_experimental.py --out models/rebuilt.npz
Get-FileHash -Algorithm SHA256 models/rebuilt.npz
```

For test replay, keep an untouched copy of the reports. These commands use the R9700 and replace the corresponding score files. The final command uses the sibling V8 Experimental evaluator and writes results there.

```powershell
py -3.12 -B x_development.py trial
Set-Location ../V8-Experimental
py -3.12 -B x_eval.py control fresh
```

The optional `x_memory.py` comparison additionally requires the original V8 project with `../V8/turn.dll` and `../V8/models/v8-500m.npz`. The inherited evaluation files include historical utilities. Only the commands documented above are needed for the control.
