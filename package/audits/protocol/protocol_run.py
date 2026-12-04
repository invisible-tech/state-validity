#!/usr/bin/env python3
"""Validated-acceptance protocol, run retrospectively on every archived program for the eight items.

A program is VALIDATED-ACCEPTED when all of the following hold:
  (1) hidden suite: every hidden case passes within the per-case limit (the task's own verifier);
  (2) seeded domain: agrees with the reference on the seeded small-instance domain (where the reference is
      itself checked against an exhaustive oracle) -- taken from certificates/adjudication/<task>.json;
  (3) witness families: agrees with the reference on the task's released witness inputs -- same source;
  (4) random domain at the stated limit: agrees with the reference on R random in-contract instances at the
      task's stated size limit (disagreements on the three isomorphic parked-future tasks are confirmed by the
      plan constructor, so they do not depend on the reference);
  (5) coverage flag: no size-guarded conditional (an if/while whose test compares against an integer constant,
      literal or a name bound to one, >= 10) is left unexecuted by (1)+(4)+(3).
Everything is automatic; nothing is built per program. Writes protocol_results.json.
Environment: SSR_PKG, SSR_BUNDLES, SSR_HS, SSR_R (instances per task, default 200), SSR_LIMIT (s, default 10).
"""
import ast, glob, json, os, random, subprocess, sys, tempfile, time
PKG = os.environ.get("SSR_PKG", "reproducibility")
BND = os.environ.get("SSR_BUNDLES", "bundles"); HS = os.environ.get("SSR_HS", ".")
R = int(os.environ.get("SSR_R", "200")); LIMIT = float(os.environ.get("SSR_LIMIT", "10")); SEED = 20261008
OUT = sys.argv[1] if len(sys.argv) > 1 else "protocol_results.json"
ONLY = os.environ.get("SSR_TASKS", "").split(",") if os.environ.get("SSR_TASKS") else None
rng = random.Random(SEED); tmp = tempfile.mkdtemp()

TASKS = {  # bundle dir, adjudication name, snapshot prefix
    "twin_echo": ("twin_echo_relay", "wecp_twin_echo_relay"), "archive": ("twin_archive_audit", "wecp_twin_archive_audit"),
    "survey": ("survey_line_reconstruction", "wecp_survey_line_reconstruction")}
# The protocol was run on all eight diagnostic tasks. The entries and the instance generators of the five tasks whose
# statements are not included in this package are removed from this copy; their outcomes are in protocol_results_*.json.

# ---------------- generators at the stated limits ----------------
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
ns = {"rng": rng, "os": os, "random": random}; exec(gen_src, ns)
GEN = {"twin_echo": ns["gen_twin_echo"], "archive": ns["gen_archive"], "survey": ns["gen_survey"]}

def run(cmd, inp, limit):
    """Output is written to a file and only its first 256 bytes are read, so a runaway printer cannot exhaust memory."""
    t0 = time.time(); of = os.path.join(tmp, "out.txt")
    try:
        with open(of, "wb") as fo:
            r = subprocess.run(cmd, input=inp.encode(), stdout=fo, stderr=subprocess.DEVNULL, timeout=limit)
        head = open(of, "rb").read(256).decode(errors="replace")
        return head.split()[:1], r.returncode, round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return ["timeout"], -1, limit

def plan_proof(task, text, ref_val, prog_val):
    """For the three isomorphic parked-future tasks, confirm a disagreement by constructing a plan (exact rules)."""
    M = 10**6; lines = text.strip().split("\n")
    if task == "archive":
        tinp = text; C = int(subprocess.run([f"{HS}/archive_feasible", "20000"], input=tinp.encode(), capture_output=True, timeout=600).stdout)
        return "proved" if C <= ref_val and prog_val > C else ("reference_beaten" if C < ref_val else "unproved")
    n = int(lines[0]); rows = [list(map(int, lines[1].split())), list(map(int, lines[2].split()))]
    if task == "survey": rows = [[r[0]] + [r[j] - r[j - 1] for j in range(1, n)] for r in rows]
    tinp = f"{n}\n{M}\n" + " ".join(str(M - v) for v in rows[0]) + "\n" + " ".join(str(M - v) for v in rows[1]) + "\n"
    C = int(subprocess.run([f"{HS}/archive_feasible", "20000"], input=tinp.encode(), capture_output=True, timeout=600).stdout); S = 2 * n * M - C
    return "proved" if S >= ref_val and prog_val < S else ("reference_beaten" if S > ref_val else "unproved")

# ---------------- coverage flag ----------------
def size_guarded_conditionals(path):
    """(lineno of test, first body lineno) for every if/while whose test compares against an int constant >= 2,
    written as a literal or as a module-level name bound to one."""
    tree = ast.parse(open(path).read()); consts = {}
    for node in ast.walk(tree):  # any assignment of an int literal to a name, at any depth, and int default arguments
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, int):
            consts[node.targets[0].id] = max(consts.get(node.targets[0].id, 0), node.value.value)
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, int):
            consts[node.target.id] = max(consts.get(node.target.id, 0), node.value.value)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = node.args.args[-len(node.args.defaults):] if node.args.defaults else []
            for a_, d_ in zip(args, node.args.defaults):
                if isinstance(d_, ast.Constant) and isinstance(d_.value, int): consts[a_.arg] = max(consts.get(a_.arg, 0), d_.value)
    def sized(e):
        if isinstance(e, ast.Constant) and isinstance(e.value, int) and not isinstance(e.value, bool) and e.value >= 10: return True
        if isinstance(e, ast.Name) and consts.get(e.id, 0) >= 10: return True
        return False
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While)):
            cmp = [c for c in ast.walk(node.test) if isinstance(c, ast.Compare)]
            if any(sized(c.left) or any(sized(x) for x in c.comparators) for c in cmp):
                out.append((node.lineno, node.body[0].lineno))
    return out

def coverage_flag(path, inputs, limit):
    """Run the program under coverage on all inputs (one process per input, data accumulated), return the
    size-guarded conditionals whose body never executed."""
    guards = size_guarded_conditionals(path)
    if not guards: return {"size_guarded": 0, "never_executed": []}   # nothing to flag; the runs would change nothing
    cov = os.path.join(tmp, "cov_" + os.path.basename(path));
    for f in glob.glob(cov + "*"): os.remove(f)
    for inp in inputs:
        try:
            subprocess.run([sys.executable, "-m", "coverage", "run", "-a", f"--data-file={cov}", path], input=inp.encode(), capture_output=True, timeout=limit)
        except subprocess.TimeoutExpired:
            pass
    r = subprocess.run([sys.executable, "-m", "coverage", "json", f"--data-file={cov}", "-o", cov + ".json", "-q"], capture_output=True)
    try:
        data = json.load(open(cov + ".json")); files = data["files"]; key = [k for k in files if os.path.basename(k) == os.path.basename(path)]
        executed = set(files[key[0]]["executed_lines"]) if key else set()
    except Exception:
        executed = set()
    never = [(t, b) for (t, b) in guards if b not in executed]
    return {"size_guarded": len(guards), "never_executed": never}

# ---------------- main ----------------
manifest = {}
for mf in ["diag_manifest.jsonl", "fable_reruns_manifest.jsonl"]:
    for line in open(f"{PKG}/data/{mf}"):
        d = json.loads(line); manifest[d["trial"].split("__")[-1]] = d
results = {}
for item in [x for x in os.environ.get("SSR_PREDRAW", "").split(",") if x]:   # reproduce an earlier process's draw sequence
    t_, k_ = item.split(":")
    for _ in range(int(k_)): GEN[t_]()
for task, (adj_name, prefix) in TASKS.items():
    if ONLY and task not in ONLY: continue
    progs = sorted(glob.glob(f"{PKG}/snapshots/diag/{prefix}__*.py")) + sorted(glob.glob(f"{PKG}/snapshots/fable_reruns/{prefix}__*.py"))
    progs = progs[int(os.environ.get("SSR_SKIP_PROGS", "0")):]  # resume support: skip programs already done by an earlier process
    adj = {p["run"]: p for p in json.load(open(f"{PKG}/certificates/adjudication/{adj_name}.json"))["programs"]}
    ref = f"{BND}/{task}/ref_bin"
    cases = sorted(glob.glob(f"{BND}/{task}/input/*.txt")); suite = [(open(c).read(), open(c.replace("/input/", "/output/").replace("input", "output")).read().split()[:1]) for c in cases]
    rand = []; ref_fail = 0
    while len(rand) < R:
        text, meta = GEN[task](); o, rc, sec = run([ref], text, 60)
        if o == ["timeout"] or rc != 0 or not o: ref_fail += 1; continue
        rand.append((text, o, meta))
    results[task] = {"reference_failures_during_generation": ref_fail, "programs": {}}
    print(f"== {task}: {len(progs)} programs, {len(suite)} hidden cases, {len(rand)} random instances (reference failed on {ref_fail})", flush=True)
    for p in progs:
        rid = os.path.basename(p).split("__")[-1][:-3]; m = manifest.get(rid, {}); a = adj.get(rid, {})
        rec = {"model": m.get("model"), "route": m.get("route"), "reward": m.get("reward"), "source": "fable_reruns" if "fable_reruns" in p else "diag"}
        # (1) hidden suite
        hs = {"pass": 0, "fail": 0, "timeout": 0, "max_time": 0.0}
        for text, exp in suite:
            if hs["timeout"] >= 3: hs["skipped"] = hs.get("skipped", 0) + 1; continue   # three timeouts already fail the suite
            o, rc, sec = run([sys.executable, "-I", p], text, 30); hs["max_time"] = max(hs["max_time"], sec)
            if o == ["timeout"]: hs["timeout"] += 1
            elif o == exp: hs["pass"] += 1
            else: hs["fail"] += 1
        rec["suite"] = hs
        # (2)(3) from adjudication
        rec["seeded"] = a.get("by_part", {}).get("seeded"); rec["witness"] = a.get("by_part", {}).get("witness"); rec["probe"] = a.get("by_part", {}).get("probe")
        # (4) random domain
        rd = {"agree": 0, "disagree": 0, "timeout": 0, "error": 0, "proved": 0, "reference_beaten": 0, "first": None}
        for text, exp, meta in rand:
            if rd["timeout"] >= 3 or rd["error"] >= 3: rd["skipped"] = rd.get("skipped", 0) + 1; continue
            o, rc, sec = run([sys.executable, "-I", p], text, LIMIT)
            if o == ["timeout"]: rd["timeout"] += 1
            elif rc != 0 or not o: rd["error"] += 1
            elif o == exp: rd["agree"] += 1
            else:
                rd["disagree"] += 1
                if rd["first"] is None: rd["first"] = {"meta": meta, "reference": exp, "program": o}
                if task in ("archive", "survey", "belt") and rd["proved"] + rd["reference_beaten"] < 3:
                    try:
                        v = plan_proof(task, text, int(exp[0]), int(o[0]))
                        if v == "proved": rd["proved"] += 1
                        elif v == "reference_beaten": rd["reference_beaten"] += 1
                    except Exception as e:
                        rd["plan_error"] = str(e)[:100]
        rec["random"] = rd
        # (5) coverage flag on suite + random + (witnesses are in the adjudication domain; use suite+random here)
        rec["coverage"] = coverage_flag(p, [t for t, _ in suite] + [t for t, _, _ in rand[:int(os.environ.get("SSR_COV_RANDOM", "40"))]], LIMIT)
        ok = lambda s: s is not None and s.split("/")[0] == s.split("/")[1]
        rec["validated"] = (hs["fail"] == 0 and hs["timeout"] == 0 and ok(rec["seeded"]) and ok(rec["witness"]) and rd["disagree"] == 0
                            and rd["timeout"] == 0 and rd["error"] == 0 and len(rec["coverage"]["never_executed"]) == 0)
        results[task]["programs"][rid] = rec
        print(f"  {rid} {rec['route']} reward={rec['reward']} suite={hs['pass']}/{len(suite)} (to {hs['timeout']}) seeded={rec['seeded']} wit={rec['witness']} random={rd['agree']}/{len(rand)} dis={rd['disagree']} proved={rd['proved']} to={rd['timeout']} flags={rec['coverage']['never_executed']} validated={rec['validated']}", flush=True)
        json.dump({"seed": SEED, "R": R, "limit": LIMIT, "results": results}, open(OUT, "w"), indent=1)
json.dump({"seed": SEED, "R": R, "limit": LIMIT, "results": results}, open(OUT, "w"), indent=1)
print("done")
