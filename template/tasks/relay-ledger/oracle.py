#!/usr/bin/env python3
"""Exhaustive oracle for the synthetic task Relay Ledger (template example; not a task of the study).

Enumerates every subsequence of the N entries (2^N of them), keeps the permitted ones and returns the best total
value. Exact by construction on its domain, which is N <= 16; it refuses larger inputs so that an "exhaustive" value
is never reported from a domain the enumeration does not cover.

    python3 -B oracle.py < instance.in
"""
import sys

MAX_N = 16


def permitted(colours):
    """A colour sequence is permitted when every colour differs from the previous two chosen colours."""
    for i, c in enumerate(colours):
        if (i >= 1 and c == colours[i - 1]) or (i >= 2 and c == colours[i - 2]):
            return False
    return True


def solve(entries):
    n = len(entries)
    if n > MAX_N:
        raise SystemExit(f'oracle domain is N <= {MAX_N}; got N = {n}')
    best = 0
    for mask in range(1 << n):
        chosen = [entries[i] for i in range(n) if mask >> i & 1]
        if permitted([c for _, c in chosen]):
            best = max(best, sum(v for v, _ in chosen))
    return best


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
