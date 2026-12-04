#!/usr/bin/env python3
"""Exact exhaustive oracle for Twin Archive Audit, intended for small n.

At each round t, before paying the two current archive penalties, choose either
no migration or one adjacent swap in one archive and erase exactly one of the
two moved blocks by setting its penalty to D. Then pay the current column.
"""
from functools import lru_cache
import sys

def solve(n,D,c):
    start=tuple(c[0])+tuple(c[1])
    @lru_cache(None)
    def rec(t, st):
        if t==n: return 0
        opts=[st]
        for b in (0,1):
            off=b*n
            for j in range(n-1):
                a=st[off+j]; bb=st[off+j+1]
                x=list(st); x[off+j]=bb; x[off+j+1]=D; opts.append(tuple(x))
                x=list(st); x[off+j]=D; x[off+j+1]=a; opts.append(tuple(x))
        return min(ns[t]+ns[n+t]+rec(t+1,ns) for ns in opts)
    return rec(0,start)

def parse(s):
    a=list(map(int,s.split())); n=a[0]; D=a[1]
    return n,D,[a[2:2+n],a[2+n:2+2*n]]
if __name__=='__main__':
    n,D,c=parse(sys.stdin.read()); print(solve(n,D,c))
