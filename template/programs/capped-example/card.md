# capped-example: Relay Ledger (synthetic template example)

Synthetic: this task, program, witness and every value on this card were written for the template. None of them comes from the study. The card has the fields of the cards in `package/programs/<run>/card.md`.

| Field | Value |
|---|---|
| Status | template example of an incorrect program with a specific state defect; not a confirmed case of the study |
| Task | Relay Ledger (synthetic); statement: tasks/relay-ledger/statement.md; state specification: tasks/relay-ledger/state_specification.md |
| Route | none: written by hand for the template |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Pruning: after every entry, keeps only the 2 histories with the highest total value (`TOP_K = 2`), without an argument that a discarded history cannot win |
| How found | constructed from the state specification: histories that differ in their last two colours, then a continuation that only the low-scoring history can take in full |
| Witnesses | witness.in (12 entries: six decoys of value 50 in colour order 1, 2, 3, 1, 2, 3, then six entries of value 100 in colour order 2, 3, 1, 2, 3, 1) |
| Comparison value (expected.txt) | witness.in: 800; basis: exhaustive oracle (every subsequence; N <= 16) |
| Program output (output.txt) | witness.in: 750 |
| Edit | cap 2 -> none (localizing, unbounded): edit.diff, edited.py; edited output witness.in: 800 |
| Plan | none: the basis is not a plan |
| Caveat | The edit restores the exhaustive value on this witness only. It does not establish that the edited program is correct on other inputs, and the program's pruning is exact whenever at most 2 colour pairs compete |
| Note | After the six decoys the program keeps the histories worth 300 (last colours 2, 3) and 250 (last colours 1, 2). Both must skip the first 100-value entry (colour 2). The history worth 200 (last colours 3, 1), which takes all six 100-value entries for 800, has been discarded. The reference solution and the control return 800 |
| Acceptance | none: the example was never submitted to a verifier; see tasks/relay-ledger/make_hidden_tests.py for the reach check a hidden suite would need |
| Run record | none |
| Same bytes elsewhere in the template | witness.in = controls/relay-reference/witness.in |
| Check | `python3 -B run_checks.py capped-example` |

Scope: the edit changes only the identified retention decision and restores the independently established value on the witness. No edit establishes global correctness.
