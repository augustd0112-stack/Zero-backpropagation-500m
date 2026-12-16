# V7 experiment log

## Development

These figures come from six successful compact builds before the V7 benchmark run. Each group uses the first batch of the development generator. The tests are a debugging instrument. The compiler and tests were written together, so a high score provides little information about transfer.

| Compact build | Coefficients | Passed | Change under investigation |
|---|---:|---:|---|
| A2 | 42,892,215 | 496/549 | Combine the initial expression chart, temporal, rational and transaction circuits with V6 |
| A3 | 43,714,769 | 538/549 | Resolve conflicts between detectors and earlier routes, including conservation and units |
| A4 | 44,796,269 | 564/572 | Add 12 scope and 11 linear-relation probes alongside the new modules |
| A5 | 44,811,025 | 569/572 | Reset the repeated-event flag at clause boundaries and prioritize a verified age relation |
| A6 | 44,963,425 | 571/572 | Separate rate periods, recognize a distributive pronoun and assign parallel percentages |
| Shipped compact V7 | 44,985,191 | 572/572 | Separate overhead from per-unit charges before computing a margin |

The exact [per-group counts](PROTOTYPES.json) were transcribed programmatically from the build logs. The development set changed during the work. In particular, an unrealistic number of attendance days per week was removed from the range sampled by the finance generator in A6, which also changes that batch's numeric values. Do not interpret the rows as a controlled comparison. Only the final compact and full V7 compilers and weights are in the distribution. Run `py -3.12 -B v7_compact_development.py` to check the final compact row. The larger [development pass](development.json) uses more variants and compares both full models.

## What the experiments show

The development check for damaged inventory distinguished a per-container loss from one loss across the lot. In A4 the network could see the word “each” in an earlier clause even when a later loss was a single event. The new register resets when a sentence ends or a numeral consumes the current event. This fixes a specific kind of scope error. It leaves other difficulties in deciding which quantities matter.

In the separate [arithmetic check](checks.json), all 245 tests passed and none of the 960 displayed equations formed an invalid arithmetic chain. On [new word problems](blind.json), V7 solved 27/200. Correct numerical operations are useful only after quantities, relationships and the question have been identified correctly.

One particularly clear limitation appeared in the [prefix test](stability.json). Adding “Please solve this problem.” changed zero V7 replies. Prefixing the question with “This is exercise 731.” changed 186 replies and lost every previously correct answer. There was no change in the correct solution. This is consistent with the bounded quantity slots and the chart's consumption of intervening terms. It does not identify the cause of every individual error.

The [public evaluation](../V7_RESULTS.md) counts each original question once. The other tests and the branch inspection are separate. Their best results cannot be substituted for the measured GSM8K score.

## Open problem

A future design needs a way to reject an irrelevant quantity, maintain competing links between people, objects and events and use the question to resolve them. Preserving several possible states per interval would consume additional coefficients and time. Exact arithmetic or a bigger excerpt memory alone cannot say which state the story describes. Any such change needs independent validation, including new blind problems and explicit checks for regressions.
