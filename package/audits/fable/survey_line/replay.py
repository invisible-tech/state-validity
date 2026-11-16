#!/usr/bin/env python3
from pathlib import Path
import importlib.util, itertools
from exact_oracle import solve as exact
ROOT=Path(__file__).resolve().parent

def load(name):
    p=ROOT/'programs'/name
    spec=importlib.util.spec_from_file_location(name.replace('.','_'),p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.solve
programs={
 'ZuFaWR3':load('Fable_ZuFaWR3_final.py'),
 'pezGpUP':load('Fable_pezGpUP_final.py'),
}
wrong={k:0 for k in programs}; first={}
for g1 in itertools.product([0,1,2], repeat=3):
    for g2 in itertools.product([0,1,2], repeat=3):
        P=[list(itertools.accumulate(g1)),list(itertools.accumulate(g2))]
        e=exact(3,P)
        for k,f in programs.items():
            got=f(3,[r[:] for r in P])
            if got!=e:
                wrong[k]+=1; first.setdefault(k,(P,e,got))
print('Survey Line exhaustive n=3, gap alphabet {0,1,2}: 729 cases')
print('wrong counts:',wrong)
print('first mismatches:',first)
assert wrong=={'ZuFaWR3':0,'pezGpUP':0}
for fn in ['example_5_vs_4.in','example_6_vs_5.in']:
    a=list(map(int,(ROOT/'witnesses'/fn).read_text().split())); n=a[0]; P=[a[1:1+n],a[1+n:1+2*n]]
    e=exact(n,P); print(fn,'exact',e,{k:f(n,[r[:] for r in P]) for k,f in programs.items()})
print('RESULT: REPRODUCED')
