# V8 Experimental construction notes

This local experiment extends Zero-backpropagation-500m V8. The sibling directory V8 contains the unchanged earlier release. V8X-Control holds the earlier experimental compiler with paired-bit memory, its 490,520,208-coefficient archive and development record. The enhanced variant is separate and has no release tag.

## What the comparison isolates

1. Original V8 used 343,644,168 signed byte coefficients for the episodic bank. The first experiment used 159,000,000. This control has 19-operand expression parsing, increased implication capacity, a subset reduction chart and a rational ledger.
2. Recompile the V8 algorithms with packed arithmetic, packed comparisons and scalar memory. This yields 67,595,336 physical coefficients and tests compression by itself. This counterfactual is a separate build from the first experimental control.
3. Keep the packed base and add the non-math extensions. This version has 153,221,877 coefficients. The new parts increase signed-logic and associative fact capacity, and add typed order constraints across turns.
4. Enable the math extensions and their routing. The difference from step 3 is charged to math including the arithmetic reader, proof selection and cross-module interactions. Subtracting step 2 from step 3 charges non-math changes. This is a marginal allocation, so a different integration order may attribute shared work differently.

No optimization loop selects weights. The compiler is deterministic Python code for emitting circuits and lexical features. It accepts no examples, downloaded models or fitted tensors. The arithmetic uses fixed powers of two, small integers, thresholds and manually chosen feature priorities. Development probes informed design-level debugging. Dataset loaders live in evaluation scripts. Runtime inputs are the user's text and the session state. Matching independent build hashes demonstrate reproducibility from these sources. A hash cannot establish everything about the history of prior software.

## Packed circuits

For Boolean inputs bᵢ, a scalar linear neuron encodes an unsigned limb as Σ 2ⁱ bᵢ. Read out the most significant bit j by testing P ≥ 2ʲ and subtracting that threshold times the selected bit. Inductively the new remainder lies between 0 and 2ʲ−1. A gate on a digit 0 ≤ x ≤ M computes ReLU(x + Mb − M). For b = 0 the largest possible preactivation is zero. For b = 1 the result is x.

A dynamic equality test over two words packs each into a 16-bit value, emits both ordering inequalities and conjoins them. The first comparison costs 2 × 17 + 2 × 3 + 3 = 43 coefficients. Comparisons within the same phase can reuse already packed endpoints. V8's two 576 by 576 address matrices benefit from this sharing. Check results/arithmetic_parity.json for signed edge cases and binary versus packed operator sizes.

The signed product circuit first forms absolute magnitudes. Each byte of one is gated by bits of the other and shifted by its bit offset within a byte. A column sums at most four products of two bytes and its carry. The bound 4 × 255² + 1023 = 261,123 is below 2¹⁸. The low byte is retained and the upper ten bits feed the next column. The high product bits and output sign determine signed overflow. Division is restoring division in radix 65,536. For shifted remainder (H,L) and denominator (E,D), the low borrow is [L < D], the quotient bit q is [H − E − borrow ≥ 0], and carry c is q AND borrow. The new halves are H − G(E,q,65535) − c and L − G(D,q,65535) + 65536c. Divide-by-zero and range flags remain distinct from the numerical low bits. The fractional ledger also uses wide binary circuits.

Each sparse threshold row has one bias or comparison constant and one coefficient per incoming edge. The archive separately describes recurrent copies. A negative fan-in tag encodes a packed threshold, affine map or ReLU. A negative source index refers to an unaligned four-byte signed slot in the byte arena. Ordinary CPU threshold rows and the bounded OpenCL graph use signed 32-bit sums. The generic native mixed path accumulates into a 64-bit temporary and saturates to signed 32-bit storage. This avoids unsafe wraparound on wide intermediates. The mathematical subcircuits take their own range decisions. See circuits.py, arithmetic.py, kernel.c, turn_kernel.c, build/ggraph.c and v8_radeon_graph.py.

## Context

Each incoming excerpt has 48 word-ID positions. With age, some positions expire. Every original V8 slot retains at least as many words. There are 11,752 excerpt slots totaling 422,341 positions. The bank is searched by eight query heads. For a present flag p and integer codes u and v, the test −abs(u − v) + p ≥ 1 accepts exactly a present, equal pair. A per-head pool limits repeated matches to one contribution. Earlier positive winners retain ties. The scalar projections and shifts copy the codes. Only the winning row needs unpacking.

The coefficient count is 52 × 422,341 + 17 × 11,752 + 4,648 = 22,166,164. This includes 952 pack and 3,696 unpack coefficients. The stored attention coefficients are int32, so their physical size is 88,664,656 bytes. Session history uses 1,128,192 bytes of uint16 storage. The compressed parameter count by itself is a poor guide to disk or RAM requirements.

Each input turn still has an 8,192-token limit under the local tokenizer. The excerpt bank is selective recall. It cannot attend to every word in every prior message. Session vocabulary, finite clause stores and finite output slots impose separate limits. Chat state does not update weights.

## Reinvested capacity

The signed clause network holds 29 clauses, propagates for 27 rounds and checks up to 27 independent witness slots. The comparison network tracks up to 48 recent typed constraints between named endpoints. It propagates strict, weak and equality relationships separately across attributes. Longer chains and single-word names are supported only within the grammar.

The quantitative reader extracts nouns, quantity spans, times, prices, polarity, comparisons and query terms. One circuit searches disjoint subsets of up to six operands. Another compares possible directed rate paths and reconciles pairs of subtotals. A modular elimination circuit for up to eight named quantities checks its proposed integer solution against the input equations. The comparison reader and arithmetic reader can disagree. Evidence gates decide eligibility and rank answers inside the graph.

The three-state chart builds 14,220 alternative reductions across spans of at most 16 quantities. It keeps separate leading interpretations for a sum, product or ratio, and verifies candidates by numerical validity and lexical evidence. The long chart explores 6,325 interval splits over up to 34 operands, with fewer alternatives in the last column. It retains an unreduced numerator and denominator until the final division. Range checks can reject an intermediate even if a reduced rational would have fit. The charts share the reader. These are bounded alternatives with engineered priorities. The number of considered reductions is a capacity figure, not a count of successful reasoning steps.

## Runtime and limits

The R9700 evaluates independent layers of active graph queries. Only the verified core prefix crosses the bus. At least 512 live history slots activate GPU retrieval and 4,096 activate GPU shifts. Short lookups, ordered lexical scanning, the final arithmetic and generation passes run on the native CPU. Compilation and scoring also require the host. The program is a hybrid, with a two-logical-processor cap on this host. The launcher's CPU fallback is available for unsupported boards. Passing --require-gpu makes setup failures explicit.

Guarded blocks use an activation address in the schedule. Their contents still count even when bypassed. Check x_parity.py for the unguarded oracle comparison. The independent ledger counts physical coefficients, not address bytes, opcodes, layout metadata, vocabulary strings or transient memory. It also checks the ceiling with an extra connection charged per scheduling guard. See results/accounting.json for actual sizes.

This is an engineered language system with a finite grammar and rule-based circuit construction. It can select a wrong relation, use the wrong operator, ignore relevant quantities or produce generic replies. Printed calculations are selected intermediate wires. They are not guarantees that the problem was interpreted correctly. No benchmark answers or external inference services are part of the model.


## Device timing

The stage probe in x_stages.py used a development prompt, kept weights resident on the R9700 and supplied the active row schedule in advance. The single-token pass required 448 layer launches and measured 37.310 ms on the GPU versus 1.592 ms on the CPU. The graph-bypassed final pass required 5,160 layer launches and measured 122.465 ms versus 17.937 ms. Each median used three measured repeats, with zero byte differences in the activation arrays. This is a small timing probe during other work. The values describe this implementation and driver, not all possible execution methods.

Full-bank memory search measured 1.238 ms on the R9700 versus 7.098 ms on the CPU, including queue and transfer costs. The four short graph queries recorded during the parity run were slower end to end in hybrid mode than on the guarded CPU. Hybrid mode prioritizes the requested R9700 for graph queries. The two numeric benchmarks consist of single-turn questions. Check the graph call counts per suite before attributing speed or accuracy to either processor.

