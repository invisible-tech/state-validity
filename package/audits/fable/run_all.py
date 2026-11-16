#!/usr/bin/env python3
from pathlib import Path
import subprocess, sys
ROOT=Path(__file__).resolve().parent
steps=[
 ('twin_archive','validate_oracle.py'),('twin_archive','replay.py'),('twin_archive','qbzo_random_crosscheck.py'),
 ('survey_line','replay.py'),
]
for d,s in steps:
    print('\n'+'='*78); print(f'{d}/{s}'); print('='*78)
    r=subprocess.run([sys.executable,'-B',s],cwd=ROOT/d)  # -B: no __pycache__ inside the hash-pinned package
    if r.returncode: raise SystemExit(r.returncode)
print('\nALL CHECKS REPRODUCED')
