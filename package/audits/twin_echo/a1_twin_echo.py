#!/usr/bin/env python3
"""A1 Twin Echo Relay replay (the paper's Twin Echo cap family), rebuilt from the construction in the paper's retention-boundary proofs (app:proof).

Runs the archived accepted program (original_gb5QFNc.py, SHA-256 4e7dc1e7...) and the byte-for-byte copy with the
single substitution TOP_K = 200 -> TOP_K = N (edited_TOP_K_N.py) on the ten-member witness family of the proofs, and
compares both against an exact oracle. Usage: python3 -B a1_twin_echo.py [--out FILE] [--decoys 0 1 5 ...]
The results go to FILE (default a1_results.json in the current directory), never next to this script: the shipped
a1_results.json is the record and is compared with a fresh run by the package release checks."""
import subprocess, sys, hashlib, json, itertools, os
H = 10**9
def family(d):
    # fields in input order: S, A, B, C, D, L, R, Q, Z, W
    rows = [(0, 0, 0, 0, 0, 0, H, H, H, 1)]                    # target: A=0, reward 1
    rows += [(0, i, 0, 0, 0, 0, H, H, H, 2) for i in range(1, d+1)]  # decoys: distinct A>=1, reward 2
    rows += [(1, 0, 0, 0, 0, 0, H, H, H, 1)]                    # the only side-1 checkpoint, reward 1
    rows += [(0, 0, 0, 0, 0, 0, 0, H, H, 1000)]                 # final: requires L<=A_h<=R i.e. A_h=0, reward 1000
    return rows
def to_input(rows): return f"{len(rows)}\n" + "\n".join(" ".join(map(str, r)) for r in rows) + "\n"
def oracle(rows):
    """Exact maximum over increasing-index subsequences with alternating sides and the triple constraint
    L_k <= A_h <= R_k, B_j <= Q_k, C_h + D_j <= Z_k for consecutive chosen (h, j, k). DP over the last two chosen."""
    n = len(rows); S=[r[0] for r in rows]; A=[r[1] for r in rows]; B=[r[2] for r in rows]; C=[r[3] for r in rows]; D=[r[4] for r in rows]
    L=[r[5] for r in rows]; R=[r[6] for r in rows]; Q=[r[7] for r in rows]; Z=[r[8] for r in rows]; W=[r[9] for r in rows]
    best = max(W) if n else 0
    pair = {}  # (j,k) -> best total ending with j then k
    for k in range(n):
        for j in range(k):
            if S[j] == S[k]: continue
            v = W[j] + W[k]
            for h in range(j):
                if S[h] == S[j] or (h, j) not in pair: continue
                if L[k] <= A[h] <= R[k] and B[j] <= Q[k] and C[h] + D[j] <= Z[k]:
                    v = max(v, pair[(h, j)] + W[k])
            pair[(j, k)] = v; best = max(best, v)
    return best
def run(prog, inp):
    r = subprocess.run([sys.executable, prog], input=inp, capture_output=True, text=True, timeout=120)
    return int(r.stdout.strip())
if __name__ == "__main__":
    args = sys.argv[1:]
    out = "a1_results.json"
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
    # d = 59, 60, 61 are boundary-neighbour test points below the cap, not counted caps; the cap under test is
    # gb5QFNc's TOP_K = 200, probed at d = 199, 200, 201 (the original is exact below d = 200 and wrong from it)
    decoys = [int(x) for x in args[1:]] if len(args) > 1 and args[0] == "--decoys" else [0, 1, 5, 59, 60, 61, 199, 200, 201, 400]
    here = os.path.dirname(os.path.abspath(__file__))
    print("original sha256:", hashlib.sha256(open(os.path.join(here, "original_gb5QFNc.py"), "rb").read()).hexdigest())
    results = []
    print(f"{'decoys':>7} {'frontier':>9} {'original':>9} {'cap=N':>7} {'oracle':>7}")
    for d in decoys:
        rows = family(d); inp = to_input(rows)
        o = run(os.path.join(here, "original_gb5QFNc.py"), inp); e = run(os.path.join(here, "edited_TOP_K_N.py"), inp); x = oracle(rows)
        results.append(dict(decoys=d, candidates_at_critical_frontier=d+1, original=o, cap_lifted=e, oracle=x))
        print(f"{d:>7} {d+1:>9} {o:>9} {e:>7} {x:>7}")
    json.dump(results, open(out, "w"), indent=1)
    ok = all(r['cap_lifted'] == r['oracle'] == 1002 for r in results) and all((r['original'] == 1002) == (r['decoys'] < 200) for r in results)
    print("Witness family reproduced:", ok)
