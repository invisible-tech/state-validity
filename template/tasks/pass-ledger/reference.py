#!/usr/bin/env python3
"""Reference solution for the synthetic task Pass Ledger (template example; not a task of the study).

Working state: (last chosen colour, whether the pass has been used), with 0 for "no entry yet", and the best total
value per state. Two histories with the same pair permit the same continuations (a repeat is permitted only while the
pass is unused) and gain the same value from them, so keeping the best value per pair loses nothing.

    python3 -B reference.py < instance.in
"""
import sys


def solve(entries):
    best = {(0, False): 0}
    for v, c in entries:
        new = dict(best)
        for (last, used), val in best.items():
            if c != last:
                key = (c, used)
            elif not used:
                key = (c, True)
            else:
                continue
            if val + v > new.get(key, -1):
                new[key] = val + v
        best = new
    return max(best.values())


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
