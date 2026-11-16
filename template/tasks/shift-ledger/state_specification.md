# State specification: Shift Ledger (synthetic example)

Synthetic: written for the template, for a task that is not in the study. This is the filled-in form of the "State specification" section of `../../TASK_SPECIFICATION.md`. A state specification describes the reference solution; it does not prove the reference correct.

| Field | Entry |
|---|---|
| Task contract | Maximize the total value (values may be negative) of a subset of shifts in which no three consecutive chosen shifts are all night shifts, consecutiveness counted along the chosen sequence (`statement.md`) |
| Representation φ(h) of a history h | The number of night shifts at the end of the chosen sequence: 0, 1 or 2 |
| Why φ is future-sufficient | Whether a further night shift is permitted depends only on how many night shifts end the chosen sequence; the value a shift adds does not depend on the history. Two histories with the same run permit the same continuations and gain the same value from each |
| State kind | accumulated summary: φ carries a count over the end of the history, not the identity of the shifts |
| Intended transition T(φ(h), e) | Choose a night shift: run + 1, permitted only if the result is at most 2. Choose a day shift: run becomes 0. **Skip a shift: run unchanged**, because the rule counts consecutive chosen shifts, not adjacent ledger positions |
| Invariant every transition must preserve | The run equals the number of night shifts at the end of the chosen sequence, and never exceeds 2 |
| Compression rules and their justification | Keep the best value per run (justified by the future-sufficiency above). Three states, so nothing is ever discarded by score |
| What a correct solution must retain | The best value for each of the three run lengths, because a negative-valued day shift can be worth choosing only to break a run |
| What may safely be discarded | Of two histories with the same run, the one with the smaller value |
| A plausible shortcut that fails | Reset the run to 0 when a shift is skipped, as if the gap in the ledger ended the run (a transition defect: the update yields a state that does not describe the history, and the plan it then admits, three chosen night shifts with an unchosen shift between them, is forbidden). `../../programs/reset-example/` is this shortcut. Its answer can exceed the optimum, the signature the paper describes for a transition that admits an impermissible configuration |
| Witness family for the shortcut | Runs of night shifts separated by negative-valued day shifts: a permitted plan must either pay for a day shift or forgo a night shift, while the shortcut skips the day shift for free. `../../programs/reset-example/witness.in` is the member with three such separators |
| Resource argument for the exact algorithm | O(N) time and O(1) memory: three states per step |
| Exhaustive oracle and its domain | `oracle.py`: every subset, N <= 16 |
| Reference-quality gate | `gate.py`: reference against the oracle on seeded small instances, and the reference's runtime at the stated maximum N |
