#!/usr/bin/env python3
from pathlib import Path
import subprocess, sys
from exact_oracle import solve as exact, parse
from restricted_no_ahead_ops import solve as restricted
ROOT=Path(__file__).resolve().parent

def run(name,witness):
    p=ROOT/'programs'/name
    r=subprocess.run([sys.executable,str(p)],input=witness,text=True,capture_output=True,timeout=30)
    if r.returncode: raise RuntimeError(f'{name}: {r.stderr}')
    return int(r.stdout.strip().splitlines()[-1])

w=(ROOT/'witnesses/parked_future_n6.in').read_text(); n,D,c=parse(w)
print('Twin Archive -- parked-future witness')
print('exact oracle:', exact(n,D,c)); print('restricted no-ahead-ops oracle:', restricted(n,D,c))
assert exact(n,D,c)==16 and restricted(n,D,c)==17
for name,want in {
 'Opus_QbzoN8J_final.py':17,
 'Fable_Ktase4X_final.py':16,
 'Fable_g244pCz_final.py':16,
}.items():  # public package: only the final programs are shipped
    got=run(name,w); print(f'{name}: {got}'); assert got==want

w1=(ROOT/'witnesses/representation_collision_n3.in').read_text(); n,D,c=parse(w1); assert exact(n,D,c)==2
print('\nrepresentation witness, exact = 2')
w2=(ROOT/'witnesses/illegal_transition_n4.in').read_text(); n,D,c=parse(w2); assert exact(n,D,c)==4
print('transition witness, exact = 4')
print('RESULT: REPRODUCED')
