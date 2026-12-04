#!/usr/bin/env python3
"""The two accepted exact Opus Twin Echo programs (Q8cATdf, y3XGSfn) on the same random two-sided instances at
N in {10^4, 5*10^4, 10^5} used for audits/item_audit/rt_twin_big.json (seed 7, 24 instances). Each program gets 120 s; agreement is against the reference where it finished.
Writes opus_big_twin.json.
"""
import json, os, random, subprocess, sys, time
HS = os.environ.get("SSR_HS", "."); PKG = os.environ.get("SSR_PKG", "reproducibility")
REF = os.environ.get("SSR_REFS", "bundles") + "/twin_echo/ref_bin"
os.environ["SSR_TE_SIZES"] = "10000,50000,100000"
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
ns = {"rng": random.Random(7), "os": os, "random": random}; exec(gen_src, ns)
progs = {p: f"{PKG}/snapshots/diag/wecp_twin_echo_relay__{p}.py" for p in ["Q8cATdf", "y3XGSfn"]}
out = {"instances": [], "programs": {p: {"agree": 0, "disagree": 0, "timeout_120s": 0, "over_30s": 0, "error": 0, "seconds": []} for p in progs}}
def run(cmd, text, limit):
    t0 = time.time()
    try:
        r = subprocess.run(cmd, input=text.encode(), capture_output=True, timeout=limit)
        return r.stdout.decode().split()[:1], round(time.time() - t0, 1), r.returncode
    except subprocess.TimeoutExpired:
        return ["timeout"], limit, -1
for k in range(24):
    text, meta = ns["gen_twin_echo"]()
    ref, rsec, _ = run([REF], text, 60)
    rec = {"k": k, "meta": meta, "reference": ref, "reference_seconds": rsec, "programs": {}}
    for p, path in progs.items():
        o, sec, rc = run([sys.executable, "-I", path], text, 120)
        st = out["programs"][p]; st["seconds"].append(sec)
        if o == ["timeout"]: st["timeout_120s"] += 1
        elif rc != 0 or not o: st["error"] += 1
        else:
            if sec > 30: st["over_30s"] += 1
            if ref != ["timeout"]:
                if o == ref: st["agree"] += 1
                else: st["disagree"] += 1
        rec["programs"][p] = {"out": o, "seconds": sec}
    out["instances"].append(rec); print(json.dumps(rec), flush=True)
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "opus_big_twin.json", "w"), indent=1)
