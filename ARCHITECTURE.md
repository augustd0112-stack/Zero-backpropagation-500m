# Neural Lego · Circuit design

## What was constructed

This is a recurrent network of sparse affine maps with binary step activations, synchronous state and parallel output slots. It is a language transducer for a controlled set of tasks. It has no next-token probability distribution, training corpus, gradient updates, pretrained embeddings, sampled text generation, external language service or in-context parameter adaptation.

The organizing idea is to use exact, nonoverlapping signals for truth, numbers and compositional roles. A clause can introduce a fresh name, two slots can bind it by equality, and a later wave can reuse that binding as evidence. A small set of control bits gates the distinct answer banks. The network exposes a deterministic path from words to output rather than relying on a fit to examples. No scientific priority claim is made.

The Python builders describe computation **at compilation time**. They never see an input question. They unroll operations into threshold rows, then write the network and vocabulary. The grammar and lexicon reflect the designer's own knowledge. An arithmetic answer, route or inflection is never stored as a prompt-response pair. The compiled factual subset stores individual relations, which can also be queried in reverse or composed with prompt facts.

## Boundary of the network

[engine.py](engine.py) lowercases, normalizes a few operators, splits alphabetic runs, digit strings and punctuation, assigns 16-bit token identities and supplies unsigned decimal literals as 32 binary features. A lexical item uses its vocabulary index. A new string gets a fresh identity counting down from 65,535, reused on every recurrence of the string in that prompt. This makes equality and copying possible without assigning semantics to a spelling. Static lexical recognition, distinctions among words, inflection and number-word interpretation are circuits. The host does provide the spelling dictionary and numerical input encoding.

Every tick has five marker bits for first token, end of input, padding, alphabetic and numeric type plus the 48 identity and value bits. The model receives one end pulse and a fixed upper bound on padding. [kernel.c](kernel.c) visits the stored rows of each enabled block in dependency order, then snapshots the active register inputs and commits them simultaneously. The host schedules clocks, checks for an unchanged state during repeated padding and decodes fixed output slots. It never branches on arithmetic operators, a graph relation, a language command, or a question type. The optional CLI context command simply prepends user text. The output host drops zero slots, looks up token IDs, joins suffix pieces, and attaches a numeric sign or period. No external parser, search routine, arithmetic evaluator, string inflector or fact file is loaded by the prediction engine. [baselines.py](baselines.py) is evaluation-only.

Phase masks are 1 for a regular input, 2 for the end, 16 for the first padding frame, 4 for repeated padding, and 8 for the final readout. Builders group masks, e.g. 3 for reading and 28 for recurrence including final evaluation. Readout sees the current state before a final write. With repeated identical frames and fixed preparation outputs, the transition is a deterministic function F. If F(s) = s, induction gives F^k(s) = s. The engine can skip remaining repetitions and still evaluates the final readout. [verify_kernel.py](verify_kernel.py) checks this against an interpreter with no early stop.

## Compiler and accounting

A neuron writes 1 exactly when its input meets the threshold.

$$y_j=H\left(\sum_{i<j}w_{ji}x_i-\theta_j\right),\qquad H(z)=[z\geq 0].$$

A register represents one binary feature retained between ticks. Each register has one routed unit connection at commit and holds its old value when its clock is disabled. Signed integer coefficients allow exact computation. The loader validates buffer bounds, topological ordering within rows, register indices and a 32-bit absolute sum bound. The archive stores flat int32 arrays, with each row encoded as destination, threshold, fan-in and source/weight pairs. Blocks provide phase masks and ranges. Links carry phase mask, destination and source. UTF-8 metadata contains the lexicon and output wire IDs. There are no implicit trained matrices.

[The compiler](circuits.py) folds constant wires 0 and 1, merges terms on the same input, removes zero coefficients, evaluates always-true or always-false bounds and caches small repeated gates within a phase. Direct wires have no extra affine layer. The count includes every remaining synapse, one threshold per neuron even if zero, and one unit connection for each synchronous register. It excludes source/destination addresses, masks, vocabulary spellings, output indexing, activation storage, and repeated applications of the same parameters. A coefficient does not cost an additional parameter for each bit of its machine representation. Trainable parameters are zero.

| Profile | Synaptic coefficients | Thresholds | Register links | Total |
|---|---|---|---|---|
| Seed | 22,664 | 4,584 | 37 | 27,285 |
| Syntax | 130,858 | 15,062 | 332 | 146,252 |
| Core | 1,212,137 | 388,960 | 11,777 | 1,612,874 |
| Wide | 6,833,661 | 2,344,054 | 44,065 | 9,221,780 |
| Long | 34,343,101 | 11,773,782 | 183,393 | 46,300,276 |
| Atlas | 75,265,085 | 25,772,054 | 382,689 | 101,419,828 |

Each archive stands on its own. [The manifest](results/freeze.json) gives the counts per module, raw file sizes and SHA-256 hashes. Both the builder and reader enforce the project ceiling. The neural parameters occupy only part of a file, since sparse connectivity also needs addresses.

### Reusable identities

For binary inputs, a threshold of one implements disjunction. A threshold equal to fan-in implements conjunction. Inversion is H(−x). A selector is the OR of (s AND a) and ((NOT s) AND b). Applying this identity to every bit gives conditional vector writes. A bank of mutually exclusive selectors can OR masked words. The first-true selector uses a doubling prefix circuit followed by inhibition from the prefix just before each index.

For constant key k, the score formed by adding bits where k is one and subtracting bits where k is zero has maximum popcount(k), attained only by the exact key. For two dynamic bits a,b, equality is H(2 AND(a,b) − a − b). Conjoining bit equalities implements exact associative addressing. There is no nearest-neighbor fallback. Distinct IDs cannot collide within a valid prompt. Two meanings represented by the same word can still be confused.

## Arithmetic and induction

[arithmetic.py](arithmetic.py) compiles two's-complement operations. For bits a, b and carry h, set t = a+b+h. The next carry is H(t−2). The sum bit is H(t−2H(t−2)−1), which gives parity on the four possible counts. The two outputs satisfy t = sum + 2 carry. Chaining proves modular addition by place value. Complement and a carry-in of one implement subtraction. Sign checks catch signed overflow. Products use shifted partial rows. Unsigned restoring division maintains a residue below the divisor, shifts in the next bit and conditionally subtracts the divisor. Sign restoration truncates toward zero, with remainder of the dividend's sign.

An expression frame holds a committed sum, its uncommitted higher-precedence term and pending operation bits. Addition commits the term, multiplication and division update only the term. Eight stored outer frames implement parentheses by shift and restore. Each sum and term has a second coordinate for the coefficient of one variable. Products admitting at most one nonconstant operand remain affine. For a*x+b = u*x+v the final division tests (v−b)/(a−u), rejecting zero denominator, inexact integer solutions and detected overflow. The circuit supports a restricted integer syntax and cannot certify arbitrary mathematics. Number words through 99 use delayed token features.

The decimal readout in [build.py](build.py) processes the magnitude most significant bit first. Each decimal digit d accepts a carry b, forms 2d+b, emits a carry at ten, and restores the value modulo ten. Any desired binary output feature f on 0 through 19 with f(0)=0 is exactly the sum of the first differences f(k)−f(k−1) times H(2d+b−k) for k from 1 through 19. The resulting binary features select digit token vectors. Leading blanks, sign and numeric suffix selection all have gates.

The sequence module simultaneously maintains finite differences through degree three, exact ratio tests, adjacent sums and two interwoven arithmetic progressions. Violation bits invalidate a candidate as the prompt proceeds. A fixed priority selects a continuation. This is bounded induction under explicit hypotheses. Finite observations never establish a unique continuation, and a comma-separated list can trigger this module in an unrelated question.

The quantity module uses four name slots and one signed balance per slot. Events write the addressed records, including debit and credit for transfers. There is no separate object type for each balance. A pronoun can reuse a recent actor. Long stories, changing subjects and mixed units are unreliable.

## Word order and language

[order.py](order.py) projects each retained token into a 32-position register bank. For signed sorting, each more significant bit updates an inequality with H(b−a+previous−1), reversing the sign-bit comparison. A differing bit overrides the previous result and equal bits preserve it. In a sorted bank the insertion mask is a suffix of ones. The first true position accepts the new entry and all later positions take their predecessors. This preserves sorted order by induction. Parallel occupancy and duplicate masks support filtering, counts and ranks. Widened sums, the two central elements and an optional half token implement exact medians. Permutation selectors implement rotation and reversal. Palindromes compare word or number tokens.

[language.py](language.py) uses 565 verb paradigms and 485 noun pairs. Surface-form matches project to a lemma index, with separate tense, aspect, voice, number and negation bits. Two bounded argument banks capture nominal phrases up to six tokens. Changing voice exchanges both argument and agreement features and projects pronoun case. A finite auxiliary is selected in priority order from modal, perfect, progressive/passive, do-support and lexical forms. Inverting the finite slot produces questions. Other readouts project semantic roles, number or tense. The language bank has 18 slots. One ambiguous form or unfamiliar predicate can invalidate the entire interpretation. It cannot build arbitrary recursive syntax.

## Relational inference and planning

[graph.py](graph.py) retains up to 13 content tokens per clause. It compares slots with alternative lexical patterns and uses first-match inhibition to bind single-token arguments and a relation. An engineered lemma list handles a subset of plurals. A recent argument supplies limited pronoun resolution. A rolling memory holds N rows with relation features, source, destination and an optional second premise. A write can disable a stale location, ownership, color or similar attribute. Disabled rows still consume positions until shifted out. Multiple queries can appear, but only the final recognized query is intended for output.

For an ordinary directed relation, define A(i,j) as eligibility of both rows, equality between the destination of j and source of i, and permission for j to propagate. Let B(i) require an eligible row beginning at the query origin. A recurrent reachability unit updates as

$$r_i(t+1)=r_i(t)\;\lor\;B(i)\;\lor\;\bigvee_j[A(i,j)\land r_j(t)].$$

With all r initially zero, the first tick marks precisely length-one witnesses. If tick t marks all witnesses of length at most t, extending one eligible edge yields exactly the witnesses of length at most t+1. Reachable bits never clear. A simple path cannot use more edges than the stored graph. A second conjunction matrix adds the requirement that another premise has also been reached. Negative conclusions can terminate proofs but cannot propagate as positive premises. A second directed wave tests reverse comparisons. Conflicting direct support returns unknown for that question. Positive consequences may still propagate from inconsistent premises.

When a path row is first discovered, a bank captures the active predecessors in the preceding wave. With unit edge lengths any such predecessor is on a shortest witness, since an earlier one would have discovered the row sooner. The cursor chooses a first-reaching goal, follows recorded predecessors with a deterministic tie break and shifts destinations into forward order. No host-side route reconstruction occurs. The network has a budget of 2N+5 padding ticks for discovery, unwinding and readout. A route beyond the output bank is suppressed. There are at most 48 route edges for Core and 64 for Wide, Long and Atlas. Explicit proof text uses a shorter bank for up to ten nonconjunctive positive links. The recorded links are witnesses, not general natural-language explanations.

[knowledge.py](knowledge.py) supplies 375 one-token associations across country capitals, continents, element symbols, atomic numbers and planet positions. They include spelling aliases. Matching one side of a pair projects the other side. Nested queries use a projected token as the next query key. The stored facts are a small, manually specified subset without independent fact validation. Names with spaces, accents and alternate spellings can fail.

The final projection favors a valid language transformation, then a list command, arithmetic responses or detected errors, and a graph answer. Remaining inputs receive a single unknown token. This is explicit routing inside the network. Conflicting interpretations and nonexclusive learning-free heuristics are its main weakness.

## Design changes and stopping criterion

Seed verified arithmetic and output construction. Syntax added morphological transformations. Core added the general arithmetic, list and relational components. Debugging exposed a leading-zero error for negative outputs, inconsistent treatment of articles in questions, competing language and number-filter signals, and an initial fixed schedule that stopped after 39 links. The fixes separate sign from digit occupancy, restore a trailing label A, resolve voice/polarity commands first, and use a fixed-point test with a size-dependent bound.

Wide, Long and Atlas spend capacity on additional fact slots and the quadratic address and witness matrices. Atlas alone spends 89,614,291 parameters on associative comparisons. The 101.4M version reached 576 meaningful facts within a 3,072-token interface. A larger bank would mainly add comparisons and approach the input ceiling for five-token facts. No additional grammar or open-ended ability followed from scaling this mechanism. The remaining 398,580,172 parameters of the budget were left unused. Better compositional parsing, typed entities, grounded semantics, coherent long generation and calibrated abstention remain open problems.
