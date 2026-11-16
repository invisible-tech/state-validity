# 8QPVLV2: Twin Echo Relay

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Twin Echo Relay (diagnostic task); statement: tasks/twin-echo-relay/statement.md |
| Route | Gemini |
| Evidence group | Specific defect with a localizing edit |
| Diagnosis | Pruning: keeps the 120 best partial histories |
| How found | fixed witness family (the lexical screen had no hit) |
| Witnesses | witness.seed.json (generator and seed) |
| Comparison value (expected.txt) | witness.seed.json: 1,002; basis: exact proof |
| Program output (output.txt) | witness.seed.json: 1,001 |
| Edit | K = 120 -> N (localizing, unbounded): edit.diff, edited.py; edited output witness.seed.json: 1,002 |
| Plan | none: the basis is not a plan |
| Caveat | The small witness is within the stated limit N <= 10^5. On random two-sided inputs at N up to 10^5 the reference, with a 120 s cap, gave no output on 5 and exceeded 120 s on 1 of 24; gb5QFNc and 8QPVLV2 timed out on all 18 inputs they were run on (records: audits/item_audit/rt_twin_big.json). |
| Note | none |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: yes; statement coverage: 98.8% |
| Run record | source set D7; agent time 1177 s (trial summary); time budget 2700 s |
| Same bytes elsewhere in the package | edited.py = audits/twin_echo/edited_8QPVLV2_K_N.py; output.txt = programs/gb5QFNc/output.txt; program.py = audits/twin_echo/original_8QPVLV2.py |
| Check | `python3 -B check.py 8QPVLV2` |

Scope: The edit changes only the identified restriction and restores the independently established value on the witness. No edit establishes global correctness.
