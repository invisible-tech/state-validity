"""Twin Echo Relay.

DP over the *pair* of the last two accepted checkpoints.

A chain is described by the pair (h, j) of its last two accepted checkpoints;
extending it with k needs
    L[k] <= A[h] <= R[k],  B[j] <= Q[k],  C[h] + D[j] <= Z[k]
(plus alternating sides, which is automatic: h and k share a side).

For a fixed j the pending question "max value among chains ending (h, j) with
A[h] in [L, R] and C[h] <= Z - D[j]" is a 2-dimensional dominance maximum.
All those queries (they come from every later checkpoint k of the opposite
side) are already known when the block of j is finished, so they are answered
in one offline sweep: the points, taken by increasing C, are inserted into a
max segment tree indexed by the compressed A value, while the queries are
handled by increasing threshold Z[k] - D[j] (D[j] is constant inside a block,
so that order is simply the global order by Z, which is precomputed once).

Complexity: O(n^2 log n) time and O(n^2) (8 bytes each) memory in the worst
case, which is inherent to a DP whose states are pairs of checkpoints.
"""

import sys
from bisect import bisect_left, bisect_right
from array import array


def solve(N: int, checkpoints: list) -> int:
    if N <= 0 or not checkpoints:
        return 0
    N = len(checkpoints)

    S = [0] * N; A = [0] * N; B = [0] * N; C = [0] * N; D = [0] * N
    L = [0] * N; R = [0] * N; Q = [0] * N; Z = [0] * N; W = [0] * N
    for i in range(N):
        r = checkpoints[i]
        S[i] = 1 if r[0] else 0; A[i] = r[1]; B[i] = r[2]; C[i] = r[3]; D[i] = r[4]
        L[i] = r[5]; R[i] = r[6]; Q[i] = r[7]; Z[i] = r[8]; W[i] = r[9]

    best = max(W)                      # a single accepted checkpoint is legal

    # indices grouped by side, in chronological order
    side_idx = [[], []]
    for i in range(N):
        side_idx[S[i]].append(i)
    rank_in_side = [0] * N
    for s in (0, 1):
        for pos, i in enumerate(side_idx[s]):
            rank_in_side[i] = pos

    # compressed A values, per side (all points of one block share a side)
    sortedA = []
    arank = [0] * N
    tsize = []
    for s in (0, 1):
        sa = sorted(set(A[i] for i in side_idx[s]))
        sortedA.append(sa)
        for i in side_idx[s]:
            arank[i] = bisect_left(sa, A[i])
        sz = 1
        while sz < len(sa):
            sz <<= 1
        tsize.append(sz)

    # for every side, its checkpoints ordered by Z (the order in which the
    # queries of any block have to be processed, since t = Z[k] - D[j] and
    # D[j] is constant inside one block)
    zvals = []
    zidx = []
    for s in (0, 1):
        order = sorted(side_idx[s], key=lambda i: Z[i])
        zidx.append(order)
        zvals.append([Z[i] for i in order])

    # blocks[k] : total rewards of the chains whose last two accepted
    # checkpoints are (h, k); stored in chronological order of h, i.e. indexed
    # by the position of h inside side_idx[1 - S[k]]
    if sum(W) < (1 << 62):
        blocks = [array('q') for _ in range(N)]   # 8 bytes per stored chain
    else:                                         # pathological input, stay safe
        blocks = [[] for _ in range(N)]

    # checkpoints already usable as "h" (index < current j), sorted by C, per side
    c_keys = [[], []]     # C values (sorted)
    c_ar = [[], []]       # compressed A rank
    c_rk = [[], []]       # position inside its own side list
    useful = (bool(side_idx[1]), bool(side_idx[0]))   # is that side ever queried?

    for j in range(N):
        sj = S[j]
        sopp = 1 - sj
        P = side_idx[sopp]
        vals = blocks[j]
        blocks[j] = None
        p = len(vals)                  # opposite-side checkpoints before j
        if p:
            mx = max(vals)
            if mx > best:
                best = mx
        ks = P[p:]                     # later checkpoints of the opposite side

        if ks:
            Wj = W[j]; Dj = D[j]; Bj = B[j]
            nq = len(ks)
            res = None
            if p:
                ckeys = c_keys[sopp]
                zmin = ckeys[0] + Dj   # no point is reachable below this Z
                zv = zvals[sopp]
                zi = zidx[sopp]
                start = bisect_left(zv, zmin)
                nz = len(zi)
                if start < nz:
                    sa = sortedA[sopp]
                    sz = tsize[sopp]
                    tree = None
                    car = c_ar[sopp]
                    crk = c_rk[sopp]
                    ptr = 0
                    for qp in range(start, nz):
                        k = zi[qp]
                        if k < j or Bj > Q[k]:
                            continue
                        tt = Z[k] - Dj
                        while ptr < p and ckeys[ptr] <= tt:
                            if tree is None:
                                tree = [-1] * (2 * sz)
                            v = vals[crk[ptr]]
                            i2 = car[ptr] + sz
                            if tree[i2] < v:
                                tree[i2] = v
                                i2 >>= 1
                                while i2:
                                    nv = tree[i2 + i2]
                                    o = tree[i2 + i2 + 1]
                                    if o > nv:
                                        nv = o
                                    if tree[i2] == nv:
                                        break
                                    tree[i2] = nv
                                    i2 >>= 1
                            ptr += 1
                        if ptr == 0:
                            continue
                        lo = bisect_left(sa, L[k]) + sz
                        hi = bisect_right(sa, R[k]) + sz
                        if lo >= hi:
                            continue
                        if hi - lo <= 32:
                            m = max(tree[lo:hi])
                        else:
                            m = -1
                            while lo < hi:
                                if lo & 1:
                                    if tree[lo] > m:
                                        m = tree[lo]
                                    lo += 1
                                if hi & 1:
                                    hi -= 1
                                    if tree[hi] > m:
                                        m = tree[hi]
                                lo >>= 1
                                hi >>= 1
                        if m > Wj:
                            if res is None:
                                res = [-1] * nq
                            res[rank_in_side[k] - p] = m
            vals = None
            if res is None:
                for k in ks:
                    blocks[k].append(W[k] + Wj)
            else:
                for k, b in zip(ks, res):
                    if b < Wj:
                        b = Wj
                    blocks[k].append(W[k] + b)

        # from now on j may act as the "h" of later chains
        if not useful[sj]:
            continue
        cj = C[j]
        ck = c_keys[sj]
        pos = bisect_right(ck, cj)
        ck.insert(pos, cj)
        c_ar[sj].insert(pos, arank[j])
        c_rk[sj].insert(pos, rank_in_side[j])

    return best


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    pos = 0
    n = int(data[pos]); pos += 1
    checkpoints = []
    for _ in range(n):
        if pos + 10 > len(data):
            break
        checkpoints.append([int(x) for x in data[pos:pos + 10]])
        pos += 10
    sys.stdout.write(str(solve(len(checkpoints), checkpoints)) + "\n")


if __name__ == "__main__":
    main()
