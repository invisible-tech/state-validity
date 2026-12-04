# merged-example: Pass Ledger (synthetic template example)

Synthetic: this task, program, witness and every value on this card were written for the template. None of them comes from the study. The card has the fields of the cards in `package/programs/<run>/card.md`.

| Field | Value |
|---|---|
| Status | template example of an incorrect program with a specific state defect; not a confirmed case of the study |
| Task | Pass Ledger (synthetic); statement: tasks/pass-ledger/statement.md; state specification: tasks/pass-ledger/state_specification.md |
| Route | none: written by hand for the template |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Collision: the frontier is keyed by the last chosen colour alone, so the history that has used its pass and the history that has not share one program state; the program keeps the higher-valued one and discards the other, although only the discarded one can take a later repeat |
| How found | constructed from the state specification: a prefix that leaves, for one last colour, a higher-valued history with the pass used and a lower-valued one with the pass available, then two high-valued entries of the other colour |
| Witnesses | witness.in (6 entries: values 4, 4, 2, 3 in colours 1, 1, 2, 1, then 100, 100 in colour 1) |
| Comparison value (expected.txt) | witness.in: 206; basis: exhaustive oracle (every subsequence; N <= 16) |
| Program output (output.txt) | witness.in: 110 |
| Edit | key on (last colour, pass used) (localizing: the representation gains the missing distinction; four lines): edit.diff, edited.py; edited output witness.in: 206 |
| Plan | none: the basis is not a plan |
| Caveat | The edit restores the exhaustive value on this witness only; it does not establish that the edited program is correct on other inputs |
| Note | At entry 2 the history worth 4 (entry 1, pass available) and the history worth 8 (entries 1 and 2, pass used) share the program state "last colour 1"; the program keeps the one worth 8. So after entry 3 its only history ending in colour 2 is worth 10 (entries 1, 2 with the pass, then 3), and the history worth 6 (entries 1 and 3) that has not used its pass is not held. The two 100-value entries of colour 1 can both be taken only with the pass available: 6 + 200 = 206. From the retained history the program takes one of them: 110 |
| Acceptance | none: the example was never submitted to a verifier; tasks/pass-ledger/make_hidden_tests.py reports, per test, the number of adjacent same-colour pairs, the reach quantity for the pass flag |
| Run record | none |
| Same bytes elsewhere in the template | witness.in = controls/pass-reference/witness.in |
| Check | `python3 -B run_checks.py merged-example` |

Scope: the edit changes only the identified representation and restores the independently established value on the witness. No edit establishes global correctness.
