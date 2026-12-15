# Relational inference

Run `py -B -m dialogue_v3.dev_graph` from the project root. This builds a
48-row network in memory with the same turn token inputs and native threshold
executor as the dialogue model. It checks graph validity and output text
directly, with the dialogue generator and other answer modules omitted.
The examples in the test file are never loaded by the model compiler.

The turn compiler retains the edge rows, one discourse subject and 33 additional
bits for the previous class query. A standalone “why?” reuses that query and
reconstructs a positive proof from the current edges. A missing proof, a
negative answer or a proof requiring a conjunction has no verbal explanation.

Two forward traversals evaluate class membership for the queried subject and
predicate. For a unary negative edge, the auxiliary key holds the excluded
predicate. Matching both reachable sets against the two sides of this edge
allows a negative conclusion in either direction. A conjunction instead uses
the auxiliary key to check the second premise and fires only when both are
supported. A color can be an intermediate predicate. A direct color assertion
has priority over inferred colors for a color lookup.

Comparisons normalize inverse phrases to the same directed relation. For
superlatives the network identifies source or sink candidates, requires that
all candidates agree on the same name, and checks coverage of all active
edges. The ordering should be acyclic. These checks reject disjoint chains
and tied candidates, but cannot detect every inconsistent cycle within a
larger connected order.

The grammar handles a limited set of sentence shapes and single-token names.
The article and clause boundary decisions are heuristic. The most recent
location or holder replaces the prior endpoint for an object. An object can
follow its holder through several moves. A location lookup returns the last
reachable endpoint, which may be the holder if no place has been supplied.
The graph keeps one subject for pronouns. Arbitrary pronoun resolution,
temporal snapshots and general natural-language entailment are outside
this module.
