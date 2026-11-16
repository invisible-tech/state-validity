# State specification: Relay Ledger (synthetic example)

Synthetic: written for the template, for a task that is not in the study. This is the filled-in form of the "State specification" section of `../../TASK_SPECIFICATION.md`, with the fields the paper says a state specification records: the reference's representation, its intended transitions, its compression rules with their justification, and candidate insufficient abstractions. A state specification describes the reference solution; it does not prove the reference correct.

| Field | Entry |
|---|---|
| Task contract | Maximize the total value of a subsequence in which every chosen colour differs from the two chosen colours before it (`statement.md`) |
| Representation φ(h) of a history h | (second-last chosen colour, last chosen colour), with 0 for "no entry yet" |
| Why φ is future-sufficient | Whether the next entry is permitted depends only on its colour and the last two chosen colours; the value it adds does not depend on the history. Two histories with the same pair therefore permit the same continuations and gain the same value from each (the merging condition of the paper's state-validity criteria) |
| State kind | retained history: φ carries the identity of more than one past choice |
| Intended transition T(φ(h), e) | For entry e = (v, c) with c different from both colours of the pair (p2, p1): the pair becomes (p1, c) and the value grows by v; otherwise e is skipped and the pair is unchanged |
| Invariant every transition must preserve | The two colours of the pair differ from each other (when both are set), and the pair equals the last two colours of some permitted history |
| Compression rules and their justification | Keep the best value per pair (justified by the future-sufficiency above). No other compression: at most ten distinct pairs are reachable (the empty pair, three pairs with one colour, six ordered pairs of distinct colours; (3 + 1)^2 = 16 is the crude bound), so the frontier is bounded without any cap |
| What a correct solution must retain | Every pair that some permitted history ends in, with its best value, whatever its rank by current value |
| What may safely be discarded | Of two histories with the same pair, the one with the smaller value |
| A plausible shortcut that fails | Keep only the K highest-valued histories after each entry (a retention cap; the paper's pruning criterion): exact while at most K pairs compete, incorrect once a low-valued pair is the only one that can take a later run of high-valued entries. `../../programs/capped-example/` is this shortcut with K = 2 |
| A second plausible shortcut that fails | Keep only the last colour (an insufficient representation, a collision in the paper's terms): the histories ending (1, 2) and (3, 2) are merged although colour 1 is permitted next for one and not the other. Not built as an example |
| Witness family for the shortcut | Decoys that build several competing pairs with distinct values, then a run of high-valued entries whose colour order only the lowest-valued pair can take in full. `../../programs/capped-example/witness.in` is the member with six decoys of value 50 and six finale entries of value 100 |
| Resource argument for the exact algorithm | O(N · 16) time and O(16) memory within the stated limits, since at most 16 pairs exist |
| Exhaustive oracle and its domain | `oracle.py`: every subsequence, N <= 16 |
| Reference-quality gate | `gate.py`: reference against the oracle on seeded small instances, and the reference's runtime at the stated maximum N |
