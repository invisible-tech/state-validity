import sys

NEG = float('-inf')


def solve(n: int, P: list) -> int:
    """
    Work in gap space: q[b][k] = x[b][k] - x[b][k-1] (k = 1..n, x[b][0] = 0).

    Operation A at j (needs gap[j] == 0):  (0, g) -> (g, d)   [value g hops left]
    Operation B at j (needs gap[j+1] == 0): (g, 0) -> (d, g)  [value g hops right]

    So nonzero gap values ("tokens") are never destroyed - they only move through
    zero gaps, one step per operation, while every operation may create one fresh
    value d.  Hence every nonzero value ever present equals some blueprint gap and
    must finish at its blueprint slot ("home"); token order on a line is preserved.

    The inspection sweeps slots n, n-1, ..., 1 (round t measures slot n-t+1 on both
    lines).  A token is measured on a contiguous range of slots only while co-moving
    left in lock-step with the sweep (one op per round), because it can never catch
    the sweep after falling behind.

    Model per line: choose disjoint intervals [a, a'] (left to right) with assigned
    token homes strictly increasing, token of home s measured (value q[s]) on every
    slot of its interval.  Costs:
      * forced op-slots {a+1..a'} (co-move steps; op-slot j = the op performed in
        round n-j+1, right after slot j is measured) - globally at most one op per
        op-slot across both lines;
      * |s - a| "flexible" ops (post-run travel to home) payable at any free
        op-slots <= a (pooled debt).
    Slots not covered by any interval measure 0.  Score = sum |I| * q[home].
    Uncovered blueprint values are created for free by drops (the d of each op).

    DP over slots j = n..1 with state (debt, h1, h2, act1, act2):
      h_b = home of line b's most recent interval (future homes must be smaller);
      act_b = 1 iff line b's token (home h_b) has just co-moved into slot j.
    Three phases per slot: line-0 decision, line-1 decision (at most one line may
    co-move, i.e. consume op-slot j), then op-slot resolution (pay debt / idle).
    Verified against exhaustive brute force of the actual process for small n.
    """
    q = [
        [P[0][0]] + [P[0][i] - P[0][i - 1] for i in range(1, n)],
        [P[1][0]] + [P[1][i] - P[1][i - 1] for i in range(1, n)],
    ]

    cur = {(0, n + 1, n + 1, 0, 0): 0}
    for j in range(n, 0, -1):
        canct = j > 1
        # phase 1: line 0 options
        mid = {}
        q0 = q[0]
        for (debt, h1, h2, a1, a2), v in cur.items():
            if a1:
                s = h1
                w = v + q0[s - 1]
                if canct:
                    k = (debt, s, h2, 1, a2)
                    if mid.get(k, NEG) < w: mid[k] = w
                nd = debt + (s - j if s >= j else j - s)
                if nd <= j:
                    k = (nd, s, h2, 0, a2)
                    if mid.get(k, NEG) < w: mid[k] = w
            else:
                k = (debt, h1, h2, 0, a2)
                if mid.get(k, NEG) < v: mid[k] = v
                for s in range(1, min(h1, n + 1)):
                    val = q0[s - 1]
                    if val == 0:
                        continue
                    w = v + val
                    if canct:
                        k = (debt, s, h2, 1, a2)
                        if mid.get(k, NEG) < w: mid[k] = w
                    nd = debt + (s - j if s >= j else j - s)
                    if nd <= j:
                        k = (nd, s, h2, 0, a2)
                        if mid.get(k, NEG) < w: mid[k] = w
        # phase 2: line 1 options (c1 = line0 continues, occupying op-slot j)
        post = {}
        q1_ = q[1]
        for (debt, h1, h2, c1, a2), v in mid.items():
            if a2:
                s = h2
                w = v + q1_[s - 1]
                if canct and not c1:
                    k = (debt, h1, s, c1, 1)
                    if post.get(k, NEG) < w: post[k] = w
                nd = debt + (s - j if s >= j else j - s)
                if nd <= j:
                    k = (nd, h1, s, c1, 0)
                    if post.get(k, NEG) < w: post[k] = w
            else:
                k = (debt, h1, h2, c1, 0)
                if post.get(k, NEG) < v: post[k] = v
                for s in range(1, min(h2, n + 1)):
                    val = q1_[s - 1]
                    if val == 0:
                        continue
                    w = v + val
                    if canct and not c1:
                        k = (debt, h1, s, c1, 1)
                        if post.get(k, NEG) < w: post[k] = w
                    nd = debt + (s - j if s >= j else j - s)
                    if nd <= j:
                        k = (nd, h1, s, c1, 0)
                        if post.get(k, NEG) < w: post[k] = w
        # phase 3: resolve op-slot j
        nxt = {}
        jm1 = j - 1
        for (debt, h1, h2, c1, c2), v in post.items():
            if c1 or c2:
                if debt <= jm1:
                    k = (debt, h1, h2, c1, c2)
                    if nxt.get(k, NEG) < v: nxt[k] = v
            else:
                if debt > 0:
                    k = (debt - 1, h1, h2, 0, 0)
                    if nxt.get(k, NEG) < v: nxt[k] = v
                if debt <= jm1:
                    k = (debt, h1, h2, 0, 0)
                    if nxt.get(k, NEG) < v: nxt[k] = v
        cur = nxt

    best = 0
    for (debt, h1, h2, a1, a2), v in cur.items():
        if debt == 0 and v > best:
            best = v
    return best


def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    it = iter(data)
    n = int(next(it))
    P = []
    for _ in range(2):
        P.append([int(next(it)) for _ in range(n)])
    print(solve(n, P))


if __name__ == "__main__":
    main()
