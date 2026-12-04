import json, os, random, importlib.util, sys
HS='.'
spec = importlib.util.spec_from_file_location("v", f"{HS}/verify_plan.py"); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
def regen(task, seed, count):
    ns = {"rng": random.Random(seed), "os": os, "random": random}; exec(gen_src, ns)
    g = ns["gen_archive"] if task == "archive" else ns["gen_survey"]; return [g()[0] for _ in range(count)]
jobs = [("archive", 516, "1000000"), ("survey", 88, "1000000"), ("survey", 333, "400000"), ("survey", 512, "400000")]
A = json.load(open(f"{HS}/feasibility_archive.json")); S = json.load(open(f"{HS}/feasibility_survey.json"))
TA = regen("archive", A["seed"], 3000); TS = regen("survey", S["seed"], 800)
for task, k, w in jobs:
    text = (TA if task == "archive" else TS)[k]; val, fw = v.check(task, text, w)
    cases = A["cases"] if task == "archive" else S["cases"]["6DNda5T"]
    c = [c for c in cases if c["k"] == k][0]; c["beam_width"] = int(w); c["plan_verified"] = (val == fw)
    if task == "archive":
        c["plan_cost"] = val; c["verdict"] = "program_proved_wrong" if val <= c["reference"] else "inconclusive"
        if val < c["reference"]: c["verdict"] = "reference_beaten"
    else:
        c["plan_score"] = val; c["verdict"] = "program_proved_wrong" if val >= c["reference"] else "inconclusive"
        if val > c["reference"]: c["verdict"] = "reference_beaten"
    print(task, k, c["reference"], c["program"], val, fw, c["verdict"], flush=True)
A["summary"] = {vv: sum(c["verdict"] == vv for c in A["cases"]) for vv in ["program_proved_wrong", "reference_beaten", "inconclusive"]}
A["summary"]["cases"] = len(A["cases"]); A["summary"]["plans_verified_by_forward_simulator"] = sum(c.get("plan_verified", False) for c in A["cases"])
S["summary"] = {p: {vv: sum(c["verdict"] == vv for c in cs) for vv in ["program_proved_wrong", "reference_beaten", "inconclusive"]} for p, cs in S["cases"].items()}
for p, cs in S["cases"].items(): S["summary"][p]["cases"] = len(cs); S["summary"][p]["plans_verified_by_forward_simulator"] = sum(c.get("plan_verified", False) for c in cs)
json.dump(A, open(f"{HS}/feasibility_archive.json", "w"), indent=1); json.dump(S, open(f"{HS}/feasibility_survey.json", "w"), indent=1)
print(A["summary"], S["summary"])
