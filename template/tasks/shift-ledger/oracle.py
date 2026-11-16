#!/usr/bin/env python3
"""Exhaustive oracle for the synthetic task Shift Ledger (template example; not a task of the study).

Enumerates every subset of the N shifts, keeps the permitted ones (no three consecutive chosen shifts all night
shifts, counted along the chosen sequence) and returns the best total value. Exact by construction on N <= 16.

    python3 -B oracle.py < instance.in
"""
import sys

MAX_N = 16


def permitted(types):
    run = 0
    for t in types:
        run = run + 1 if t == 'N' else 0
        if run >= 3:
            return False
    return True


def solve(shifts):
    n = len(shifts)
    if n > MAX_N:
        raise SystemExit(f'oracle domain is N <= {MAX_N}; got N = {n}')
    best = 0
    for mask in range(1 << n):
        chosen = [shifts[i] for i in range(n) if mask >> i & 1]
        if permitted([t for _, t in chosen]):
            best = max(best, sum(v for v, _ in chosen))
    return best


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), data[2 + 2 * i]) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
