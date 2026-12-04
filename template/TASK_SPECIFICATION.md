# Task specification: fill-in skeleton

> Template derived from the paper's recipe. Untested prospectively. Not a validated design method. See `README.md` in this folder for what the paper does and does not support.

Copy this file next to a new task and fill every field before any program is generated. The sections follow the parts of the paper's procedure: the state specification held for each diagnostic task, the reference-quality gate, the four checks of the uniform protocol, the design principles for state-aware verification, and the four-step proposed procedure with its diagnosis report.

The worked examples do not fill this file as one document; each section's content is in the example's own files. For Relay Ledger (the other two examples have the same files under their own names):

| Section | Where the example fills it |
|---|---|
| 1. Statement and contract | `tasks/relay-ledger/statement.md` |
| 2. State specification | `tasks/relay-ledger/state_specification.md` |
| 3. Reference solution and gate | `tasks/relay-ledger/reference.py`, `oracle.py`, `gate.py` |
| 4. Hidden tests | `tasks/relay-ledger/make_hidden_tests.py` (writes the tests and prints the reach quantity) |
| 5. Witness families | the "How found", "Witnesses" and "Comparison value" rows of `programs/capped-example/card.md`, and its `witness.in` and `expected.txt` (one member; the examples run no random testing of the programs) |
| 6. Controls | `controls/relay-reference/` |
| 7. Checks that apply | `python3 -B run_checks.py all` (or one folder name) for the kit, and `python3 -B tasks/relay-ledger/gate.py`; no example was replayed against a verifier |
| 8. Diagnosis report | `programs/capped-example/card.md`, `edit.diff`, `edited.py` |

Terminology, fixed: a *witness* is a valid input on which a program is shown *incorrect*; its *comparison value* is the independently established value on it, either the exact answer (by proof or exhaustive oracle) or the value of a verified permitted plan that beats the program's output; the *hidden tests* are the verifier's held-out suite; the *reference solution* is the task author's solution that supplies expected outputs; a *permitted* move or plan is one the task rules allow; *task authors* are the people who wrote the task and its reference.

## 1. Statement and contract

Settle the statement before the run: an ambiguous statement can make verifier acceptance depend on an unstated interpretation rather than on program correctness.

| Field | Entry |
|---|---|
| Task name | |
| Objective (exact answer required; maximize or minimize what) | |
| Input format, line by line | |
| Output format | |
| Stated input limits (sizes, value ranges, structural constraints), every one with its line in the statement | |
| Time limit per test and memory limit, as the agent will read them | |
| Sample cases (three, inline, with the expected output of each reproduced by the oracle below) | |
| Ambiguities found and how each was reconciled (statement, input format and samples agree) | |
| Who wrote the statement and when, relative to the agent runs | |

## 2. State specification

Derived from the reference solution; it describes the reference, it does not prove it correct. Fill it so that a new task can be classified by reading it.

| Field | Entry |
|---|---|
| Representation φ(h) the reference keeps for a history h | |
| Why φ is future-sufficient: two histories with the same φ permit the same continuations and gain the same value from each | |
| State kind (one of the paper's six descriptive categories: retained history, parked future, deferred effect with identity, justified compression, accumulated summary, mode state) | |
| Intended transition T(φ(h), e) for each kind of event e, and the events the rules forbid | |
| Invariant every transition must preserve | |
| Compression rules and the argument that justifies each (what may be merged, what may be pruned, and why the optimum survives) | |
| What a correct solution must retain, whatever its rank by current value | |
| What may safely be discarded | |
| A plausible shortcut that fails, named by the paper's criterion it violates: an insufficient representation (collision or omitted history), an impermissible or wrong transition, or a pruning that worsens the best attainable value | |
| Resource argument: the exact algorithm's time and memory within the stated limits | |

## 3. Reference solution and the reference-quality gate

| Field | Entry |
|---|---|
| Reference solution: file, language, author, written before the agent runs | |
| Independent small-domain oracle (exhaustive or brute force, written from the statement) and its domain | |
| Seeded instances: generator, fixed seed, count, generated without reference to any program | |
| Agreement of reference and oracle on the seeded instances (x of y) | |
| Reference runtime at the stated maximum size, against the limit | |
| Gate outcome: passes, fails on the limit, or fails on correctness; what was repaired | |

Passing the gate is not a proof of correctness over the input domain. A reference that fails the gate cannot adjudicate; it can still be used for discovery if every disagreement is adjudicated independently (section 5).

## 4. Hidden tests

| Field | Entry |
|---|---|
| Number of hidden tests, time limit per test, how expected outputs were produced (reference after the gate) | |
| Every hidden input checked against the stated limits (none exceeds them) | |
| Reach: for each plausible shortcut of section 2, the quantity on which it binds (frontier size, number of competing histories, input size, depth) and the largest value the suite reaches | |
| Boundary tests added where the suite did not reach a shortcut's regime | |
| Held out: for a synthetic example the generator and seed may be public, so readers can reproduce the tests; for genuine held-out evaluation, keep the test inputs, and any generator, seed or other detail from which they could be reconstructed, out of reach of the evaluated agent | |

## 5. Witness families

Construct from the state specification, before any generated program is inspected: histories that differ in a way the future can exploit, then a continuation that makes that difference decisive. For transitions, test directly whether each update preserves the invariant.

| Field | Entry |
|---|---|
| Shortcut targeted (from section 2) | |
| Construction template: the histories that must be distinguished or retained, and the continuation that makes the lost one necessary for the optimum | |
| Members held for development and members held for test, separated by construction template, not by random seed | |
| Comparison value on each member and its basis: proof, exhaustive oracle, or a permitted plan checked by a simulator written from the statement | |
| Validity of each member against the stated limits (and, where the statement states none, the operational feasibility standard used) | |
| Random testing: generator, fixed budget decided in advance and sized by pilot runs against known defect families, the reference used for comparison, and the stopping rule | |

## 6. Controls

| Field | Entry |
|---|---|
| Programs with known-correct behaviour on the evaluated domain (the reference after the gate; an independent exact implementation) | |
| Each control's output on each witness member, equal to the comparison value | |
| Denominators to report separately: tasks, programs, accepted programs | |

## 7. Checks that apply (the uniform protocol)

Apply the same checks to every program on the task, program-independent inputs first. A program is *not falsified* when no completed check finds a disagreement; this is an operational label, not a proof of correctness. Report programs that fail to finish within the limit separately from those that return incorrect outputs.

| Check | Inputs | Record |
|---|---|---|
| Replay the hidden tests under the per-test limit | hidden tests | passed / total; time per test |
| Seeded small instances (reference checked against the oracle on these) | section 3 | agree / total |
| Random testing against the reference within the stated limits, fixed budget, stopping rule | section 5 | disagreements, timeouts, errors |
| Fixed witness families, including any constructed after inspecting programs (say which) | section 5 | output and comparison value per member |
| Independent adjudication of every disagreement: proof, oracle, or verified permitted plan | section 5 | value and basis |
| Package kit, checked by `run_checks.py` (program, witnesses, `expected.txt`, `output.txt`, edit, card) | this folder | REPRODUCED / MISMATCH |

## 8. Diagnosis report, one per program shown incorrect

Keep acceptance, incorrectness, mechanism specificity and intervention as separate statements; do not collapse them into one score.

| Field | Entry |
|---|---|
| Task contract and the program's state obligation (from section 2) | |
| Acceptance: verifier outcome, hidden tests passed, whether the implicated branch executed on the hidden tests | |
| Witness, its validity, its comparison value and the basis of that value | |
| Program output on the witness | |
| Mechanism: specific (a named retention or transition decision, a merged pair with distinct futures, or an omitted history with no representable alternative), fallback-level (the failure is placed in an approximate fallback without identifying what fails inside it), a fallback-regime association (the witness only activates a fallback, with no intervention), or unlocalized | |
| Intervention: a localizing edit (changes only the implicated decision), a strategy switch, or none, with the edited output on the witness | |
| What the edit does not establish: global correctness | |
| Reliability and coverage of the checks that found and adjudicated the case | |
