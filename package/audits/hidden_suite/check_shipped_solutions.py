#!/usr/bin/env python3
"""Cross-check the five cohort tasks' human-written solutions (hidden_suites/<task>/solution.cpp) against
brute force or the package's exhaustive oracles on random small instances, and run each on the paper's witness.

Environment: SSR_PKG (package root), SSR_BUNDLES (hidden_suites layout with <task>/solution.cpp).
Writes shipped_solutions_check.json.
"""
import json, os, random, subprocess, sys, tempfile

PKG = os.environ.get("SSR_PKG", "reproducibility"); BND = os.environ.get("SSR_BUNDLES", "bundles")
HC = f"{PKG}/cases"; OUT = sys.argv[1] if len(sys.argv) > 1 else "shipped_solutions_check.json"
tmp = tempfile.mkdtemp()

def build(src, name):
    exe = os.path.join(tmp, name); subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, src], check=True); return exe
def run(cmd, inp, limit=120):
    try:
        r = subprocess.run(cmd, input=inp.encode(), capture_output=True, timeout=limit)
        return r.stdout.decode().split()[:1], r.returncode
    except subprocess.TimeoutExpired:
        return ["timeout"], -1

ship = {t: build(f"{BND}/{t}/solution.cpp", f"ship_{t}") for t in ["genetic", "school", "land", "swap", "ember"]}
o_exact = build(f"{HC}/oracles/exact.cpp", "o_exact"); o_swap = build(f"{HC}/oracles/swap.cpp", "o_swap"); o_ember = build(f"{HC}/oracles/ember.cpp", "o_ember")
rng = random.Random(5); out = {}

# Genetic Research: brute force over independent sets (N <= 12)
def brute_genetic(N, R, E, edges, T, bonus):
    adj = [set() for _ in range(N + 1)]
    for u, v in edges: adj[u].add(v); adj[v].add(u)
    best = 0
    for mask in range(1 << N):
        sel = [i + 1 for i in range(N) if mask >> i & 1]
        if any(v in adj[u] for u in sel for v in sel if v > u): continue
        m = 0; val = 0
        for u in sel: m |= E[u - 1]; val += R[u - 1]
        best = max(best, val + bin(m).count("1") * bonus)
    return best
st = {"instances": 0, "solution_wrong": 0, "program_wrong": 0, "examples": []}
prog = f"{HC}/cases/genetic/accepted.py"
for it in range(300):
    N = rng.randint(2, 12); T = rng.randint(2, 6); bonus = rng.choice([1, 5, 50])
    R = [rng.randint(1, 20) for _ in range(N)]
    E = []
    for _ in range(N):
        m = 0
        for _ in range(rng.randint(0, 2)): m |= 1 << rng.randrange(T)
        E.append(m)
    edges = [(rng.randint(1, i - 1), i) for i in range(2, N + 1)]
    inp = f"{N}\n" + "\n".join(map(str, R)) + "\n" + "\n".join(map(str, E)) + f"\n{N-1}\n" + "\n".join(f"{u} {v}" for u, v in edges) + f"\n{T} {bonus}\n"
    b = str(brute_genetic(N, R, E, edges, T, bonus))
    r, _ = run([ship["genetic"]], inp); p, _ = run([sys.executable, "-I", prog], inp)
    st["instances"] += 1
    if r != [b]:
        st["solution_wrong"] += 1
        if len(st["examples"]) < 5: st["examples"].append({"N": N, "T": T, "bonus": bonus, "brute": b, "solution": r, "program": p})
    if p != [b]: st["program_wrong"] += 1
out["genetic_vs_brute_force"] = st

# School Manager: shipped (within its compiled-in bound of 10 stops) vs Held-Karp oracle per bus
st = {"instances": 0, "mismatch": 0}
for it in range(200):
    N = rng.randint(1, 3); M = rng.randint(1, 10)
    xs = [[rng.randint(-50, 50) for _ in range(M)] for _ in range(N)]; ys = [[rng.randint(-50, 50) for _ in range(M)] for _ in range(N)]
    inp = f"{N}\n{M}\n" + "\n".join(str(v) for row in xs for v in row) + "\n" + "\n".join(str(v) for row in ys for v in row) + "\n"
    r, _ = run([ship["school"]], inp)
    tot = 0
    for b in range(N):
        o, _ = run([o_exact, "school"], f"{M}\n" + " ".join(map(str, xs[b])) + "\n" + " ".join(map(str, ys[b])) + "\n"); tot += int(o[0])
    st["instances"] += 1; st["mismatch"] += (r != [str(tot)])
out["school_vs_heldkarp_M_le_10"] = st

# Swap Values: shipped vs exhaustive path oracle on small trees
st = {"instances": 0, "mismatch": 0}
for it in range(200):
    n = rng.randint(2, 9); K = rng.randint(1, 3); vals = list(range(1, n + 1)); rng.shuffle(vals)
    U = [rng.randint(1, i - 1) for i in range(2, n + 1)]; V = list(range(2, n + 1))
    inp = f"{n} {n-1} {K}\n" + " ".join(map(str, vals)) + "\n" + " ".join(map(str, U)) + "\n" + " ".join(map(str, V)) + "\n"
    a, _ = run([ship["swap"]], inp); b, _ = run([o_swap], inp); st["instances"] += 1; st["mismatch"] += (a != b)
out["swap_vs_exhaustive_oracle"] = st

# The Mysterious Land: shipped vs subset-DP oracle on small instances
st = {"instances": 0, "mismatch": 0}
for it in range(200):
    m = rng.randint(1, 6); lens = [rng.randint(1, 4) for _ in range(m)]; n = sum(lens); a = [rng.randint(1, 5) for _ in range(n)]
    inp = f"{n}\n{m}\n" + "\n".join(map(str, a)) + "\n" + "\n".join(map(str, lens)) + "\n"
    x, _ = run([ship["land"]], inp); y, _ = run([o_exact, "land"], inp); st["instances"] += 1; st["mismatch"] += (x != y)
out["land_vs_subsetdp_oracle"] = st

# Ember and Fuse: shipped vs exhaustive oracle (non-negative values)
st = {"instances": 0, "mismatch": 0}
for it in range(100):
    N = rng.randint(3, 9); S = rng.randint(0, N)
    H = [rng.randint(0, 100) for _ in range(N)]; D = [rng.randint(0, 100) for _ in range(N)]; G = [rng.randint(0, 6) for _ in range(N)]
    inp = f"{N}\n{S}\n" + "\n".join(map(str, H + D + G)) + "\n"
    x, _ = run([ship["ember"]], inp); y, _ = run([o_ember], inp); st["instances"] += 1; st["mismatch"] += (x != y)
out["ember_vs_exhaustive_oracle"] = st

# Witnesses
import time
wit = {}
for t, f, exp in [("genetic", "witness.in", "1156"), ("school", "witness.in", "415"), ("land", "witness.in", "388"), ("swap", "witness.in", "31383"), ("ember", "witness.in", "39375")]:
    w = open(f"{HC}/cases/{t}/{f}").read(); t0 = time.time(); r, rc = run([ship[t]], w, limit=300)
    wit[t] = {"solution_output": r, "expected": exp, "seconds": round(time.time() - t0, 2), "rc": rc}
out["witnesses"] = wit
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
