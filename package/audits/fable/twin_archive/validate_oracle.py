#!/usr/bin/env python3
"""Independent small-domain cross-check of the memoized exact oracle."""
import random
from exact_oracle import solve as memo

def forward(n,D,c):
    states={tuple(c[0])+tuple(c[1]):0}
    for t in range(n):
        nxt={}
        for st,acc in states.items():
            opts=[st]
            for b in (0,1):
                off=b*n
                for j in range(n-1):
                    a=st[off+j];bb=st[off+j+1]
                    x=list(st);x[off+j]=bb;x[off+j+1]=D;opts.append(tuple(x))
                    x=list(st);x[off+j]=D;x[off+j+1]=a;opts.append(tuple(x))
            for ns in opts:
                val=acc+ns[t]+ns[n+t]
                if val<nxt.get(ns,10**30):nxt[ns]=val
        states=nxt
    return min(states.values())

rng=random.Random(20260926)
for i in range(80):
    n=rng.randint(1,4); D=rng.randint(1,7); c=[[rng.randint(0,D) for _ in range(n)] for _ in range(2)]
    a=memo(n,D,c); b=forward(n,D,c)
    assert a==b,(n,D,c,a,b)
print('oracle validation: 80/80 independent forward enumerations agree')
