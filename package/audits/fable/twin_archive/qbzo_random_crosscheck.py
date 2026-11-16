#!/usr/bin/env python3
"""Opus QbzoN8J (frozen D7, accepted) and Fable g244pCz against the exact oracle on 60 seeded random small instances
(n in 3..5, D in 4..12, costs 0..D). Supports the appendix sentence that QbzoN8J agrees with the oracle on random instances;
its defect requires the parked-future structure of the witness."""
import random, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from exact_oracle import solve
HERE=os.path.dirname(os.path.abspath(__file__)); progs=['Opus_QbzoN8J_final.py','Fable_g244pCz_final.py','Fable_Ktase4X_final.py']
rng=random.Random(2026); agree={p:0 for p in progs}; N=60
for it in range(N):
    n=rng.randint(3,5); D=rng.randint(4,12); c=[[rng.randint(0,D) for _ in range(n)] for _ in range(2)]
    exp=str(solve(n,D,c)); inp=f"{n}\n{D}\n{' '.join(map(str,c[0]))}\n{' '.join(map(str,c[1]))}\n"
    for p in progs:
        out=subprocess.run([sys.executable,os.path.join(HERE,'programs',p)],input=inp,capture_output=True,text=True,timeout=60).stdout.strip()
        agree[p]+=(out==exp)
for p in progs: print(f"{p:32s} agrees with exact oracle on {agree[p]}/{N} random instances")
print('RESULT:', 'REPRODUCED' if all(v==N for v in agree.values()) else 'MISMATCH')
