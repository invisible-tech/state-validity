#!/usr/bin/env python3
"""Tightness of the source-trace relaxation at the stated limits, checked constructively.

The three parked-future references (Twin Archive Audit, Survey Line Reconstruction, Paired Belt Scoring) compute the
optimum of a relaxation (source traces) that is an upper bound on the score (lower bound on the penalty) and whose
realizability is unproved. For random instances at the stated limit, the plan constructor (archive_feasible, exact
rules, beam search) returns the value of a concrete legal plan. If that value equals the reference's, the
reference's value is realized on that instance, so the relaxation is tight there. If the constructor ever beats the
reference, the reference is wrong. Writes tightness_check.json. Environment: SSR_HS, SSR_REFS, SSR_N (per task), SSR_WIDTH.
"""
import json, os, random, subprocess, sys, time
HS = os.environ.get("SSR_HS", "."); BND = os.environ.get("SSR_REFS", "bundles")
N = int(os.environ.get("SSR_N", "100")); W = os.environ.get("SSR_WIDTH", "40000"); M = 10**6
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
rng = random.Random(20261009); ns = {"rng": rng, "os": os, "random": random}; exec(gen_src, ns)
def gen_archive_max():
    text, meta = ns["gen_archive"]()
    while meta["n"] != 22: text, meta = ns["gen_archive"]()
    return text, meta
def gen_survey_max():
    text, meta = ns["gen_survey"]()
    while meta["n"] != 20: text, meta = ns["gen_survey"]()
    return text, meta
def to_archive(task, text):
    if task == "archive": return text, None
    lines = text.strip().split("\n"); n = int(lines[0]); rows = [list(map(int, lines[1].split())), list(map(int, lines[2].split()))]
    if task == "survey": rows = [[r[0]] + [r[j] - r[j - 1] for j in range(1, n)] for r in rows]
    return f"{n}\n{M}\n" + " ".join(str(M - v) for v in rows[0]) + "\n" + " ".join(str(M - v) for v in rows[1]) + "\n", n
out = {}
for task, gen in [("archive", gen_archive_max), ("survey", gen_survey_max)]:   # the recorded run also covered Paired Belt Scoring; its generator is not included in this package
    st = {"instances": 0, "tight": 0, "constructor_below_reference": 0, "reference_beaten": 0, "examples": [], "seconds": 0}
    ref = f"{BND}/{task}/ref_bin"; t0 = time.time()
    for k in range(N):
        text, meta = gen(); r = int(subprocess.run([ref], input=text.encode(), capture_output=True, timeout=60).stdout.split()[0])
        tinp, n = to_archive(task, text)
        C = int(subprocess.run([f"{HS}/archive_feasible", W], input=tinp.encode(), capture_output=True, timeout=600).stdout)
        v = C if task == "archive" else 2 * n * M - C
        st["instances"] += 1
        if v == r: st["tight"] += 1
        elif (task == "archive" and v > r) or (task != "archive" and v < r): st["constructor_below_reference"] += 1; st["examples"].append({"meta": meta, "reference": r, "plan": v}) if len(st["examples"]) < 5 else None
        else: st["reference_beaten"] += 1; st["examples"].append({"meta": meta, "reference": r, "plan": v, "BEATEN": True})
        if k % 10 == 9: print(task, k + 1, {kk: vv for kk, vv in st.items() if kk != "examples"}, flush=True)
    st["seconds"] = round(time.time() - t0); out[task] = st
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "tightness_check.json", "w"), indent=1)
print(json.dumps({t: {k: v for k, v in s.items() if k != "examples"} for t, s in out.items()}))
