# ZuFaWR3: Survey Line

Generated from the evidence table and the package recipe; every value below is read from a file of this package.

| Field | Value |
|---|---|
| Status | confirmed program |
| Task | Survey Line (diagnostic task); statement: tasks/survey-line-reconstruction/statement.md |
| Route | Fable |
| Evidence group | Unlocalized; no intervention |
| Diagnosis | Mechanism unassigned: verified permitted plans beat its output; no merged pair, omitted history, or transition exhibited |
| How found | random testing at the stated limit (the protocol) |
| Witnesses | witness.seed.json (generator and seed; k103, k112, k23, k49, k71, k78) |
| Comparison value (expected.txt) | k103: 35; k112: 27,322,179; k23: 3,107; k49: 296; k71: 1,553; k78: 24,513,909; basis: constructed plan verified |
| Program output (output.txt) | k103: 34; k112: 27,237,835; k23: 3,084; k49: 295; k71: 1,545; k78: 24,486,624 |
| Edit | none: no responsible representation or transition was identified, so no edit was tested |
| Plan | plan_k23.json, plan_k49.json, plan_k71.json, plan_k78.json, plan_k103.json, plan_k112.json: the constructed plan of each witness, written by audits/protocol/reprove_constructor.py --run ZuFaWR3 --plans; check.py constructs each plan again, requires it to equal its file and re-scores it with the forward simulator |
| Caveat | none |
| Note | Disagreed on 6 of 150 random instances at the stated limit; each is settled by a verified permitted plan that beats the output. |
| Acceptance | archived reward 1.0; hidden-suite replay 15 of 15; restriction executed on the hidden suite: none (no size-triggered restriction) |
| Run record | source set F4; agent time 2700 s (run record); time budget 2700 s |
| Same bytes elsewhere in the package | program.py = audits/fable/survey_line/programs/Fable_ZuFaWR3_final.py |
| Check | `python3 -B check.py ZuFaWR3` |

Scope: Verified permitted plans beat the output. No merged pair, omitted history or transition has been exhibited.
