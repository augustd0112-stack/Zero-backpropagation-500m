# V8 development notes

The release goal was broader competence in the V7 architecture within the same 500 million coefficient budget. The main engineering constraint was interference. Several circuits can recognize the same input. The output grammar accepts the first one whose gate fires. A new circuit can therefore reduce accuracy even if its own calculations are correct.

## Small prototypes

The initial quantity prototype selected relevant nouns and people on 20 of 24 authored cases. It also intercepted three earlier math problems, two transfer questions and a partition question incorrectly. Modifiers such as “more” separated a quantity from its noun. A delayed noun key and tighter comparison and transfer guards raised the new group to 22 of 24 and restored those six earlier answers. The final reader separated the conditions for a rounding operation from the conditions for generic grouping. It passed 24 of 24.

A personal fact could be corrected in the new registers while the inherited graph still supplied an older value. The supported person-specific readout now precedes the shared graph response. A similar priority adjustment lets a geographic join retain the country key for a follow-up question. The word group improved from 258 to 262 of 262 in the last two combined compact checks.

An early follow-up arithmetic build tried to address a nonexistent position in the length counter. This was a compilation error. The corrected circuit uses explicit operation and operand masks and stays within the counter's range.

## Compact development results

The final 49,293,669-coefficient model passed 1,559 of 1,562 checks across 18 groups. See the [per-group counts](COMPACT.json). Run `py -3.12 -B v8_compact_development.py` from the extracted folder to repeat them. The two drivers use exact numeric checks and word-delimited expected phrases. In three task checks V8 said “That completes the list.” The scorer required the standalone word “complete”. These remain failures in the published counts. An earlier substring check accepted those responses.

| New group | Correct | Scope |
|---|---:|---|
| Deduction | 533/533 | Signed implications, quantification, contradiction, multi-turn clauses |
| Language and facts | 262/262 | Word forms, semantic relations, ordered ranks, capital and region joins |
| Conversation | 108/111 | Person memory, project constraints, task order, corrections and choices |
| Numeric follow-ups | 60/60 | Revisions, chained operations, undo and recall |
| Quantity selection | 24/24 | Labels, subjects, noun groups, transfers and container capacity |

The development programs intentionally reuse language structures, vary parameters and in some cases check several properties of the same conversation. Counts across these cases cannot estimate general conversational intelligence. The [full evaluation](../V8_RESULTS.md) also compares V7 and V8 on a larger development pass, separate public tests, prior collections and the 160 newly authored tasks.

## How to check the result independently

The [model freeze](freeze.json) ties the model archives to their source files, the previous version and the shared scorer. A separate [manifest](external-freeze.json) pins the new evaluation and scoring script. The model runs one problem at a time, with the session cleared between cases. The evaluator alone sees the expected answer. The [new test file](../v8_sealed.py), [replies](external.json) and [source-only reconstruction](CONSTRUCTION.md) are supplied so the comparison can be checked locally.

The compiler and test writers used AI assistance. No language model, external solver, answer table or benchmark loader runs as part of V8 inference. The main benchmarks ran on the CPU reference executor. The shipped app also accelerates graph inference and long searches on the [R9700](RADEON.md). Results are specific to the provided workloads and machine. Tests ran concurrently, so their timings should not be read as a controlled V7 versus V8 speed comparison.

