# What V9 changes

## Experimental design

The reference is the archived V8 Experimental model with 499,960,172 coefficients. V8, V8X-Control and V8 Experimental remain unchanged. The sharing control replaces only the V8 Experimental chart with the combined computation, retaining its 341 final-column splits. The preview then adds the new circuits. Development replays identified incompatible units, overlapping sums treated as independent quantities, and unstable ordering of multiple valid owners. The final build revises arbitration and ties. The preview source differences and scores are archived. Earlier tests are repeated comparisons, so the extra [targeted transfer set](TRANSFER.md) is the new independent check on this revision.

There is no optimizer, objective function, fitted parameter file or pretrained checkpoint in the construction path. The compiler constructs sparse rows from handwritten algebra, lexical classes, story constraints and grammar. Development cases were used to diagnose circuit behavior. The final numerical archive was sealed before its evaluation. Reference answers enter only external scoring. Reproducible builds provide evidence that these sources suffice to generate the weights. They cannot prove a negative about the full history of the project.

The runtime tokenizes text, maps words to IDs, loads sparse rows, schedules recurrent phases, runs the graph and attention kernels, and decodes the output. Domain-specific Python in the compiler emits neural operations. Its functions do not solve prompts at runtime. Words, control features and sentence patterns are hand engineered. This is a bounded neural language system with partial conversational abilities. It has no learned representation of unrestricted English.

## Packing without changing the representable IDs

A linear neuron packs a binary word as P = Σ 2ⁱ bᵢ. Starting at the high bit j, each threshold tests P ≥ 2ʲ and the next linear neuron subtracts 2ʲ times the bit. After each subtraction 0 ≤ P < 2ʲ. Induction recovers every bit exactly. The gated digit G(x,b,M) = ReLU(x + Mb − M) returns zero for b = 0 and x for b = 1 when 0 ≤ x ≤ M. A 16-bit equality can compare two packed magnitudes in both directions. Reusing endpoint packs reduces repeated work in the two 576 × 576 adjacency comparisons.

In multiplication, split one magnitude into four bytes and the other into 32 bits. Column t accumulates its carry and terms 2^(j mod 8) G(Aᵢ,bⱼ,255) with i + floor(j/8) = t. A column before the final carry is bounded by 4 × 255² + 1,023, which fits 18 bits. Pass the upper bits on and emit the low byte. The full product supports signed overflow checks. In restoring division, shift in one bit, write the remainder as high and low halves H,L and the divisor as E,D. The borrow is [L < D]. Set q = [H − E − borrow ≥ 0] and c = q AND borrow. Subtract conditionally to obtain H − G(E,q,65535) − c and L − G(D,q,65535) + 65536c. Flags distinguish invalid divisors and out-of-range results from an ordinary zero. The packed operators retain binary arithmetic where needed.

The native and OpenCL backends share the row encoding. A negative source denotes a four-byte scalar in the activation arena. Ordinary and bounded GPU sums use signed 32-bit arithmetic. The native mixed path uses a wider 64-bit intermediate and saturates to signed 32-bit storage. This distinction matters when estimating physical cost. Check the paired native tests in [arithmetic_parity.json](results/arithmetic_parity.json).

## Episodic memory

The original V8 bank used 343,644,168 coefficients. The intermediate experiment used 159 million. V8 Experimental and V9 use 52 × 422,341 + 17 × 11,752 + 4,648 = **22,166,164**. The fixed term pays for 952 encoding and 3,696 decoding coefficients. For present bit p and word codes u,v, a threshold on −|u − v| + p ≥ 1 accepts a present match. Pooling allows one contribution per query head. The earliest positive maximum wins ties. Only the retrieved excerpt needs decoding.

Up to 8,192 tokenizer tokens enter a single turn. Separately the model retains 11,752 age-dependent excerpts of 24 to 48 word IDs each. The 422,341 word slots do not form one continuous context. It cannot place an entire long conversation in simultaneous attention. All original V8 ages retain at least as many word positions. Packed history takes 1,128,192 bytes and its coefficients 88,664,656 bytes. These gains permit more circuitry elsewhere. They say little about the ability to remember the right fact.

## Shared arithmetic

For a/b and d/e the rational chart needs four products ad, be, ae and bd. A single circuit emits all three channels. The sum or difference uses ordered cross products over be. Multiplication uses ad over be. Division uses ae over bd or the reverse. Each output retains separate denominator, sign, zero, low-bit comparison and range evidence. The selection gates, flags and scores remain separate. The compiler reuses activations only for identical inputs inside the same conditional block.

One triple costs 10,557 coefficients versus 34,104 before sharing. Across 4,740 triples this saves 111,612,780 coefficients before other shared scoring. The full controlled rebuild uses **387,445,188**, a reduction of **112,514,984**. Its [development replay](results/sharing.json) matched 519 replies and the final readouts on all 299 cases. The [native cell comparison](results/cell.json) found zero differing bits out of 1,622,016 over 8,192 input sets. These measurements concern this circuit. A whole-model doubling of intelligence or speed has no experimental basis.

The three-state chart emits 14,220 reductions on spans of up to 16 quantities. The longer chart evaluates 6,377 splits across up to 34 operands in the final build. It retains 393 splits in the last column. Large numerator or denominator intermediates may exceed the representable range even when the reduced fraction would fit.

## Where the freed coefficients went

- **Story balances** store up to 24 quantities with participant, item, transfer partner, position and direction. Observed balances constrain unknown transfers or an opening balance. Opposite endpoints have opposite signs. Cash and physical inventory can move in different directions.
- **Grouped amounts and proportions** test partitions of up to 11 quantities and include grouped products, differences, scales, remainders and integer allocation. Bounds and reconstruction checks eliminate some invalid proposals.
- **Verification** projects leading proposals from each family. A unique active equation tests denominator × candidate = numerator with overflow checks. Without a certificate, agreement from other families can support a proposal. Several related charts are excluded from mutual support. The final revision protects established constraint solvers when simultaneous equations, unit changes, rational evidence or nested container rates are active. It uses a deterministic fallback when these checks do not decide. Certifying arithmetic cannot guarantee the interpretation of a sentence.
- **Discourse** retains 176 relation slots with explicit replacement, pronoun bindings, kinship and up to ten directed propagation rounds. If multiple live facts answer a reverse lookup the earliest owner takes precedence after corrections. The query still returns a single owner.
- **Conditionals** use a bounded truth-table circuit over at most 16 distinct events in 18 rows. Each event keeps up to three content words. It checks both polarities of the query. Complex syntax and long statements can fall outside the encoding.
- **Sequence editing** preserves up to 256 word positions for instructed transformations, a follow-up and undo. The word representation loses some case and punctuation. A colon helps identify the beginning of a sequence.

## Auditing the comparison

The coefficient ledger includes each stored synapse, each row bias, recurrent copy links and the entire memory bank. The audit also charges one extra coefficient per conditional scheduling mask as a conservative alternative. Routing positions, row headers, token strings and activation bytes are metadata or runtime storage. Counting those in bytes is essential for hardware planning. Branch skipping does not discount weights.

The evaluation captures eligible quantity readouts separately from the final reply. It measures coverage after the response. Its optimistic upper bound allows an oracle to replace every incorrect answer that already had a matching number. It cannot rescue questions with no matching candidate. Repeated benchmark scores are regression measurements. The newly authored probes are small and deliberately targeted, and developer-written exercises overrepresent supported forms. None establishes a competitive ranking against trained language models.

