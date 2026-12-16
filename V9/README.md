# Zero-backpropagation-500m V9

V9 is a local experimental successor to V8 Experimental. Its weights come from a deterministic circuit compiler. It learns nothing from chat sessions. The most useful comparisons are the [paired tests](RESULTS.md), [independent tests on the new abilities](TRANSFER.md), [circuit descriptions](RESEARCH.md) and [resource and failure analysis](AUDIT.md). V8 and V8 Experimental remain separate.

The revised model has **499,960,863 physical coefficients**. On 1,319 GSM8K problems it got **185 correct (14.03%)**, three fewer than V8 Experimental. The 40% goal remains open. On SVAMP it gained 20 answers, reaching **352/1,000**. The independent targeted test improved from 34 to 41 out of 100. The broader blind replay tied at 30/140, and the earlier reasoning suite fell from 20 to 18 out of 180. All 160 structured stress checks passed.

The earlier preview was better at some grouped events and scored 357/1,000 on SVAMP. Revised V9 restored overlapping comparisons and unit handling on development probes. Its event probes dropped from 98 to 68 out of 100. Both versions are experiments. These measurements do not support replacing V8 Experimental across the board.

## Chat on Windows x64

Double-click **Run-V9-Window.cmd** for the window or **Run-V9.cmd** for a terminal. The portable **dist/Zero-backpropagation-500m-V9.exe** includes the full weights. It unpacks on startup. Give it time to load and allow at least 8 GB of free system RAM. You can also start the executable with `--window` or `--terminal`.

In the terminal, `:new` clears the conversation and `:quit` exits. Use `:think on` to show available arithmetic and relation readouts, `:why` to review the last one and `:think off` to hide them. These are partial projections of active calculations. A displayed calculation can be valid even when the model chose the wrong equation.

Try entering `Reverse the words: moss fern cedar` and then `Undo`. You can also introduce yourself, discuss a topic and ask what name you gave. It has a limited vocabulary and hand-designed grammar. Unfamiliar wording may trigger a generic reply or a confident mistake. Verify its answers independently.

The runtime uses AMD Radeon AI PRO R9700 OpenCL for the active graph and longer histories, and native CPU kernels for sequential work. On Windows the main launcher restricts the process to at most two logical processors. Use `--require-gpu` to reject fallback, or `--cpu` to select the native path. The app runs offline without a server, external model or LM Studio. The Windows package was built locally and is unsigned.

## Run from source

The ZIP contains the source, native libraries, tests, results and reconstruction instructions. The numerical archive is distributed separately. Extract the ZIP to an empty directory and place the weights at `models/v9.npz`, or regenerate them there. The existing project already has the files in place. Run PowerShell in the extracted directory. Python 3.12 x64, NumPy and the Windows runtime DLLs are needed. The evaluator uses psutil. The GPU path uses the Windows PyOpenCL wheel and a compatible AMD driver.

```powershell
py -3.12 -m pip install numpy psutil pyopencl
py -3.12 -B v9_lock.py
py -3.12 -B v8_radeon.py --require-gpu --window
py -3.12 -B v8_radeon.py --cpu --terminal
```

## Rebuild and verify

A full rebuild requires several GB of working space and additional RAM beyond inference. The compiler takes no dataset or model inputs. Run the following in a dedicated PowerShell session on this workstation. The affinity mask selects logical processors 0 and 2. Adapt it for a machine with fewer processors.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
[System.Diagnostics.Process]::GetCurrentProcess().ProcessorAffinity=[intptr]5
[System.Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
py -3.12 -B dialogue_v8/compile_experimental.py --out models/rebuilt.npz
Get-FileHash -Algorithm SHA256 models/rebuilt.npz
Get-Content results/rebuilt.txt
```

Compare the rebuilt hash with the recorded one. In a fresh source-only copy put the matching archive at `models/v9.npz` before running the verifier. To reproduce the second assembly in a scratch directory, run `py -3.12 -B build/prepare.py` then `py -3.12 -B build/probe.py verified`. This creates and reads a local intermediate circuit cache. Only load a cache you generated yourself. Python, NumPy, ZIP library versions and file line endings can affect byte hashes. Keep the original freeze manifest.

The compiler entry point retains its inherited name. `dialogue_v8/chat_compile.py` constructs the computation graph and weights. `engine.py`, `chat_engine.py` and `v5_engine.py` contain tokenization and recurrent inference. `v8_radeon.py` is the V9 launcher. To rebuild native libraries with the x64 MSVC tools in a scratch copy run `native.cmd`, `turn_native.cmd`, `graph_native.cmd` and `count_native.cmd`. Recompiled DLLs may differ from the archived binaries. Install PyInstaller alongside PyOpenCL and run `py -3.12 -B v8_pack_gpu.py` to build the Windows package.

## Reproduce the tests

Use a copy if you want to preserve the original measurement files. The public math tests download only their checksummed evaluation data on first use. The other suites are local. The GPU replay commands require an R9700. Evaluation scripts never feed the expected answers to the network.

```powershell
py -3.12 -B v9_lock.py
py -3.12 -B x_arith_test.py --native
py -3.12 -B v9_cell_check.py
py -3.12 -B x_parity.py v9
py -3.12 -B x_stages.py
py -3.12 -B v9_context.py
py -3.12 -B x_development.py v9
py -3.12 -B v9_dev.py v9
py -3.12 -B v9_eval.py v9 gsm svamp easy reasoning stress external fresh blind
py -3.12 -B v9_baselines.py
py -3.12 -B transfer_eval.py v9
py -3.12 -B transfer_eval.py report
py -3.12 -B v9_report.py
py -3.12 -B v9_audit.py
```

Paired reference scores are included. For the original control builds and replays, the adjacent **V8-Experimental** folder is required. The old binary-memory comparison uses the adjacent **V8** folder. Neither is required to compile V9. The **V9-Preview** folder preserves the first sealed build and its results for comparison. All these folders stay local.

```powershell
py -3.12 -B v9_control.py
py -3.12 -B v9_account.py
py -3.12 -B x_development.py share
py -3.12 -B v9_shared_check.py
py -3.12 -B x_memory.py
py -3.12 -B v9_dev.py previous
py -3.12 -B v9_eval.py previous blind
py -3.12 -B transfer_eval.py previous
```

