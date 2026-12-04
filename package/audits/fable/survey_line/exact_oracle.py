"""Exhaustive oracle for Survey Line Reconstruction (small n only).
Gap form: g[j] = x[j]-x[j-1]. Op A at j (needs g[j]==0): (0,v)->(v,d). Op B at j (needs g[j+1]==0): (u,0)->(d,u).
Nonzero gap values are never destroyed, so start values and d range over {0} U blueprint gaps of that line.
Round t inspects gap r=n-t+1 on both lines, then at most ONE op across both lines. Final gaps must equal blueprint."""
import itertools
def _line(n, bp):
    dom = sorted(set([0] + bp)); cur = {(g, 0): 0 for g in itertools.product(dom, repeat=n)}
    for t in range(1, n + 1):
        r = n - t + 1; nxt = {}
        for (g, m), s in cur.items():
            s2 = s + g[r - 1]
            def put(ng, nm):
                if nxt.get((ng, nm), -1) < s2: nxt[(ng, nm)] = s2
            put(g, m)
            for j in range(1, n):
                a, b = g[j - 1], g[j]
                for d in dom:
                    if a == 0:
                        ng = list(g); ng[j - 1] = b; ng[j] = d; put(tuple(ng), m | 1 << (t - 1))
                    if b == 0:
                        ng = list(g); ng[j - 1] = d; ng[j] = a; put(tuple(ng), m | 1 << (t - 1))
        cur = nxt
    res = {}
    for (g, m), s in cur.items():
        if g == tuple(bp): res[m] = max(res.get(m, -1), s)
    return res
def solve(n, P):
    gaps = [[row[0]] + [row[j] - row[j - 1] for j in range(1, n)] for row in P]
    a, b = _line(n, gaps[0]), _line(n, gaps[1])
    return max(s1 + s2 for m1, s1 in a.items() for m2, s2 in b.items() if m1 & m2 == 0)
def fmt(n, P):
    return f"{n}\n{' '.join(map(str, P[0]))}\n{' '.join(map(str, P[1]))}\n"
