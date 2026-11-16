#!/usr/bin/env python3
"""Runtime of the repaired Mysterious Land program (PqUjJqN with its admission threshold lifted) against the
original and the task's own solution: on every hidden case and on random instances at m = 22 and m = 23 (the
regime where the original's fallback runs). Writes land_timing.json. Environment: SSR_HS, SSR_PKG, SSR_REFS."""
import glob, json, os, random, subprocess, sys, time
HS = os.environ.get("SSR_HS", "."); PKG = os.environ.get("SSR_PKG", "reproducibility")
BND = os.environ.get("SSR_REFS", "bundles")
src = open(f"{HS}/random_large_n.py").read(); gen_src = src[src.index("def gen_twin_echo"):src.index("def ref_bin")]
progs = {"original": f"{PKG}/cases/cases/land/accepted.py", "repaired": f"{PKG}/cases/cases/land/intervention.py"}
ref = f"{BND}/land/ref_bin"
def run(cmd, text, limit=300):
    t0 = time.time()
    try:
        r = subprocess.run(cmd, input=text.encode(), capture_output=True, timeout=limit); return r.stdout.decode().split()[:1], round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return ["timeout"], limit
out = {"hidden": [], "random": []}
for c in sorted(glob.glob(f"{BND}/land/input/*.txt")):
    text = open(c).read(); exp = open(c.replace("/input/", "/output/").replace("input", "output")).read().split()[:1]
    lines = text.split(); n, m = int(lines[0]), int(lines[1])
    rec = {"case": os.path.basename(c), "n": n, "m": m, "expected": exp}
    for k, p in progs.items(): o, s = run([sys.executable, "-I", p], text); rec[k] = {"out": o, "seconds": s, "ok": o == exp}
    o, s = run([ref], text); rec["reference"] = {"out": o, "seconds": s}
    out["hidden"].append(rec); print(json.dumps(rec), flush=True)
for m in (22, 23):
    os.environ["SSR_LAND_M"] = str(m); ns = {"rng": random.Random(100 + m), "os": os, "random": random}; exec(gen_src, ns)
    for k in range(5):
        text, meta = ns["gen_land"](); rec = {"meta": meta}
        o, s = run([ref], text); rec["reference"] = {"out": o, "seconds": s}
        for kk, p in progs.items(): oo, ss = run([sys.executable, "-I", p], text); rec[kk] = {"out": oo, "seconds": ss, "agree": oo == o}
        out["random"].append(rec); print(json.dumps(rec), flush=True)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "land_timing.json", "w"), indent=1)
