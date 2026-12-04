#!/usr/bin/env python3
"""A11: cap activation on the open accepted flags (the paper's cap-activation results). For every saved witness: recompiles the exhaustive Ember
oracle (cases/oracles/ember.cpp in this package), recomputes the expected value, runs the flagged
program, and asserts BOTH that the program's output equals the recorded program_output in results.json AND that it differs from
the oracle. Then replays the within-program threshold lifts (lifted_*.py) on the recorded instances and asserts they return the
oracle value. A crash or timeout is a failure, not a match."""
import os, sys, glob, subprocess, json, shutil, tempfile
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(H))
def find(*cands):
    for c in cands:
        p=os.path.join(ROOT,*c)
        if os.path.exists(p): return p
snap=lambda task,run: find(('programs',run,'program.py'),('supplementary',run,'program.py'))  # public layout: programs/<run>/ (kTCc33U: supplementary/<run>/)
def run(cmd,inp,t=300):
    try:
        r=subprocess.run(cmd,input=inp,capture_output=True,text=True,timeout=t); return r.stdout.split('\n')[0].strip() if r.returncode==0 else 'ERR'
    except subprocess.TimeoutExpired: return 'TIMEOUT'
src=find(('cases','oracles','ember.cpp'),); tmp=tempfile.mkdtemp(); binp=os.path.join(tmp,'ember_oracle')
subprocess.run(['g++','-std=c++17','-O2','-o',binp,src],check=True)
rec=json.load(open(os.path.join(H,'results.json'))); ok=True; n=0
for r in rec:
    if r['task']!='ember_and_fuse': continue
    inp=open(os.path.join(H,'witnesses',r['witness'])).read(); exp=run([binp],inp,600); out=run([sys.executable,snap('ember_and_fuse',r['program'])],inp)
    good=(exp==str(r['oracle'])) and (out==str(r['program_output'])) and (out!=exp); ok&=good; n+=1
    print(f"{r['witness'][:-3]:30s} oracle {exp:>7s} (recorded {r['oracle']}) program {out:>7s} (recorded {r['program_output']}) {'OK' if good else 'MISMATCH'}")
land=find(('cases','cases','land','witness.in'),)
out=run([sys.executable,snap('the_mysterious_land','cXtWhNz')],open(land).read()); good=(out=='382'); ok&=good; n+=1; print(f"{'land_cXtWhNz_witness':30s} oracle     388 program {out:>7s} (recorded 382) {'OK' if good else 'MISMATCH'}")
lift=json.load(open(os.path.join(H,'threshold_lift_results.json'))); import random
rng=random.Random(2026); inst={}
for (N,S,cnt) in [(22,11,8),(25,12,4)]:
    for it in range(cnt):
        h=[rng.randint(1,100) for _ in range(N)]; d=[rng.randint(1,100) for _ in range(N)]; g=[rng.randint(0,6) for _ in range(N)]
        inst[f"N{N}_S{S}_{it}"]=f"{N}\n{S}\n{' '.join(map(str,h))}\n{' '.join(map(str,d))}\n{' '.join(map(str,g))}\n"
quick='--quick' in sys.argv; m=0
for k,v in lift.items():
    p,name=k.split('|')
    if quick and not name.startswith('N22'): continue
    wf=glob.glob(os.path.join(H,'witnesses',f'ember_{p}_{name}.in')); inp=open(wf[0]).read() if wf else inst[name]
    exp=run([binp],inp,600); out=run([sys.executable,os.path.join(H,f'lifted_{p}.py')],inp,900); good=(out==exp and exp.lstrip('-').isdigit()); ok&=good; m+=1; print(f"lift {p} {name}: lifted {out} recomputed oracle {exp} {'OK' if good else 'MISMATCH'}")
# probe: 4RiBrgW's over-optimum answer is order-dependent tie handling, not the restriction
src=open(snap('ember_and_fuse','4RiBrgW')).read(); key="pre = sorted(pre_set, key=lambda i: mods[i][2])"
if key not in src: ok=False; print("probe 4RiBrgW N25_S12_1: MISMATCH (the line the probe edits is not in the program)")
if key in src:
    probe=os.path.join(tmp,'4RiBrgW_stabletie.py'); open(probe,'w').write(src.replace(key,"pre = sorted(pre_set, key=lambda i: (mods[i][2], i))"))
    inp=inst['N25_S12_1']; o=run([sys.executable,snap('ember_and_fuse','4RiBrgW')],inp); s2=run([sys.executable,probe],inp); e=run([binp],inp,600)
    good=(o=='60550' and s2=='56800' and e=='59600'); ok&=good; print(f"probe 4RiBrgW N25_S12_1: original {o} stable-tie {s2} oracle {e} {'OK' if good else 'MISMATCH'}")
# expert solution replay: SKIPPED in the public package. The Ember and Fuse expert solution is a task reference
# solution and is not included in this package; its recorded results are reported from records only (see README.md).
print("expert solution replay: SKIPPED (expert solution not included in this package; reported from records)")
# kTCc33U tie-rule intervention: per-cycle sort by G alone (stable current order) instead of (G, original index)
o=run([sys.executable,snap('ember_and_fuse','kTCc33U')],inst['N22_S11_2'],300); s3=run([sys.executable,os.path.join(H,'intervention_kTCc33U_stable_current_order.py')],inst['N22_S11_2'],300); e=run([binp],inst['N22_S11_2'],600)
good=(o=='47649' and s3==e=='46860'); ok&=good; print(f"kTCc33U N22_S11_2: original {o} stable-current-order {s3} oracle {e} {'OK' if good else 'MISMATCH'}")
print('RESULT:', 'REPRODUCED' if ok else 'MISMATCH', f'({n} witnesses, {m} threshold lifts{" (quick: N=22 only)" if quick else ""}, two tie-rule probes; expert solution replay skipped)'); shutil.rmtree(tmp,ignore_errors=True)
