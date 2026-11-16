# pezGpUP: Survey Line Reconstruction (control)

Generated from the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | control: an accepted program that the checks named below did not falsify; not a confirmed case, and not a claim that the program is correct |
| Task | Survey Line Reconstruction |
| Route | Fable |
| Statement it supports | Returns the exact value 10 on the four-round witness that falsifies anngWGr (the same file as programs/anngWGr/witness.in), and the exhaustive replay at n = 3 (audits/fable/survey_line/replay.py) finds it correct on all 729 instances |
| Witnesses | 1 instance(s): witness.in |
| Exact value (expected.txt) and program output (output.txt) | equal on the witness: witness.in: 10 |
| Edit | none: the program is not falsified |
| Same bytes elsewhere in the package | program.py = audits/fable/survey_line/programs/Fable_pezGpUP_final.py |
| Check | `python3 -B check.py pezGpUP` |

Scope: the program agrees with the exact value on these instances only; no claim about other inputs.
