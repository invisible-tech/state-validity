# State specification: Pass Ledger (synthetic example)

Synthetic: written for the template, for a task that is not in the study. This is the filled-in form of the "State specification" section of `../../TASK_SPECIFICATION.md`. A state specification describes the reference solution; it does not prove the reference correct.

| Field | Entry |
|---|---|
| Task contract | Maximize the total value of a subsequence in which consecutive chosen colours differ, except for at most one repeat (the pass) (`statement.md`) |
| Representation φ(h) of a history h | (last chosen colour, pass used), with colour 0 for "no entry yet" |
| Why φ is future-sufficient | Whether the next entry is permitted depends on its colour, the last chosen colour and whether the pass is still available; the value it adds does not depend on the history. Two histories with the same pair permit the same continuations and gain the same value from each |
| State kind | mode state: the pass flag is a discrete phase that decides which next moves are permitted (the last colour is a single past choice, so not retained history, which the paper defines as the identity of more than one past choice) |
| Intended transition T(φ(h), e) | Entry e = (v, c): if c differs from the last colour, the state becomes (c, used) and the value grows by v; if c equals the last colour and the pass is unused, the state becomes (c, true) and the value grows by v; otherwise e may only be skipped |
| Invariant every transition must preserve | The flag is true exactly when the history contains one repeat, and no history contains two |
| Compression rules and their justification | Keep the best value per pair (justified by the future-sufficiency above). At most six states (five reachable: colour 0 only with the pass unused), so nothing is ever discarded by score |
| What a correct solution must retain | For each last colour, both the best history that has used its pass and the best that has not, because a lower-valued history with the pass available can be the only one able to take a later repeat |
| What may safely be discarded | Of two histories with the same pair, the one with the smaller value |
| A plausible shortcut that fails | Key the frontier by the last colour alone and keep, per colour, the single best history with its own pass flag: a collision in the paper's terms, since two histories that differ in whether the pass is available share one program state. The retained history's flag keeps every plan permitted, so the answer can only fall below the optimum. `../../programs/merged-example/` is this shortcut |
| Witness family for the shortcut | A prefix that produces, for one last colour, a higher-valued history that has used the pass and a lower-valued one that has not, then a run of two high-valued entries of the other colour, which only a history with the pass available can take in full. `../../programs/merged-example/witness.in` is the member with values 4, 4, 2, 3 and then 100, 100 |
| Resource argument for the exact algorithm | O(N) time and O(1) memory: at most six states per step |
| Exhaustive oracle and its domain | `oracle.py`: every subsequence, N <= 16 |
| Reference-quality gate | `gate.py`: reference against the oracle on seeded small instances, and the reference's runtime at the stated maximum N |
