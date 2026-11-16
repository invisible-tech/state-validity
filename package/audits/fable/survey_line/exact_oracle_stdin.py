#!/usr/bin/env python3
"""Read one Survey Line Reconstruction instance from stdin (n, then the two blueprint lines, as in the statement) and print
the exact optimum computed by exact_oracle.solve (small n only). Used by check.py to recompute a program's comparison
value; exact_oracle.py itself is unchanged.

    python3 -B exact_oracle_stdin.py < instance
"""
import os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exact_oracle import solve

a = list(map(int, sys.stdin.read().split()))
n = a[0]
print(solve(n, [a[1:1 + n], a[1 + n:1 + 2 * n]]))
