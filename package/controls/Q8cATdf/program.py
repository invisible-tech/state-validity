import sys
from bisect import bisect_left, bisect_right


def solve(N: int, checkpoints: list) -> int:
    """
    DP over the pair formed by the two last accepted checkpoints.

    state (u, v) : u and v are the last two accepted checkpoints (u directly
                   before v);  value = maximal reward of such a prefix.

    Extending (u, v) by k > v is allowed iff
        S[k] != S[v]              (sides alternate, therefore S[k] == S[u])
        L[k] <= A[u] <= R[k]
        B[v] <= Q[k]
        C[u] + D[v] <= Z[k]

    Every state whose last element is v is created while checkpoint v is being
    processed, so the set of states belonging to v is complete once the main
    loop reaches v.  All successors of v are then answered offline: the states
    are swept in increasing C[u] and a segment tree gives the maximum value
    over the A[u] window [L[k], R[k]].
    """
    if N <= 0:
        return 0

    S = [0] * N
    A = [0] * N
    B = [0] * N
    C = [0] * N
    D = [0] * N
    L = [0] * N
    R = [0] * N
    Q = [0] * N
    Z = [0] * N
    W = [0] * N
    for i in range(N):
        row = checkpoints[i]
        S[i] = 1 if row[0] else 0
        A[i] = row[1]
        B[i] = row[2]
        C[i] = row[3]
        D[i] = row[4]
        L[i] = row[5]
        R[i] = row[6]
        Q[i] = row[7]
        Z[i] = row[8]
        W[i] = row[9]

    best = max(W)          # one accepted checkpoint is always legal
    if best < 0:
        best = 0
    if N == 1:
        return best

    # a state is packed into one integer:  (rank of u by C) << shift | value
    shift = (sum(W) + 1).bit_length()
    mask = (1 << shift) - 1

    # global order of the checkpoints by C
    by_c = sorted(range(N), key=C.__getitem__)
    sortedC = [C[i] for i in by_c]
    a_by_rank = [A[i] for i in by_c]
    c_by_rank = sortedC
    rank_of = [0] * N
    for r in range(N):
        rank_of[by_c[r]] = r

    gminA = min(A)
    gmaxA = max(A)

    # successors of each side, ordered by Z (the order needed by the sweep)
    by_side_z = [[], []]
    for i in sorted(range(N), key=Z.__getitem__):
        by_side_z[S[i]].append(i)

    # st[k] is False when no later checkpoint can ever be appended after a
    # pair ending in k;  such states never need to be stored (their reward is
    # still taken into account in `best`)
    sufQ = [-1, -1]
    st = [False] * N
    for k in range(N - 1, -1, -1):
        st[k] = sufQ[1 - S[k]] >= B[k]
        if Q[k] > sufQ[S[k]]:
            sufQ[S[k]] = Q[k]

    states = [[] for _ in range(N)]

    BRUTE_LIMIT = 32

    for j in range(N):
        items = states[j]
        states[j] = None

        sj = S[j]
        Wj = W[j]
        Bj = B[j]
        Dj = D[j]
        packed_j = rank_of[j] << shift
        cand = by_side_z[1 - sj]

        n = len(items)
        if n == 0:
            # j can only be the first element of a pair (length two prefix)
            for k in cand:
                if k > j:
                    val = W[k] + Wj
                    if val > best:
                        best = val
                    if st[k]:
                        states[k].append(packed_j | val)
            continue

        if n <= BRUTE_LIMIT:
            ent = []
            for it in items:
                r = it >> shift
                ent.append((a_by_rank[r], c_by_rank[r], it & mask))
            for k in cand:
                if k <= j:
                    continue
                g = Wj
                if Bj <= Q[k]:
                    lo = L[k]
                    hi = R[k]
                    if lo <= hi:
                        t = Z[k] - Dj
                        for a, c, v in ent:
                            if v > g and c <= t and lo <= a <= hi:
                                g = v
                val = W[k] + g
                if val > best:
                    best = val
                if st[k]:
                    states[k].append(packed_j | val)
            continue

        # ---------- sweep + (lazily built) segment tree ----------
        items.sort()                      # sorts by rank of C  ->  by C[u]
        p = 0
        runmax = -1
        pending = []
        tree = None
        sortedA = None
        size = 0
        aidx = None

        for k in cand:
            if k <= j:
                continue
            g = Wj
            if Bj <= Q[k]:
                lo = L[k]
                hi = R[k]
                if lo <= hi:
                    rthr = bisect_right(sortedC, Z[k] - Dj)
                    while p < n and (items[p] >> shift) < rthr:
                        it = items[p]
                        p += 1
                        v = it & mask
                        if v > runmax:
                            runmax = v
                        if tree is None:
                            pending.append(it)
                        else:
                            i = aidx[a_by_rank[it >> shift]] + size
                            if tree[i] < v:
                                tree[i] = v
                                i >>= 1
                                while i:
                                    nv = tree[i + i]
                                    o = tree[i + i + 1]
                                    if o > nv:
                                        nv = o
                                    if tree[i] == nv:
                                        break
                                    tree[i] = nv
                                    i >>= 1
                    if p:
                        if lo <= gminA and hi >= gmaxA:
                            if runmax > g:
                                g = runmax
                        else:
                            if tree is None:
                                # build the coordinate compression + tree
                                avals = set()
                                for it in items:
                                    avals.add(a_by_rank[it >> shift])
                                sortedA = sorted(avals)
                                m = len(sortedA)
                                aidx = {}
                                for i in range(m):
                                    aidx[sortedA[i]] = i
                                size = 1
                                while size < m:
                                    size <<= 1
                                tree = [-1] * (2 * size)
                                for it in pending:
                                    v = it & mask
                                    i = aidx[a_by_rank[it >> shift]] + size
                                    if tree[i] < v:
                                        tree[i] = v
                                pending = None
                                for i in range(size - 1, 0, -1):
                                    nv = tree[i + i]
                                    o = tree[i + i + 1]
                                    tree[i] = o if o > nv else nv
                            ia = bisect_left(sortedA, lo)
                            ib = bisect_right(sortedA, hi, ia)
                            if ia < ib:
                                l = ia + size
                                r = ib + size
                                while l < r:
                                    if l & 1:
                                        if tree[l] > g:
                                            g = tree[l]
                                        l += 1
                                    if r & 1:
                                        r -= 1
                                        if tree[r] > g:
                                            g = tree[r]
                                    l >>= 1
                                    r >>= 1
            val = W[k] + g
            if val > best:
                best = val
            if st[k]:
                states[k].append(packed_j | val)

    return best


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    if n < 0:
        n = 0
    avail = (len(data) - 1) // 10
    if n > avail:
        n = avail
    checkpoints = []
    pos = 1
    for _ in range(n):
        checkpoints.append([int(x) for x in data[pos:pos + 10]])
        pos += 10
    print(solve(n, checkpoints))


if __name__ == "__main__":
    main()
