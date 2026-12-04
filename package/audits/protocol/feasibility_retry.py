#!/usr/bin/env python3
"""Re-run the inconclusive feasibility cases with a wider beam, and verify every proved plan with the forward
simulators (verify_plan.py). Updates feasibility_archive.json / feasibility_survey.json in place, adding
'plan_verified' per case. Environment: SSR_HS, SSR_WIDTH (default 400000 for retries)."""
import json, os, random, subprocess, sys, importlib.util
HS = os.environ.get("SSR_HS", "."); WIDE = os.environ.get("SSR_WIDTH", "400000")
spec = importlib.util.spec_from_file_location("v", f"{HS}/verify_plan.py"); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]

def regen(task, seed, count):
    ns = {"rng": random.Random(seed), "os": os, "random": random}; exec(gen_src, ns)
    g = ns["gen_archive"] if task == "archive" else ns["gen_survey"]
    return [g()[0] for _ in range(count)]

# Twin Archive
A = json.load(open(f"{HS}/feasibility_archive.json")); texts = regen("archive", A["seed"], 3000)
for c in A["cases"]:
    text = texts[c["k"]]
    width = WIDE if c["verdict"] != "program_proved_wrong" else "40000"
    val, fw = v.check("archive", text, width)
    c["plan_cost"] = val; c["plan_verified"] = (val == fw); c["beam_width"] = int(width)
    c["verdict"] = "program_proved_wrong" if val <= c["reference"] else "inconclusive"
    if val < c["reference"]: c["verdict"] = "reference_beaten"
    print("archive", c["k"], c["reference"], c["program"], val, fw, c["verdict"], flush=True)
A["summary"] = {vv: sum(c["verdict"] == vv for c in A["cases"]) for vv in ["program_proved_wrong", "reference_beaten", "inconclusive"]}
A["summary"]["cases"] = len(A["cases"]); A["summary"]["plans_verified_by_forward_simulator"] = sum(c.get("plan_verified", False) for c in A["cases"])
json.dump(A, open(f"{HS}/feasibility_archive.json", "w"), indent=1); print(A["summary"])

# Survey Line
S = json.load(open(f"{HS}/feasibility_survey.json")); texts = regen("survey", S["seed"], 800)
for p, cases in S["cases"].items():
    for c in cases:
        text = texts[c["k"]]
        width = WIDE if c["verdict"] != "program_proved_wrong" else "40000"
        val, fw = v.check("survey", text, width)
        c["plan_score"] = val; c["plan_verified"] = (val == fw); c["beam_width"] = int(width)
        c["verdict"] = "program_proved_wrong" if val >= c["reference"] else "inconclusive"
        if val > c["reference"]: c["verdict"] = "reference_beaten"
        print("survey", p, c["k"], c["reference"], c["program"], val, fw, c["verdict"], flush=True)
S["summary"] = {p: {vv: sum(c["verdict"] == vv for c in cases) for vv in ["program_proved_wrong", "reference_beaten", "inconclusive"]} for p, cases in S["cases"].items()}
for p, cases in S["cases"].items(): S["summary"][p]["cases"] = len(cases); S["summary"][p]["plans_verified_by_forward_simulator"] = sum(c.get("plan_verified", False) for c in cases)
json.dump(S, open(f"{HS}/feasibility_survey.json", "w"), indent=1); print(S["summary"])
