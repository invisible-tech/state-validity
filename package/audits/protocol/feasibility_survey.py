#!/usr/bin/env python3
"""Feasibility check for every Survey Line random-testing disagreement (rt_survey.json), via the interval-length
reduction to Twin Archive Audit: with L the blueprint interval lengths and M = 10^6, a Survey Line instance with
score S corresponds to a Twin Archive instance c = M - L, D = M, with total penalty 2nM - S (the reverse-time
process is "swap an adjacent pair, erase one of the two to 0, then pay slot t", which is the archive's rule with
0 in place of D; the free start arrangement is the reverse process's final state). The beam-search plan
constructor therefore yields an achievable Survey score S_plan = 2nM - C.
  S_plan >= reference -> the reference's answer is achievable; the program's smaller answer is proved non-optimal.
  S_plan >  reference -> the reference is beaten by a legal plan: the reference is wrong on this instance.
Environment: SSR_HS, SSR_WIDTH. Writes feasibility_survey.json.
"""
import json, os, random, subprocess, sys, time
HS = os.environ.get("SSR_HS", "."); W = os.environ.get("SSR_WIDTH", "40000"); M = 10**6
rec = json.load(open(f"{HS}/rt_survey.json")); seed = rec["seed"]
src = open(f"{HS}/random_large_n.py").read()
gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
ns = {"rng": random.Random(seed), "os": os, "random": random}; exec(gen_src, ns)
ref = f"{os.environ.get('SSR_REFS','bundles')}/survey/ref_bin"
PKG = os.environ.get('SSR_PKG', 'reproducibility')
progs = {"anngWGr": f"{PKG}/snapshots/diag/wecp_survey_line_reconstruction__anngWGr.py",
         "6DNda5T": f"{PKG}/snapshots/diag/wecp_survey_line_reconstruction__6DNda5T.py"}
want = {p: {d["k"]: d for d in rec["results"][p]["disagreements"]} for p in progs}
need_all = {p: rec["results"][p]["disagree"] > len(want[p]) for p in progs}
out = {"seed": seed, "beam_width": int(W), "cases": {p: [] for p in progs}}
t0 = time.time()
cache = {}
for k in range(800):
    text, meta = ns["gen_survey"]()
    for p in progs:
        if k in want[p]:
            exp, got = int(want[p][k]["expected"][0]), int(want[p][k]["got"][0])
        elif need_all[p]:
            if k not in cache:
                cache[k] = int(subprocess.run([ref], input=text.encode(), capture_output=True, timeout=60).stdout.split()[0])
            exp = cache[k]
            got = int(subprocess.run([sys.executable, "-I", progs[p]], input=text.encode(), capture_output=True, timeout=30).stdout.split()[0])
            if exp == got: continue
        else:
            continue
        lines = text.split("\n"); n = int(lines[0]); P = [list(map(int, lines[1].split())), list(map(int, lines[2].split()))]
        L = [[row[0]] + [row[j] - row[j - 1] for j in range(1, n)] for row in P]
        tinp = f"{n}\n{M}\n" + " ".join(str(M - v) for v in L[0]) + "\n" + " ".join(str(M - v) for v in L[1]) + "\n"
        t1 = time.time()
        C = int(subprocess.run([f"{HS}/archive_feasible", W], input=tinp.encode(), capture_output=True, timeout=600).stdout)
        S = 2 * n * M - C
        verdict = "program_proved_wrong" if S >= exp else "inconclusive"
        if S > exp: verdict = "reference_beaten"
        out["cases"][p].append({"k": k, "meta": meta, "reference": exp, "program": got, "plan_score": S, "verdict": verdict, "seconds": round(time.time() - t1, 1)})
        print(p, k, meta, exp, got, S, verdict, flush=True)
out["summary"] = {p: {v: sum(c["verdict"] == v for c in out["cases"][p]) for v in ["program_proved_wrong", "reference_beaten", "inconclusive"]} for p in progs}
for p in progs: out["summary"][p]["cases"] = len(out["cases"][p])
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "feasibility_survey.json", "w"), indent=1)
print(out["summary"])
