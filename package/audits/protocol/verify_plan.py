#!/usr/bin/env python3
"""Forward simulators written directly from the three task statements, used to verify the plans produced by the
plan constructor (archive_feasible_plan) independently of the reduction that produced them.

  archive(n, D, c, plan)  Twin Archive Audit: before inspection t, at most one migration (bank b, adjacent slots
                          j, j+1: swap, then erase exactly one of the two, penalty D); pay slot t in both banks.
  belt(n, a, plan)        Paired Belt Scoring: on turn t at most one operation (belt b, swap adjacent crates, set
                          one of the two to 0); then score column t.
  survey(n, P, plan)      Survey Line Reconstruction: markers x[b][0..n], x[b][0]=0; round t inspects interval
                          r=n-t+1 on both lines (score x[r]-x[r-1]), then at most one operation A or B with an
                          expansion d in [0,1e6]; final positions must equal the blueprint P. The reverse-time plan
                          is converted to a start arrangement and a forward operation sequence first.
A plan is a list over rounds t=0..n-1 of None or (b, j, e) with e=0 erase the block now at j, e=1 the one at j+1.
Usage: verify_plan.py TASK < instance  (runs the constructor, then the forward simulator; prints both values).
"""
import subprocess, sys, os
HS = os.environ.get("SSR_HS", os.path.dirname(os.path.abspath(__file__))); M = 10**6

def construct(tinp, width="40000"):
    out = subprocess.run([f"{HS}/archive_feasible_plan", width, "plan"], input=tinp.encode(), capture_output=True, timeout=900).stdout.decode().split("\n")
    cost = int(out[0]); plan = []
    for line in out[1:]:
        f = line.split()
        if not f: continue
        plan.append(None if f[1] == "-" else (int(f[1]), int(f[2]), int(f[3])))
    return cost, plan

def archive(n, D, c, plan):
    c = [list(c[0]), list(c[1])]; total = 0
    for t in range(n):
        mv = plan[t]
        if mv is not None:
            b, j, e = mv; assert 0 <= j < n - 1
            c[b][j], c[b][j + 1] = c[b][j + 1], c[b][j]
            c[b][j + e] = D
        total += c[0][t] + c[1][t]
    return total

def belt(n, a, plan):
    a = [list(a[0]), list(a[1])]; total = 0
    for t in range(n):
        mv = plan[t]
        if mv is not None:
            b, j, e = mv; assert 0 <= j < n - 1
            a[b][j], a[b][j + 1] = a[b][j + 1], a[b][j]
            a[b][j + e] = 0
        total += a[0][t] + a[1][t]
    return total

def survey(n, P, plan):
    """plan is the reverse-time plan on the gap representation (erased value 0). Reverse step s=1..n (plan[s-1])
    undoes forward round n-s+1. Build the start arrangement by applying the reverse plan to the blueprint gaps,
    recording the discarded value d of each step; then simulate forward from the statement's rules."""
    gaps = [[row[0]] + [row[j] - row[j - 1] for j in range(1, n)] for row in P]
    g = [list(gaps[0]), list(gaps[1])]; fwd = {}  # forward round -> (line, op, statement index j, d)
    for s in range(1, n + 1):
        mv = plan[s - 1]
        if mv is None: continue
        b, k, e = mv; x, y = g[b][k], g[b][k + 1]
        if e == 0:   # (a, d) -> (0, a): a moved right, left erased; discarded d = y. Forward: op A at j=k+1 with d
            fwd[n - s + 1] = (b, "A", k + 1, y); g[b][k], g[b][k + 1] = 0, x
        else:        # (d, a) -> (a, 0): a moved left, right erased; discarded d = x. Forward: op B at j=k+1 with d
            fwd[n - s + 1] = (b, "B", k + 1, x); g[b][k], g[b][k + 1] = y, 0
    # start arrangement: positions from gaps; must be valid
    x = [[0] * (n + 1) for _ in range(2)]
    for b in range(2):
        for j in range(1, n + 1): x[b][j] = x[b][j - 1] + g[b][j - 1]
    def valid(xx):
        return all(0 <= xx[j] - xx[j - 1] <= M for j in range(1, n + 1)) and xx[0] == 0
    assert valid(x[0]) and valid(x[1]), "invalid start arrangement"
    score = 0
    for t in range(1, n + 1):
        r = n - t + 1
        score += (x[0][r] - x[0][r - 1]) + (x[1][r] - x[1][r - 1])
        if t in fwd:
            b, op, j, d = fwd[t]; assert 1 <= j < n and 0 <= d <= M, "illegal operation"
            xb = x[b]
            if op == "A":
                assert xb[j] == xb[j - 1], "A requires x[j] = x[j-1]"
                new = list(xb); new[j] = xb[j + 1]
                for k in range(j + 1, n + 1): new[k] = xb[k] + d
            else:
                assert xb[j] == xb[j + 1], "B requires x[j] = x[j+1]"
                new = list(xb); new[j] = xb[j - 1] + d
                for k in range(j + 1, n + 1): new[k] = xb[k] + d
            assert valid(new), "positions invalid after operation"
            x[b] = new
    assert x[0][1:] == list(P[0]) and x[1][1:] == list(P[1]), "final positions differ from the blueprint"
    return score

def check(task, text, width="40000"):
    """Returns (constructor value in the task's own units, forward-verified value). They must be equal."""
    lines = text.strip().split("\n"); n = int(lines[0])
    if task == "archive":
        D = int(lines[1]); c = [list(map(int, lines[2].split())), list(map(int, lines[3].split()))]
        cost, plan = construct(text, width); return cost, archive(n, D, c, plan)
    rows = [list(map(int, lines[1].split())), list(map(int, lines[2].split()))]
    if task == "belt":
        tinp = f"{n}\n{M}\n" + " ".join(str(M - v) for v in rows[0]) + "\n" + " ".join(str(M - v) for v in rows[1]) + "\n"
        cost, plan = construct(tinp, width); return 2 * n * M - cost, belt(n, rows, plan)
    if task == "survey":
        L = [[r[0]] + [r[j] - r[j - 1] for j in range(1, n)] for r in rows]
        tinp = f"{n}\n{M}\n" + " ".join(str(M - v) for v in L[0]) + "\n" + " ".join(str(M - v) for v in L[1]) + "\n"
        cost, plan = construct(tinp, width); return 2 * n * M - cost, survey(n, rows, plan)

if __name__ == "__main__":
    task = sys.argv[1]; text = sys.stdin.read(); v, w = check(task, text, sys.argv[2] if len(sys.argv) > 2 else "40000")
    print(v, w, "OK" if v == w else "MISMATCH")
