# Relational inference in V4

[The graph compiler](graph.py) and [relation grammar](graph_grammar.py) expand declarative sentences and questions into threshold gates. They run when the model is built. The runtime executes the compiled rows and registers.

## From tokens to edges

A 13-slot register window holds 16-bit token IDs. A one-hot counter tracks the number of content tokens in the current clause. A conjunction of word matches, a boundary and a length test activates a grammatical production. A prefix inhibition circuit chooses the first active production, so the endpoint projections stay one-hot. Competing readings can still choose an unintended interpretation.

Many grammatical variants share one relation. Inverse comparison words swap the endpoints before storage. A selected pair, an absolute extreme, a yes-or-no comparison and a neighbor lookup can therefore use the same stored edges. A missing subject in a coordinated clause can reuse an earlier subject. Separate 16-bit registers retain the topic, actor, salient object and place across turns. For example, a transfer can change the actor to its recipient while the object remains available to a subsequent pronoun.

## State changes

The newest row is first. A new explicit owner or location supersedes the old endpoint of the same entity. A superseded row loses its live relation bits and can retain a history bit for location, owner or color. Queries for an earlier state select the first eligible prior row. A named time anchor restricts eligibility to rows older than its most recent occurrence. Queries for the initial state reverse the projection order. Explicit transfers can store their source in an auxiliary field shared with logical conjunctions. A release without a destination captures the carrier's current direct location if one is recorded. Subsequent movement of the carrier then leaves the released object behind.

Historical projections use explicitly represented events, with no complete simulation of the world at each step. Eviction from the finite bank removes old evidence. Multiple events in the same clause can be lost.

## Inference and readout

The graph computes admissible edge pairs once after the input. For unary implication and ordering, a row becomes reachable when its source equals the query key or when a previously reached positive row ends at that source. An additional gate checks the second premise for a conjunction. After d propagation steps this covers paths of up to d edges in the active unary subgraph, provided the facts were parsed and retained. A second set of activations propagates from the other query endpoint. An exclusion can therefore reject two categories even through intermediate types. Negative edges never pass reachability onward.

For a positive proof or a route, the first wave reaching an edge stores its eligible predecessors. Each backtracking step shortens the distance by one. Unsupported or truncated proofs are withheld. Absolute extrema require a unique source or sink name and edge coverage. Cycles and disconnected inputs can leave a comparison unresolved. A direct neighbor lookup returns the most recent qualifying edge, which can be ambiguous when several neighbors exist.

Family facts retain direction and narrower types when given. A parent row runs from parent to child. A query selects a direction and relation at each of two content-addressed projections. Shared parent evidence can also identify a sibling. The system favors recent compatible rows and does not enumerate all family members.

The final question registers persist through the preparation phase. The execution scheduler can skip the graph computation when no query bit is active. Graph state updates still run as the input is read.

## Development checks

Run the following from the project root with the native turn library present.

```powershell
py -3 -m dialogue_v4.dev_graph
py -3 -m dialogue_v4.dev_graph_frames
```

The isolated 48-row network passed 27 legacy and 84 new development checks. These include silent fact updates. The new suite also supplied 64 answer-bearing turns to a development build of the integrated small model, all correct under case-insensitive exact matching. The cases exercise intended grammar and are separate from held-out evaluation. A single-token name, an explicit verb and punctuation between unrelated facts remain advisable. Results do not establish unrestricted pronoun resolution, ordinary language fluency or reliable answers for arbitrary paraphrases.

