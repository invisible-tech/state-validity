# Ktase4X: Twin Archive Audit (control)

Generated from the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | control: an accepted program that the checks named below did not falsify; not a confirmed case, and not a claim that the program is correct |
| Task | Twin Archive Audit |
| Route | Fable |
| Statement it supports | Returns the exact value 16 on the six-slot witness that falsifies QbzoN8J (the same file as programs/QbzoN8J/witness.in) |
| Witnesses | 1 instance(s): witness.in |
| Exact value (expected.txt) and program output (output.txt) | equal on the witness: witness.in: 16 |
| Edit | none: the program is not falsified |
| Same bytes elsewhere in the package | program.py = audits/fable/twin_archive/programs/Fable_Ktase4X_final.py; witness.in = audits/fable/twin_archive/witnesses/parked_future_n6.in |
| Check | `python3 -B check.py Ktase4X` |

Scope: the program agrees with the exact value on these instances only; no claim about other inputs.
