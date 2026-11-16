#!/usr/bin/env python3
"""Synthetic example program for Shift Ledger (template; written for this template, not an agent's program).

It keeps, per length of the current run of night shifts (0, 1 or 2), the best total value, like the reference. The
transition under study is the skip: when a shift is not chosen, this program resets the night run to 0, as if the
gap in the ledger ended the run. The task rule counts consecutive chosen shifts, so a skipped shift must leave the
run unchanged. The reset admits plans the rules forbid (three chosen night shifts in a row with an unchosen shift
between them), so the answer can exceed the optimum.
"""
import sys


def solve(shifts):
    best = {0: 0}
    for v, t in shifts:
        new = {}
        for run, val in best.items():
            # skip: the run is reset, because the chosen shifts are no longer adjacent in the ledger
            skip = run   # edited: a skipped shift leaves the run of chosen night shifts unchanged
            if val > new.get(skip, float('-inf')):
                new[skip] = val
            # choose
            nrun = run + 1 if t == 'N' else 0
            if nrun <= 2 and val + v > new.get(nrun, float('-inf')):
                new[nrun] = val + v
        best = new
    return max(best.values())


def read(stream):
    data = stream.read().split()
    n = int(data[0])
    return [(int(data[1 + 2 * i]), data[2 + 2 * i]) for i in range(n)]


if __name__ == '__main__':
    print(solve(read(sys.stdin)))
