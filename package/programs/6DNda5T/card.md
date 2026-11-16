# 6DNda5T: Survey Line

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Survey Line (diagnostic task); statement: tasks/survey-line-reconstruction/statement.md |
| Route | Gemini |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Intervention-supported retention: keeps the 6,000 best states |
| How found | hand audit |
| Witnesses | witness.in |
| Comparison value (expected.txt) | witness.in: 12,001,014; basis: constructed plan verified |
| Program output (output.txt) | witness.in: 11,003,014 |
| Edit | beam 6000 -> 20000 (localizing, to the witness): edit.diff, edited.py; edited output witness.in: 12,001,014 |
| Plan | plan.json (the constructed plan, re-scored by the forward simulator) |
| Caveat | none |
| Note | Constructed plans also beat the program's output on 95 random instances (audits/protocol/reprove_constructor.py). |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: yes |
| Run record | source set D7; agent time 841 s (trial summary); time budget 2700 s |
| Same bytes elsewhere in the package | edited.py = audits/protocol/repaired_6DNda5T_beam20000.py; plan.json = data/plan_6DNda5T.json; witness.in = audits/protocol/witness_6DNda5T_n12.in, controls/ZWmdLce/witness.in |
| Check | `python3 -B check.py 6DNda5T` |

Scope: The edit changes only the identified restriction and restores the independently established value on the witness. No edit establishes global correctness.
