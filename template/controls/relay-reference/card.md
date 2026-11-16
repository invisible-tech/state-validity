# relay-reference: Relay Ledger (control, synthetic template example)

Synthetic: this task, program, witness and every value on this card were written for the template. None of them comes from the study. The card has the fields of the cards in `package/controls/<run>/card.md`.

| Field | Value |
|---|---|
| Status | control: a program that returns the comparison value on the witness that falsifies `capped-example`; not a claim that the program is correct on other inputs |
| Task | Relay Ledger (synthetic) |
| Route | none: this is the task's reference solution (tasks/relay-ledger/reference.py), used here as the control |
| Statement it supports | Returns the exhaustive value 800 on the witness on which `capped-example` returns 750, so the witness is a valid input on which an exact program is feasible |
| Witnesses | 1 instance: witness.in |
| Exact value (expected.txt) and program output (output.txt) | equal on the witness: witness.in: 800 |
| Edit | none: the program is not falsified |
| Same bytes elsewhere in the template | program.py = tasks/relay-ledger/reference.py; witness.in = programs/capped-example/witness.in |
| Check | `python3 -B run_checks.py relay-reference` |

Scope: the program agrees with the exhaustive value on this instance only; no claim about other inputs.
