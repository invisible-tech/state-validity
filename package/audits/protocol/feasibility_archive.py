#!/usr/bin/env python3
"""Feasibility check for every Twin Archive random-testing disagreement (rt_archive.json).

Regenerates the 3000 random instances from the recorded seed, selects the recorded disagreement indices, and for
each runs the beam-search plan constructor (archive_feasible, exact rules) to obtain an achievable total penalty V.
  V <= reference  -> the reference's answer is achievable; the program's larger answer is proved non-optimal.
  V <  reference  -> the reference's answer is beaten by a legal plan: the reference is wrong on this instance.
  V >  reference  -> inconclusive (beam did not find a plan as good as the reference).
Environment: SSR_HS (dir with random_large_n.py and archive_feasible), SSR_WIDTH (beam width). Writes feasibility_archive.json.
"""
import json, os, random, subprocess, sys, time
HS = os.environ.get("SSR_HS", "."); W = os.environ.get("SSR_WIDTH", "40000")
rec = json.load(open(f"{HS}/rt_archive.json")); seed = rec["seed"]
src = open(f"{HS}/random_large_n.py").read()
gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
ns = {"rng": random.Random(seed), "os": os, "random": random}
exec(gen_src, ns)
want = {d["k"]: d for d in rec["results"]["QbzoN8J"]["disagreements"]}
# the saved list is capped at 20; replay the full run's disagreement indices by re-running program vs reference
need_all = rec["results"]["QbzoN8J"]["disagree"] > len(want)
ref = f"{os.environ.get('SSR_REFS','bundles')}/archive/ref_bin"
prog = f"{os.environ.get('SSR_PKG','reproducibility')}/snapshots/diag/wecp_twin_archive_audit__QbzoN8J.py"
out = {"seed": seed, "beam_width": int(W), "cases": []}
t0 = time.time()
for k in range(3000):
    text, meta = ns["gen_archive"]()
    if k in want:
        exp, got = int(want[k]["expected"][0]), int(want[k]["got"][0])
    elif need_all:
        exp = int(subprocess.run([ref], input=text.encode(), capture_output=True, timeout=60).stdout.split()[0])
        got = int(subprocess.run([sys.executable, "-I", prog], input=text.encode(), capture_output=True, timeout=30).stdout.split()[0])
        if exp == got: continue
    else:
        continue
    t1 = time.time()
    V = int(subprocess.run([f"{HS}/archive_feasible", W], input=text.encode(), capture_output=True, timeout=600).stdout)
    verdict = "program_proved_wrong" if V <= exp else "inconclusive"
    if V < exp: verdict = "reference_beaten"
    out["cases"].append({"k": k, "meta": meta, "reference": exp, "program": got, "plan_cost": V, "verdict": verdict, "seconds": round(time.time() - t1, 1)})
    print(k, meta, exp, got, V, verdict, flush=True)
out["summary"] = {v: sum(c["verdict"] == v for c in out["cases"]) for v in ["program_proved_wrong", "reference_beaten", "inconclusive"]}
out["summary"]["cases"] = len(out["cases"]); out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "feasibility_archive.json", "w"), indent=1)
print(out["summary"])
