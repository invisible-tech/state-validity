#!/usr/bin/env python3
"""Reference-independent re-run of the plan-constructor proofs (the paper's constructed-plan results).

For every recorded disagreement on the shared game (Twin Archive Audit QbzoN8J: 54 cases; Survey Line anngWGr: 1 and
6DNda5T: 95; Survey Line ZuFaWR3: 6), this script
  1. regenerates the random instance from the recorded seed with the generator in random_large_n.py, and checks that
     the regenerated instance has the recorded size parameters (meta);
  2. runs the submitted program (../../programs/<run>/program.py) on it and checks its answer equals the recorded program answer;
  3. compiles the beam-search plan constructor (archive_feasible.cpp; archive_feasible_small.cpp for the compact
     retry), asks it for a concrete plan, and re-scores that plan with the forward simulator written from the task
     rules (verify_plan.py);
  4. counts the case as PROVED when the constructor value equals the forward-simulated value and that value is
     strictly better than the program's answer (lower penalty for Twin Archive, higher score for Survey Line).
No task reference, hidden suite or recorded reference answer is read: a program that returns a worse value than a
legal plan achieves is not optimal, whatever the reference says. Needs Python 3.9+ and a C++17 compiler (g++).
Beam widths are tried in order 40,000, 400,000, 1,000,000, then the compact-value variant at 3,000,000 (Survey Line).

Usage: python3 -B reprove_constructor.py [--jobs N] [--out FILE] [--limit K] [--run RUN] [--plans DIR | --compare-plans DIR]
(--run RUN keeps only the cases of one program, for example --run ZuFaWR3: its 6 cases; --plans DIR writes the plan that
proved each case to DIR/plan_k<k>.json; --compare-plans DIR also requires each constructed plan to equal the one in
DIR/plan_k<k>.json, a path relative to the package root or absolute)
Exit status 0 only if every case is proved (and, with --compare-plans, every plan equals its file).
"""
import importlib.util, json, os, random, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True   # importing verify_plan.py must not write __pycache__ into the package
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROG = {run: f"programs/{run}/program.py" for run in ("QbzoN8J", "anngWGr", "6DNda5T", "ZuFaWR3")}
WIDTHS = ["40000", "400000", "1000000"]
M = 10 ** 6
BIN = None  # set in each worker
LAST = {}   # the plan of the latest constructor call in this worker
PLAN_FORMAT = ("the constructor's plan, as verify_plan.py re-scores it: one entry per round t = 0..n-1, null (no operation) or "
               "[b, j, e] (bank b, adjacent slots j and j+1, e = 0 erases the block at j, e = 1 the one at j+1); for Survey Line "
               "it is the plan of the time-reversed game, which verify_plan.survey converts to a start arrangement and forward operations")


def gen_namespace(src_path, seed):
    src = open(src_path).read()
    ns = {"rng": random.Random(seed), "os": os, "random": random}
    exec(src[src.index("def gen_twin_echo"):src.index("def ref_bin")], ns)
    return ns


def load_cases():
    """(task, program, k, recorded meta, recorded program answer, instance text) for every recorded case."""
    a12_gen = os.path.join(ROOT, "audits/hidden_suite/random_large_n.py")
    a14_gen = os.path.join(HERE, "random_large_n.py")
    out = []
    fa = json.load(open(os.path.join(HERE, "feasibility_archive.json")))
    ns = gen_namespace(a12_gen, fa["seed"]); texts = [ns["gen_archive"]() for _ in range(3000)]
    for c in fa["cases"]:
        out.append(("archive", "QbzoN8J", c["k"], c["meta"], c["program"], texts[c["k"]]))
    fs = json.load(open(os.path.join(HERE, "feasibility_survey.json")))
    ns = gen_namespace(a12_gen, fs["seed"]); texts = [ns["gen_survey"]() for _ in range(800)]
    for p, cs in fs["cases"].items():
        for c in cs:
            out.append(("survey", p, c["k"], c["meta"], c["program"], texts[c["k"]]))
    # ZuFaWR3: the protocol run (protocol_run.py, seed 20261008, SSR_TASKS=archive,survey,...) drew 150 Twin Archive
    # instances and then 150 Survey Line instances from one generator; the reference failed on none, so no redraws.
    proto = json.load(open(os.path.join(HERE, "protocol_results_A.json")))
    assert proto["results"]["archive"]["reference_failures_during_generation"] == 0
    assert proto["results"]["survey"]["reference_failures_during_generation"] == 0
    ns = gen_namespace(a14_gen, proto["seed"])
    for _ in range(proto["R"]):
        ns["gen_archive"]()
    texts = [ns["gen_survey"]() for _ in range(proto["R"])]
    for c in json.load(open(os.path.join(HERE, "zufawr3_check.json"))):
        out.append(("survey", "ZuFaWR3", c["k"], c["meta"], c["program"], texts[c["k"]]))
    return out


def build(tmp):
    for src, exe in (("archive_feasible.cpp", "archive_feasible_plan"), ("archive_feasible_small.cpp", "archive_feasible_small_plan")):
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", os.path.join(tmp, exe), os.path.join(HERE, src)], check=True)


def init(tmp):
    global BIN, V
    BIN = tmp
    os.environ["SSR_HS"] = tmp           # verify_plan.construct() runs {SSR_HS}/archive_feasible_plan
    spec = importlib.util.spec_from_file_location("verify_plan", os.path.join(HERE, "verify_plan.py"))
    V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
    V.HS = tmp
    orig = V.construct

    def construct(tinp, width="40000"):           # keep the plan so that it can be written or compared
        cost, plan = orig(tinp, width)
        LAST["plan"] = plan
        return cost, plan
    V.construct = construct


def compact_survey(text, width):
    """Compact-value retry for Survey Line: complement against M' = max gap so values fit the uint8 constructor."""
    lines = text.strip().split("\n"); n = int(lines[0]); P = [list(map(int, lines[1].split())), list(map(int, lines[2].split()))]
    L = [[r[0]] + [r[j] - r[j - 1] for j in range(1, n)] for r in P]
    m = max(max(r) for r in L)
    if m > 255:
        return None, None
    tinp = f"{n}\n{m}\n" + " ".join(str(m - v) for v in L[0]) + "\n" + " ".join(str(m - v) for v in L[1]) + "\n"
    out = subprocess.run([os.path.join(BIN, "archive_feasible_small_plan"), width, "plan"], input=tinp.encode(),
                         capture_output=True, timeout=1800).stdout.decode().split("\n")
    cost = int(out[0]); plan = []
    for line in out[1:]:
        f = line.split()
        if f:
            plan.append(None if f[1] == "-" else (int(f[1]), int(f[2]), int(f[3])))
    LAST["plan"] = plan
    return 2 * n * m - cost, V.survey(n, P, plan)


def prove(case):
    task, prog, k, meta, rec_prog, (text, gmeta) = case
    t0 = time.time()
    r = {"task": task, "program": prog, "k": k, "meta_matches": gmeta == meta}
    run = subprocess.run([sys.executable, "-I", os.path.join(ROOT, PROG[prog])], input=text.encode(), capture_output=True, timeout=300)
    got = int(run.stdout.split()[0])
    r["program_answer"] = got; r["program_answer_matches_record"] = got == rec_prog
    better = (lambda v: v < got) if task == "archive" else (lambda v: v > got)
    tries = [(w, False) for w in WIDTHS] + ([("3000000", True)] if task == "survey" else [])
    for w, compact in tries:
        try:
            val, fw = compact_survey(text, w) if compact else V.check(task, text, w)
        except AssertionError as e:          # the forward simulator rejected the plan as illegal
            r.setdefault("errors", []).append(f"width {w}: illegal plan ({e})")
            continue
        if val is None:
            continue
        r.update(width=int(w) if not compact else f"{w} (compact)", plan_value=val, forward_value=fw,
                 plan=[None if s is None else list(s) for s in LAST.get("plan", [])])
        if val == fw and better(fw):
            break
    r["proved"] = bool(r.get("forward_value") is not None and r["plan_value"] == r["forward_value"] and better(r["forward_value"])
                       and r["meta_matches"] and r["program_answer_matches_record"])
    r["seconds"] = round(time.time() - t0, 1)
    return r


def main():
    args = sys.argv[1:]
    jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else max(1, (os.cpu_count() or 2) - 2)
    out = args[args.index("--out") + 1] if "--out" in args else None
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    cases = load_cases()
    if "--run" in args:
        cases = [c for c in cases if c[1] == args[args.index("--run") + 1]]
        if not cases:
            raise SystemExit(f"no recorded case for {args[args.index('--run') + 1]}; runs: {sorted(PROG)}")
    if limit:
        cases = cases[:limit]
    plans = args[args.index("--plans") + 1] if "--plans" in args else None
    compare = args[args.index("--compare-plans") + 1] if "--compare-plans" in args else None
    if compare and not os.path.isabs(compare):
        compare = os.path.join(ROOT, compare)
    tmp = tempfile.mkdtemp(prefix="reprove_")
    try:
        build(tmp)
        t0 = time.time()
        with Pool(jobs, initializer=init, initargs=(tmp,)) as pool:
            res = []
            for r in pool.imap_unordered(prove, cases):
                res.append(r)
                print(f"{r['program']:8s} k={r['k']:<5d} program {r['program_answer']} plan {r.get('forward_value')} "
                      f"width {r.get('width')} {'PROVED' if r['proved'] else 'NOT PROVED'}", flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    plan_bad = []
    for r in sorted(res, key=lambda r: (r["program"], r["k"])):
        rec = {"run": r["program"], "k": r["k"], "width": r.get("width"), "plan_format": PLAN_FORMAT, "plan": r.get("plan")}
        if plans:
            os.makedirs(plans, exist_ok=True)
            with open(os.path.join(plans, f"plan_k{r['k']}.json"), "w") as f:   # one key per line, the plan on one line
                f.write("{\n" + ",\n".join(f' "{key}": {json.dumps(rec[key])}' for key in sorted(rec)) + "\n}\n")
        if compare:
            p = os.path.join(compare, f"plan_k{r['k']}.json")
            same = os.path.exists(p) and json.load(open(p)) == rec
            print(f"{r['program']:8s} k={r['k']:<5d} constructed plan equal to {os.path.relpath(p, ROOT)}: {same}", flush=True)
            if not same:
                plan_bad.append(r["k"])
    by = {}
    for r in res:
        b = by.setdefault(r["program"], [0, 0]); b[0] += r["proved"]; b[1] += 1
    summary = {"proved": sum(r["proved"] for r in res), "cases": len(res), "per_program": {p: f"{a} of {b}" for p, (a, b) in sorted(by.items())},
               "meta_mismatches": sum(not r["meta_matches"] for r in res), "program_answer_mismatches": sum(not r["program_answer_matches_record"] for r in res),
               "seconds": round(time.time() - t0, 1)}
    print(json.dumps(summary, indent=1))
    if out:
        json.dump({"summary": summary, "cases": sorted(res, key=lambda r: (r["program"], r["k"]))}, open(out, "w"), indent=1)
    good = summary["proved"] == summary["cases"] and not plan_bad
    print("RESULT:", "REPRODUCED" if good else ("NOT ALL PROVED" if summary["proved"] != summary["cases"] else "PLANS DIFFER"),
          f"({summary['proved']} of {summary['cases']} proved with forward-verified plans, no reference used"
          + (f"; {len(res) - len(plan_bad)} of {len(res)} plans equal their files" if compare else "") + ")")
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
