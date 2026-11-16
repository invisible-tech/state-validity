#!/usr/bin/env python3
"""Random testing of the five core accepted-but-wrong programs against the expert references.

Instances are generated inside each task's stated constraints, in several regimes per task, and the
program's output is compared with the compiled expert reference. Records every disagreement.
Usage: random_large_n.py OUT.json TASK N_INSTANCES [SEED]
"""
import json, os, random, subprocess, sys, time, tempfile

ROOT = os.environ.get("SSR_PKG", "reproducibility")
REFS = os.environ.get("SSR_REFS", "bundles")
OUT, TASK, N_INST = sys.argv[1], sys.argv[2], int(sys.argv[3])
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 20261007
rng = random.Random(SEED)

def gen_twin_echo():
    sizes = [int(x) for x in os.environ.get("SSR_TE_SIZES", "200,300,500,500,1000,1000,1500,2000").split(",")]
    N = rng.choice(sizes)
    p0 = rng.uniform(0.3, 0.97)
    kab = rng.choice([31, 31, 1000, 10**9])
    tight_z = rng.random() < 0.5
    small_w = rng.random() < 0.3
    rows = []
    for _ in range(N):
        S = 0 if rng.random() < p0 else 1
        A = rng.randint(0, kab); B = rng.randint(0, kab)
        C = rng.randint(0, 10**9); D = rng.randint(0, 10**9)
        L = rng.randint(0, kab); R = L + rng.randint(0, kab) if rng.random() < 0.7 else rng.randint(0, 10**9)
        R = min(R, 10**9)
        Q = rng.randint(0, kab) if rng.random() < 0.6 else rng.randint(0, 10**9)
        Z = rng.randint(0, 10**9) if not tight_z else rng.randint(0, 2 * 10**8)
        W = rng.randint(0, 100) if small_w else rng.randint(0, 10**9)
        rows.append(f"{S} {A} {B} {C} {D} {L} {R} {Q} {Z} {W}")
    return f"{N}\n" + "\n".join(rows) + "\n", {"N": N, "p0": round(p0, 2), "kab": kab, "tight_z": tight_z, "small_w": small_w}

def gen_archive():
    n = rng.choice([8, 12, 16, 20, 22, 22, 22])
    D = rng.choice([1, 3, 10, 50, 1000, 10**6])
    regime = rng.choice(["uniform", "mostly_erased", "two_values"])
    def val():
        if regime == "uniform": return rng.randint(0, D)
        if regime == "mostly_erased": return D if rng.random() < 0.6 else rng.randint(0, D)
        return rng.choice([0, D]) if rng.random() < 0.7 else rng.randint(0, D)
    c = [[val() for _ in range(n)] for _ in range(2)]
    return f"{n}\n{D}\n" + " ".join(map(str, c[0])) + "\n" + " ".join(map(str, c[1])) + "\n", {"n": n, "D": D, "regime": regime}

def gen_survey():
    n = rng.choice([6, 10, 14, 18, 20, 20, 20])
    step_max = rng.choice([1, 3, 10, 100, 10**6])
    P = []
    for _ in range(2):
        x = 0; row = []
        for j in range(n):
            x += rng.randint(0, step_max)
            x = min(x, 2 * 10**7)
            row.append(x)
        P.append(row)
    return f"{n}\n" + " ".join(map(str, P[0])) + "\n" + " ".join(map(str, P[1])) + "\n", {"n": n, "step_max": step_max}


def gen_land():
    # The Mysterious Land: n artifacts, m group lengths summing to n; the shipped solution is exponential in the number of
    # distinct lengths, so m is kept at 22-23 and n moderate.
    m = int(os.environ.get("SSR_LAND_M", "22"))
    if os.environ.get("SSR_LAND_DISTINCT", "1") == "1":
        # The fallbacks are gated on the exhaustive state space S = prod(count_L + 1) over DISTINCT lengths, not on m:
        # PqUjJqN falls back above S = 4,000,000 and cXtWhNz above 3,000,000, so the lengths must be pairwise distinct
        # (S = 2^m; 2^22 = 4,194,304). The earlier run (rt_land_run1_repeated_lengths.json) had repeated lengths and did not
        # reach the fallbacks.
        lens = rng.sample(range(1, m + 9), m)
    else:
        lens = [rng.randint(1, 20) for _ in range(m)]
    n = sum(lens)
    vmax = rng.choice([5, 20, 100])
    a = [rng.randint(1, vmax) for _ in range(n)]
    rng.shuffle(lens)
    return f"{n}\n{m}\n" + "\n".join(map(str, a)) + "\n" + "\n".join(map(str, lens)) + "\n", {"n": n, "m": m, "vmax": vmax}

def gen_ember():
    # Ember and Fuse: N modules, pre-ignite S; regimes above the fallback thresholds (N=22,S=11: 705,432 subsets;
    # N=25,S=12: 5,200,300), matching audit A11's instance shapes.
    # Non-negative H and D as in the paper's witness: with negative D the statement's "H % (D+1)" has
    # language-dependent semantics (Python vs C++), which is a contract question, not a state question.
    N, S = rng.choice([(18, 9), (22, 11), (22, 11), (25, 12)])
    H = [rng.randint(0, 100) for _ in range(N)]
    Dv = [rng.randint(0, 100) for _ in range(N)]
    G = [rng.randint(0, 6) for _ in range(N)]
    body = "\n".join(map(str, H + Dv + G))
    return f"{N}\n{S}\n{body}\n", {"N": N, "S": S}

def gen_swap():
    # Swap Values On Tree: n nodes, n-1 edges, K swaps; random tree; z2q3JRk's root budget binds when n > 300.
    n = rng.choice([600, 1000, 1800, 1800, 3000])
    K = rng.choice([1, 2, 3])
    vals = list(range(1, n + 1)); rng.shuffle(vals)
    shape = rng.choice(["random", "caterpillar", "broom"])
    U = []; V = []
    for i in range(2, n + 1):
        if shape == "random": par = rng.randint(1, i - 1)
        elif shape == "caterpillar": par = i - 1 if rng.random() < 0.6 else rng.randint(max(1, i - 5), i - 1)
        else: par = i - 1 if i <= n // 2 else rng.randint(1, n // 2)
        U.append(par); V.append(i)
    return f"{n} {n-1} {K}\n" + " ".join(map(str, vals)) + "\n" + " ".join(map(str, U)) + "\n" + " ".join(map(str, V)) + "\n", {"n": n, "K": K, "shape": shape}


def gen_genetic():
    # Genetic Research: N subjects in a tree, trait masks over T traits; 4qqE6mP caps its frontier at 4,096 masks,
    # so T >= 13 is needed for the cap to be reachable. Random masks with few bits keep the reference (O(N 2^T)) fast.
    N = rng.choice([100, 200, 400, 600])
    T = rng.choice([13, 14, 15, 16])
    bonus = rng.choice([1, 5, 10, 50])
    R = [rng.randint(1, 100) for _ in range(N)]
    bits = rng.choice([1, 2, 3])
    E = []
    for _ in range(N):
        m = 0
        for _ in range(bits): m |= 1 << rng.randrange(T)
        if rng.random() < 0.3: m = 0
        E.append(m)
    shape = rng.choice(["random", "path", "star", "binary"])
    edges = []
    for i in range(2, N + 1):
        if shape == "random": par = rng.randint(1, i - 1)
        elif shape == "path": par = i - 1
        elif shape == "star": par = 1 if rng.random() < 0.7 else rng.randint(1, i - 1)
        else: par = i // 2
        edges.append((par, i))
    body = f"{N}\n" + "\n".join(map(str, R)) + "\n" + "\n".join(map(str, E)) + "\n" + f"{N-1}\n" + "\n".join(f"{u} {v}" for u, v in edges) + f"\n{T} {bonus}\n"
    return body, {"N": N, "T": T, "bits": bits, "shape": shape, "bonus": bonus}

def ref_bin(task):
    """Compile <SSR_REFS>/<task>/solution.cpp with g++ -O2 (cached as ref_bin next to it)."""
    exe = os.path.join(REFS, task, "ref_bin"); src = os.path.join(REFS, task, "solution.cpp")
    if not os.path.exists(exe):
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, src], check=True)
    return exe

TASKS = {
    "twin_echo": (gen_twin_echo, ref_bin("twin_echo"),
                  [("gb5QFNc", f"{ROOT}/audits/A1_twin_echo/original_gb5QFNc.py"),
                   ("8QPVLV2", f"{ROOT}/audits/A1_twin_echo/original_8QPVLV2.py")]),
    "archive": (gen_archive, ref_bin("archive"),
                [("QbzoN8J", f"{ROOT}/snapshots/diag/wecp_twin_archive_audit__QbzoN8J.py")]),
    "genetic": (gen_genetic, ref_bin("genetic"),
                [("4qqE6mP", f"{ROOT}/cases/cases/genetic/accepted.py")]),
    "land": (gen_land, ref_bin("land"),
             [("PqUjJqN", f"{ROOT}/cases/cases/land/accepted.py"),
              ("cXtWhNz", f"{ROOT}/snapshots/c219/wecp_the_mysterious_land_036ebdf__cXtWhNz.py")]),
    "ember": (gen_ember, ref_bin("ember"),
              [("R6DG7sj", f"{ROOT}/cases/cases/ember/accepted.py"),
               ("4RiBrgW", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__4RiBrgW.py"),
               ("PTz8NHw", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__PTz8NHw.py"),
               ("BJ5KRJ3", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__BJ5KRJ3.py"),
               ("6gSzpfg", f"{ROOT}/snapshots/c219/wecp_ember_and_fuse_ed5f3558__6gSzpfg.py")]),
    "swap": (gen_swap, ref_bin("swap"),
             [("z2q3JRk", f"{ROOT}/cases/cases/swap/accepted.py")]),
    "survey": (gen_survey, ref_bin("survey"),
               [("anngWGr", f"{ROOT}/snapshots/diag/wecp_survey_line_reconstruction__anngWGr.py"),
                ("6DNda5T", f"{ROOT}/snapshots/diag/wecp_survey_line_reconstruction__6DNda5T.py")]),
}

gen, ref, progs = TASKS[TASK]
res = {p: {"instances": 0, "agree": 0, "disagree": 0, "timeout": 0, "error": 0, "disagreements": []} for p, _ in progs}
t_start = time.time()
for k in range(N_INST):
    text, meta = gen()
    with tempfile.NamedTemporaryFile("w", suffix=".in", delete=False) as f:
        f.write(text); path = f.name
    try:
        r = subprocess.run([ref], stdin=open(path, "rb"), capture_output=True, timeout=float(os.environ.get("SSR_REF_LIMIT", "60")))
        expected = r.stdout.decode().split()
        if r.returncode != 0 or not expected:   # the reference crashed (e.g. failed allocation): record it, never compare against it
            res.setdefault("_reference_failures", []).append({"k": k, "meta": meta, "returncode": r.returncode})
            keep = os.path.join(os.environ.get("SSR_OUTDIR", "."), f"reffail_{TASK}_{k}.in"); import shutil; shutil.copy(path, keep)
            if path and os.path.exists(path): os.remove(path)
            continue
    except subprocess.TimeoutExpired:
        res.setdefault("_reference_timeouts", []).append({"k": k, "meta": meta})
        if path and os.path.exists(path): os.remove(path)
        continue
    for label, prog in progs:
        try:
            rr = subprocess.run([sys.executable, "-I", prog], stdin=open(path, "rb"), capture_output=True, timeout=30)
            got = rr.stdout.decode(errors="replace").split()
            res[label]["instances"] += 1
            if rr.returncode != 0:
                res[label]["error"] += 1
            elif got == expected:
                res[label]["agree"] += 1
            else:
                res[label]["disagree"] += 1
                if True:   # every disagreeing input is saved (earlier runs kept only the first 20 per program)
                    keep = os.path.join(os.environ.get("SSR_OUTDIR", "."), f"disagree_{TASK}_{label}_{k}.in")
                    import shutil; shutil.copy(path, keep)
                    res[label]["disagreements"].append({"k": k, "meta": meta, "expected": expected[:3], "got": got[:3], "file": keep})
        except subprocess.TimeoutExpired:
            res[label]["instances"] += 1; res[label]["timeout"] += 1
    if path and os.path.exists(path): os.remove(path)
    if (k + 1) % 50 == 0:
        print(TASK, k + 1, {p: (v["agree"], v["disagree"], v["timeout"]) for p, v in res.items() if not p.startswith("_")}, "ref_timeouts", len(res.get("_reference_timeouts", [])), f"{time.time()-t_start:.0f}s", flush=True)
        json.dump({"task": TASK, "seed": SEED, "results": res}, open(OUT, "w"), indent=1)
json.dump({"task": TASK, "seed": SEED, "results": res}, open(OUT, "w"), indent=1)
print("done", TASK, {p: (v["agree"], v["disagree"], v["timeout"]) for p, v in res.items() if not p.startswith("_")}, "ref_timeouts", len(res.get("_reference_timeouts", [])))
