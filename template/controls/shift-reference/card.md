# shift-reference: Shift Ledger (control, synthetic template example)

Synthetic: this task, program, witness and every value on this card were written for the template. None of them comes from the study. The card has the fields of the cards in `package/controls/<run>/card.md`.

| Field | Value |
|---|---|
| Status | control: a program that returns the comparison value on the witness that falsifies `reset-example`; not a claim that the program is correct on other inputs |
| Task | Shift Ledger (synthetic) |
| Route | none: this is the task's reference solution (tasks/shift-ledger/reference.py), used here as the control |
| Statement it supports | Returns the exhaustive value 50 on the witness on which `reset-example` returns 60, so an exact program that respects the skip transition is feasible on this input |
| Witnesses | 1 instance: witness.in |
| Exact value (expected.txt) and program output (output.txt) | equal on the witness: witness.in: 50 |
| Edit | none: the program is not falsified |
| Same bytes elsewhere in the template | program.py = tasks/shift-ledger/reference.py; witness.in = programs/reset-example/witness.in |
| Check | `python3 -B run_checks.py shift-reference` |

Scope: the program agrees with the exhaustive value on this instance only; no claim about other inputs.
