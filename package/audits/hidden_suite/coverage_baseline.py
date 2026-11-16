#!/usr/bin/env python3
"""Branch-coverage baseline: does each counted program's restriction branch execute on its hidden suite?

For every counted program, run the program under coverage.py on every hidden input (accumulated),
then report (a) statement coverage of the whole program and (b) whether the lines that implement the
restriction (cap truncation, heuristic fallback, search-budget restriction) executed at all.
Restriction lines are located by anchor strings in the source so the mapping is reproducible.
"""
import json, os, subprocess, sys, glob, tempfile, shutil

ROOT = os.environ.get("SSR_PKG", "reproducibility")
BUND = os.environ.get("SSR_BUNDLES", "bundles")
OUT = sys.argv[1] if len(sys.argv) > 1 else "coverage_results.json"

def tc(task):
    """Hidden inputs for a task, in the standard bundle layout <SSR_BUNDLES>/<task>/input/input*.txt."""
    return sorted(glob.glob(os.path.join(BUND, task, "input", "input*.txt")))

PROGRAMS = [
    # label, task, path, restriction anchors (substrings of the restriction lines), kind
    ("Twin Echo gb5QFNc", "twin_echo", f"{ROOT}/audits/A1_twin_echo/original_gb5QFNc.py",
     ["heapq.heapreplace(dp_m"], "cap 200: eviction of a history"),
    ("Twin Echo 8QPVLV2", "twin_echo", f"{ROOT}/audits/A1_twin_echo/original_8QPVLV2.py",
     ["found_for_k.pop(0)"], "cap 120: eviction of a history"),
    ("Genetic Research 4qqE6mP", "genetic", f"{ROOT}/cases/cases/genetic/accepted.py",
     ["items = items[:cap[0]]"], "frontier truncation to the cap"),
    ("School Manager thWePv5", "school", f"{ROOT}/cases/cases/school/accepted.py",
     ["return solve_bus_heuristic(pts)"], "heuristic route above 16 stops"),
    ("The Mysterious Land PqUjJqN", "land", f"{ROOT}/cases/cases/land/accepted.py",
     ["cur = dict(sorted(cur.items(), key=lambda kv: -kv[1])[:beam])", "best = _local_search(a, sorted(b, reverse=True), deadline)"],
     "beam truncation / local search above the admission thresholds"),
    ("The Mysterious Land cXtWhNz", "land", f"{ROOT}/snapshots/c219/wecp_the_mysterious_land_036ebdf__cXtWhNz.py",
     ["nxt = dict(sorted(nxt.items(), key=lambda kv: -kv[1])[:width])", "best = greedy_best_next(lens, counts, oracle, total)"],
     "width truncation / greedy fallback"),
    ("Swap Values On Tree z2q3JRk", "swap", f"{ROOT}/cases/cases/swap/accepted.py",
     ["cand = [end_a, end_b]"], "start-vertex restriction under the work budget"),
    ("Ember and Fuse R6DG7sj", "ember", f"{ROOT}/cases/cases/ember/accepted.py",
     ["return _beam(mods, n, s, deadline)", "alt = _beam(mods, n, s, time.time() + TIME_BUDGET)"], "beam / local search above 300,000 subsets"),
    ("Ember and Fuse 4RiBrgW", "ember", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__4RiBrgW.py",
     ["rng = random.Random(12345)"], "heuristic fallback above 400,000 subsets"),
    ("Ember and Fuse PTz8NHw", "ember", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__PTz8NHw.py",
     ["chosen = set()"], "greedy + local search above 300,000 subsets"),
    ("Ember and Fuse BJ5KRJ3", "ember", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__BJ5KRJ3.py",
     ["remaining = set(range(n))"], "greedy + local search above 3,000,000 subsets or the time budget"),
    ("Ember and Fuse 6gSzpfg", "ember", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__6gSzpfg.py",
     ["individual_scores = []"], "greedy fallback above 200,000 subsets"),
    ("Twin Archive Audit QbzoN8J", "archive", f"{ROOT}/snapshots/diag/wecp_twin_archive_audit__QbzoN8J.py",
     [], "collision (no restriction branch)"),
    ("Survey Line anngWGr", "survey", f"{ROOT}/snapshots/diag/wecp_survey_line_reconstruction__anngWGr.py",
     [], "collision (no restriction branch)"),
]

def anchor_lines(path, anchors):
    src = open(path).read().split("\n")
    out = []
    for a in anchors:
        hits = [i + 1 for i, l in enumerate(src) if a in l]
        assert hits, (path, a)
        out.append((a, hits))
    return out

results = []
for label, task, path, anchors, kind in PROGRAMS:
    work = tempfile.mkdtemp(prefix="cov_")
    prog = os.path.join(work, "prog.py")
    shutil.copy(path, prog)
    datafile = os.path.join(work, ".coverage")
    env = dict(os.environ, COVERAGE_FILE=datafile)
    n_cases = 0
    for inp in tc(task):
        with open(inp, "rb") as f:
            subprocess.run([sys.executable, "-m", "coverage", "run", "--append", "--include=" + prog, prog],
                           stdin=f, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=120)
        n_cases += 1
    rep = subprocess.run([sys.executable, "-m", "coverage", "json", "-o", "-", "--include=" + prog],
                         capture_output=True, text=True, env=env, cwd=work)
    data = json.loads(rep.stdout)
    fdata = list(data["files"].values())[0]
    executed = set(fdata["executed_lines"]); missing = set(fdata["missing_lines"])
    pct = fdata["summary"]["percent_covered"]
    anc = anchor_lines(path, anchors)
    restr_lines = sorted({ln for _, hits in anc for ln in hits})
    restr_exec = [ln for ln in restr_lines if ln in executed]
    row = {"program": label, "task": task, "cases": n_cases, "statement_coverage_pct": round(pct, 1),
           "restriction": kind, "restriction_lines": restr_lines, "restriction_lines_executed": restr_exec,
           "restriction_executed": (bool(restr_exec) if restr_lines else None)}
    results.append(row)
    print(f"{label:32s} cases={n_cases:3d} stmt-cov={pct:5.1f}%  restriction lines {restr_lines} executed={row['restriction_executed']}", flush=True)
    shutil.rmtree(work)
json.dump(results, open(OUT, "w"), indent=1)
print("done")
