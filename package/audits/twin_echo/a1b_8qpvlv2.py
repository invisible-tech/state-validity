#!/usr/bin/env python3
"""Second Twin Echo cap boundary: accepted Gemini 8QPVLV2 keeps a 120-entry candidate list (K = 120, oldest evicted).
Replays the proved-optimum family for the original and for the one-token edit K = N."""
import subprocess, os, sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from a1_twin_echo import family, to_input, oracle
def run(p,inp): return subprocess.run([sys.executable,os.path.join(H,p)],input=inp,capture_output=True,text=True,timeout=300).stdout.strip()
ok=True; print(f"{'d':>5} {'K=120':>6} {'K=N':>6} {'oracle':>6}")
for d in [60,119,120,121,200,400]:
    inp=to_input(family(d)); o,e,x=run('original_8QPVLV2.py',inp),run('edited_8QPVLV2_K_N.py',inp),str(oracle(family(d)))
    print(f"{d:>5} {o:>6} {e:>6} {x:>6}"); ok&=(e==x) and (o==x if d<120 else o!=x)
print('RESULT:', 'REPRODUCED (wrong from d=120; K=N restores the optimum)' if ok else 'MISMATCH')
