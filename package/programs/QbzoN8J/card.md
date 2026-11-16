# QbzoN8J: Twin Archive Audit

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Twin Archive Audit (diagnostic task); statement: tasks/twin-archive-audit/statement.md |
| Route | Opus |
| Evidence group | Specific defect exhibited, no edit |
| Diagnosis | Collision: parked and idle histories share the same program representation |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 16; basis: exhaustive oracle |
| Program output (output.txt) | witness.in: 17 |
| Edit | none: no intervention was tested |
| Plan | none: the basis is not a plan |
| Caveat | none |
| Note | Minimization task. Constructed plans also beat the program's output on 54 random instances at n in [8, 22] (audits/protocol/reprove_constructor.py). |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: none (no size-triggered restriction); statement coverage: 89.3% |
| Run record | source set D7; agent time 2700 s (run record); time budget 2700 s |
| Same bytes elsewhere in the package | program.py = audits/fable/twin_archive/programs/Opus_QbzoN8J_final.py; witness.in = audits/fable/twin_archive/witnesses/parked_future_n6.in, controls/Ktase4X/witness.in, controls/g244pCz/witness.in |
| Check | `python3 -B check.py QbzoN8J` |

Scope: The defect is exhibited on the witness. No edit was tested.
