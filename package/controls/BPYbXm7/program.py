import sys


def main() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    pos = 0
    ndata = len(data)

    def nxt(default=0):
        nonlocal pos
        if pos >= ndata:
            return default
        v = int(data[pos])
        pos += 1
        return v

    n = nxt()
    if n <= 0:
        sys.stdout.write("0\n")
        return

    R = [nxt() for _ in range(n)]
    E = [nxt() for _ in range(n)]

    # The edge count is normally given explicitly; fall back to N-1 edges if
    # the token counts do not line up with that interpretation.
    save = pos
    m_edges = nxt()
    if ndata - pos != 2 * m_edges + 2:
        if ndata - save == 2 * (n - 1) + 2:
            pos = save
            m_edges = n - 1
        elif ndata - pos < 2 * m_edges:
            m_edges = max(0, (ndata - pos) // 2)
    edges = []
    for _ in range(m_edges):
        a = nxt()
        b = nxt()
        edges.append((a, b))

    T = nxt()
    BONUS = nxt()

    # traits are numbered 0 .. T-1
    if T > 0:
        full = (1 << T) - 1
        E = [e & full for e in E]
    else:
        E = [0] * n

    # ---- compress: only traits that are actually expressed can ever be observed ----
    used = 0
    for e in E:
        used |= e
    remap = {}
    tc = 0
    u = used
    bit = 0
    while u:
        if u & 1:
            remap[bit] = tc
            tc += 1
        u >>= 1
        bit += 1
    if tc:
        Ec = []
        for e in E:
            m = 0
            x = e
            while x:
                low = x & (-x)
                m |= 1 << remap[low.bit_length() - 1]
                x ^= low
            Ec.append(m)
    else:
        Ec = [0] * n

    SZ = 1 << tc
    NEG = -(1 << 62)

    popc = bytearray(SZ)
    for m in range(1, SZ):
        popc[m] = popc[m >> 1] + (m & 1)

    # ---- adjacency ----
    zero_based = any(a == 0 or b == 0 for a, b in edges)
    adj = [[] for _ in range(n)]
    for a, b in edges:
        if not zero_based:
            a -= 1
            b -= 1
        if 0 <= a < n and 0 <= b < n and a != b:
            adj[a].append(b)
            adj[b].append(a)

    # ---- max-plus subset (disjoint union) convolution, restricted to the
    #      trait-universes actually reachable in each operand -------------
    def conv(A, ua, B, ub):
        """C[m] = max_{s|t = m, s&t = 0} A[s] + B[t] ; supports of A/B are
        limited to submasks of ua / ub respectively."""
        if ub == 0:
            b0 = B[0]
            if b0 == 0:
                return A, ua
            return [x + b0 for x in A], ua
        if ua == 0:
            a0 = A[0]
            if a0 == 0:
                return B, ub
            return [x + a0 for x in B], ub
        U = ua | ub
        shared = ua & ub
        nub = ~ub
        C = [NEG] * SZ
        m = U
        while True:
            must = m & nub
            free = m & shared
            if free:
                best = NEG
                s = free
                while True:
                    ss = must | s
                    v = A[ss] + B[m ^ ss]
                    if v > best:
                        best = v
                    if s == 0:
                        break
                    s = (s - 1) & free
                C[m] = best
            else:
                C[m] = A[must] + B[m ^ must]
            if m == 0:
                break
            m = (m - 1) & U
        return C, U

    acc = [NEG] * SZ
    acc[0] = 0
    acc_u = 0

    visited = bytearray(n)
    dp0 = [None] * n
    dp1 = [None] * n
    u0 = [0] * n
    u1 = [0] * n

    for root in range(n):
        if visited[root]:
            continue
        order = []
        parent = [-1] * n
        stack = [root]
        visited[root] = 1
        while stack:
            v = stack.pop()
            order.append(v)
            for w in adj[v]:
                if not visited[w]:
                    visited[w] = 1
                    parent[w] = v
                    stack.append(w)

        for v in reversed(order):
            # v not selected: nothing claimed
            a0 = [NEG] * SZ
            a0[0] = 0
            ua0 = 0
            # v selected: may claim any subset of its own traits
            ev = Ec[v]
            base = R[v]
            if ev:
                a1 = [NEG] * SZ
                s = ev
                while True:
                    a1[s] = base + BONUS * popc[s]
                    if s == 0:
                        break
                    s = (s - 1) & ev
            else:
                a1 = [NEG] * SZ
                a1[0] = base
            ua1 = ev

            pv = parent[v]
            for w in adj[v]:
                if w == pv:
                    continue
                c0 = dp0[w]
                c1 = dp1[w]
                cu0 = u0[w]
                cu1 = u1[w]
                dp0[w] = None
                dp1[w] = None
                # v not selected -> child free
                if cu1 == cu0:
                    g0 = [x if x >= y else y for x, y in zip(c0, c1)]
                    gu0 = cu0
                else:
                    gu0 = cu0 | cu1
                    g0 = [x if x >= y else y for x, y in zip(c0, c1)]
                a0, ua0 = conv(a0, ua0, g0, gu0)
                # v selected -> child must not be selected
                a1, ua1 = conv(a1, ua1, c0, cu0)

            dp0[v] = a0
            dp1[v] = a1
            u0[v] = ua0
            u1[v] = ua1

        r0 = dp0[root]
        r1 = dp1[root]
        comp = [x if x >= y else y for x, y in zip(r0, r1)]
        cu = u0[root] | u1[root]
        dp0[root] = None
        dp1[root] = None
        acc, acc_u = conv(acc, acc_u, comp, cu)

    best = max(acc)
    if best < 0:
        best = 0
    sys.stdout.write(str(best) + "\n")


if __name__ == "__main__":
    main()
