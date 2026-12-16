# V8 on the AMD Radeon AI PRO R9700

The Windows chat program loads the same V8 archive and runs two operations on the Radeon through OpenCL. It uses the GPU for active recurrent graph steps and for scoring at least 1,536 stored excerpts. The CPU handles reading, final output, shorter lookups, shifts, text I/O and scheduling. The chat process limits its Windows affinity to two logical processors or fewer and sets single-threaded BLAS. On the test PC with 32 logical processors, two busy threads would represent about 6.25% of the available logical processor time. Windows can report a different utilization value. This limit affects only chat. The separate research scripts keep their own worker settings.

## Which processor was faster?

The test device reported AMD Radeon AI PRO R9700, gfx1201 and driver 3686.0 (PAL,LC). The table shows elapsed milliseconds per operation. Graph timings are the median of three different warm prompts. The other rows are medians of repeated trials.

| Operation | CPU ms | R9700 ms | Used in chat |
|---|---:|---:|---|
| Read one token | 1.56 | 17.99 | CPU |
| Recurrent graph, warm | 54.70 | 25.76 | R9700 |
| Score and read 512 excerpts | 3.42 | 5.74 | CPU |
| Score and read 1,024 excerpts | 6.55 | 6.95 | CPU |
| Score and read 1,536 excerpts | 10.04 | 6.49 | R9700 |
| Score and read 4,096 excerpts | 26.78 | 6.36 | R9700 |
| Score and read 11,736 excerpts | 58.60 | 6.46 | R9700 |
| Shift 11,736 excerpts | 5.18 | 6.24 | CPU |
| Final tick with graph bypassed | 20.09 | 157.81 | CPU |
| Final tick with graph enabled | 33.98 | 154.29 | CPU |

The [first graph call](radeon_graph.json) took 90.32 ms on GPU versus 58.04 ms on CPU. Keeping the graph resident amortizes this cost when graph reasoning repeats. The CPU reference and GPU agreed on every one of 41,256,835 activation slots for each of four graph prompts. The [memory tests](radeon.json) used synthetic bit patterns with real archived coefficients. They checked scores, first-winner tie behavior, projected bits and the shifted memory at 14 sizes. Graph and memory timings include transfers. A fast full-memory lookup says nothing about recall accuracy after 11,736 turns.

The [dependency scan](depth.json) found 1,294 ordered layers per read tick and 12,040 per final tick. Dispatching an entire phase at once would let a gate read its inputs before they were ready. The [deep stage test](radeon_serial.json) synchronized by layer with state already on the device, excluded transfers, and compared every activation with the CPU for four synthetic states per stage, omitting the first from the timings. The CPU won all three comparisons. A different kernel strategy or hardware could change these choices.

## Complete replies

The [paired chat check](radeon_chat.json) alternated execution order and matched **44/44 turns** on text, reasoning readout, memory hit, history, scores, persistent bits and working context. It included 38 demonstration turns, four graph prompts and two turns with synthetic full memory. The GPU executed 15 graph calls and two long lookups. For the 13 ordinary graph calls after the first, median end-to-end reply latency was **77.83 ms hybrid versus 113.08 ms CPU**. These figures exclude startup. The initial hybrid model load and setup took 3.61 s in that Python test. Other work was running with restricted CPU affinity. These small measurements do not predict speed across all workloads.

The [standalone check](radeon_exe.json) requires the R9700, replays all eight recorded conversations and compares the hidden [window test](radeon_window.json) to the original CPU output. The main [benchmark report](../V8_RESULTS.md) uses the frozen reference executor. Equivalence checks sample the accelerated backend separately.

## Repeat the checks

Run from the extracted directory on a Windows x64 PC with an R9700 and its OpenCL driver. The executable includes the Python dependencies. The source checks use Python 3.12 with NumPy 2.5.1 and PyOpenCL 2026.1.5. The bundled layout helper can be rebuilt with MSVC using `build\ggraph.cmd`. A rebuild may change the binary hash.

~~~powershell
.\Run-V8-R9700.cmd
py -3.12 -B v8_radeon_exe.py
py -3.12 -B v8_radeon_check.py
py -3.12 -B v8_radeon_graph_bench.py
py -3.12 -B v8_radeon_bench.py
py -3.12 -B v8_radeon_serial.py
py -3.12 -B v8_depth.py
~~~

The [OpenCL adapter](../v8_radeon.py) binds the stored attention weights to kernels and forwards phases by block pointer and tick range. The [graph executor](../v8_radeon_graph.py) evaluates each dependency level in order. The [layout helper](../build/ggraph.c) computes a destination's level as one plus the maximum level of its same-block inputs. Inputs outside the block start at zero. It rejects multiple writes and writes after a prior external read. Since each block runs in its original order and each latch reads a snapshot, gates within a level can run concurrently. Scores use integer arithmetic and ties prefer the earliest row with a positive score. No new model coefficients are required.
