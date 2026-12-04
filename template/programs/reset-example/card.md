# reset-example: Shift Ledger (synthetic template example)

Synthetic: this task, program, witness and every value on this card were written for the template. None of them comes from the study. The card has the fields of the cards in `package/programs/<run>/card.md`.

| Field | Value |
|---|---|
| Status | template example of an incorrect program with a specific state defect; not a confirmed case of the study |
| Task | Shift Ledger (synthetic); statement: tasks/shift-ledger/statement.md; state specification: tasks/shift-ledger/state_specification.md |
| Route | none: written by hand for the template |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Transition: when a shift is skipped, the program resets the run of chosen night shifts to 0, so its state no longer describes the history, and it admits plans with three chosen night shifts in a row separated by unchosen shifts, which the rules forbid |
| How found | constructed from the state specification: runs of night shifts separated by negative-valued day shifts, where a permitted plan must pay for a separator or forgo a night shift |
| Witnesses | witness.in (9 shifts: six night shifts of value 10 in runs of 2, 2, 1 and 1, separated by three day shifts of value -5) |
| Comparison value (expected.txt) | witness.in: 50; basis: exhaustive oracle (every subset; N <= 16) |
| Program output (output.txt) | witness.in: 60 (above the optimum: the plan it scores is not permitted) |
| Edit | skip keeps the run (localizing: one assignment in the skip transition): edit.diff, edited.py; edited output witness.in: 50 |
| Plan | none: the basis is not a plan |
| Caveat | The edit restores the exhaustive value on this witness only; it does not establish that the edited program is correct on other inputs. An answer above the optimum is itself evidence that the program's plan is impermissible, which an exhaustive oracle confirms but a reference-only comparison would merely report as a disagreement |
| Note | The six night shifts total 60, which no permitted plan reaches: the best permitted plan takes the six night shifts and two of the three separators (60 - 10 = 50), or forgoes night shifts instead. The program skips every separator for free and counts all six |
| Acceptance | none: the example was never submitted to a verifier; tasks/shift-ledger/make_hidden_tests.py reports, per test, the number of sites where the defective skip can matter |
| Run record | none |
| Same bytes elsewhere in the template | witness.in = controls/shift-reference/witness.in |
| Check | `python3 -B run_checks.py reset-example` |

Scope: the edit changes only the identified transition and restores the independently established value on the witness. No edit establishes global correctness.
