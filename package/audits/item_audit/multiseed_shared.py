#!/usr/bin/env python3
"""Detection variability of random testing at the stated limits on the shared game: several seeds, R instances each,
for the four wrong accepted programs on Twin Archive Audit and Survey Line Reconstruction. Also the expected
detection at R from the large-run rates (1 - (1-p)^R). Writes multiseed_shared.json.
Environment: SSR_SEEDS (default 5), SSR_R (default 150)."""
import json, os, random, subprocess, sys, time
HS = "."; PKG = "reproducibility"; BND = "bundles"
SEEDS = int(os.environ.get("SSR_SEEDS", "5")); R = int(os.environ.get("SSR_R", "150"))
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
PROGS = {"archive": {"QbzoN8J": f"{PKG}/snapshots/diag/wecp_twin_archive_audit__QbzoN8J.py"},
         "survey": {"anngWGr": f"{PKG}/snapshots/diag/wecp_survey_line_reconstruction__anngWGr.py",
                    "6DNda5T": f"{PKG}/snapshots/diag/wecp_survey_line_reconstruction__6DNda5T.py",
                    "ZuFaWR3": f"{PKG}/snapshots/fable_reruns/wecp_survey_line_reconstruction__ZuFaWR3.py"}}
out = {"R": R, "seeds": SEEDS, "runs": {}}
for task, progs in PROGS.items():
    ref = f"{BND}/{task}/ref_bin"
    for seed in range(1, SEEDS + 1):
        ns = {"rng": random.Random(1000 + seed), "os": os, "random": random}; exec(gen_src, ns); gen = ns["gen_archive" if task == "archive" else "gen_survey"]
        counts = {p: 0 for p in progs}; first = {p: None for p in progs}
        for k in range(R):
            text, meta = gen(); e = subprocess.run([ref], input=text.encode(), capture_output=True, timeout=60).stdout.split()[:1]
            for p, path in progs.items():
                o = subprocess.run([sys.executable, "-I", path], input=text.encode(), capture_output=True, timeout=60).stdout.split()[:1]
                if o != e:
                    counts[p] += 1
                    if first[p] is None: first[p] = k + 1
        for p in progs:
            out["runs"].setdefault(p, []).append({"seed": 1000 + seed, "disagree": counts[p], "first_catch_at": first[p]})
        print(task, seed, counts, first, flush=True)
        json.dump(out, open(f"{HS}/multiseed_shared.json", "w"), indent=1)
# expected detection at R from the large runs
rates = {"gb5QFNc": 1 / 600, "8QPVLV2": 1 / 600, "QbzoN8J": 54 / 3000, "anngWGr": 1 / 800, "6DNda5T": 95 / 800}
ms = {p: sum(r["disagree"] for r in rs) / (len(rs) * R) for p, rs in out["runs"].items()}
rates["ZuFaWR3"] = ms["ZuFaWR3"]
out["expected_detection_at_R"] = {p: {"rate": r, "p_detect": 1 - (1 - r) ** R} for p, r in rates.items()}
out["multiseed_rate"] = ms
json.dump(out, open(f"{HS}/multiseed_shared.json", "w"), indent=1); print(json.dumps(out["expected_detection_at_R"], indent=1))
