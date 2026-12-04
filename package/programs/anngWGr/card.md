# anngWGr: Survey Line

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Survey Line (diagnostic task); statement: tasks/survey-line-reconstruction/statement.md |
| Route | Sol |
| Evidence group | Specific defect exhibited, no edit |
| Diagnosis | Omitted history: only block-structured histories represented; the optimal history has no state |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 10; basis: exhaustive oracle |
| Program output (output.txt) | witness.in: 9 |
| Edit | none: no intervention was tested |
| Plan | none: the basis is not a plan |
| Caveat | none |
| Note | The four-round witness of the original Survey Line audit, copied unchanged. A constructed plan also beats the program's output on 1 of 800 random instances (audits/protocol/reprove_constructor.py). |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: none (no size-triggered restriction); statement coverage: 97.0% |
| Run record | source set D7; agent time 1045 s (trial summary); time budget 2700 s |
| Same bytes elsewhere in the package | witness.in = controls/pezGpUP/witness.in |
| Check | `python3 -B check.py anngWGr` |

Scope: The defect is exhibited on the witness. No edit was tested.
