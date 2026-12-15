# V5 arithmetic language circuits

See [the added compiler](semantic_math.py), [the integrated decoder](quantities.py) and [development exercises](dev_math.py). The production compiler takes only wires, lexical definitions and fixed arithmetic constants. Generated arithmetic answers flow through the same output selection and witness projections as other quantity derivations.

## From words to operations

A thermometer vector marks how many numerals have arrived so far. A read mask for the interval after amount i and before the next amount is the conjunction of occupancy i and the complement of occupancy i+1. During that interval, latches bind a pair of candidate unit identifiers, operator evidence, comparison targets and grammatical roles. A direct question inhibits body extraction. A subordinate condition can reopen it.

The arithmetic readout evaluates several candidate relations. Currency markers distinguish a per-unit charge from an item count. If the same rate relates x items in y days and z days are supplied, the new item count is xz/y. If z instead has the item unit and a duration is requested, the time is yz/x. Taking the product first avoids unnecessary truncation. A branch with a nonzero division remainder is normally inhibited. Money uses exact integer hundredths when the candidate has a fixed-point gate. A separate remainder gate permits rounding up a minimum required capacity.

For a named inventory the net checks unit agreement by AND over 16 bitwise equivalences. A selected credit adds its amount, a debit subtracts it and a suppressed amount contributes zero. The resulting recurrence is the signed sum of matching amounts, by induction over at most six events. Repeated per-container adjustments apply before expansion. One-time changes apply to the expanded balance. Each candidate checks sign and overflow before it may win.

For multi-turn updates, a validity bit and a 32-bit stock register are paired with a 16-bit noun register. A simple declaration can set both. A compatible explicit transaction on the following turn updates the amount. An unrelated turn can invalidate this short-lived memory. This channel is separate from the arithmetic result used by commands such as doubling a prior answer.

## Reproduce the checks

Run the commands from the release root after the compact archive is built.

    py -3 dialogue_v5/dev_quantities.py
    py -3 dialogue_v5/dev_math.py
    py -3 dialogue_v5/dev_math.py --integrated
    py -3 dialogue_v5/dev_math.py --integrated --model models/v5-500m.npz

The additional development exercise has 62 patterns with three draws of quantities or nouns per pattern plus four short follow-up conversations. The versions in the workspace can also be compared with a V4 archive using the optional flags --integrated --v4 --model models/v4-500m.npz. These are development checks. Language coverage and generalization must be evaluated separately.

## Limits

The arithmetic is exact only for a valid selected derivation and in-range operands. The association of words with amounts is heuristic. Ambiguous pronouns, time of day, nested clauses, quantities outside six active slots, unfamiliar units, implicit conversion, or a question containing its own facts may select a different operation. The readout can be numerically correct while the interpretation is wrong. The temporary inventory stores a single noun and balance. It cannot model unrelated concurrent accounts across turns.
