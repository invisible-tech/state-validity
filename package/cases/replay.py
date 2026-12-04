"""Run from the extracted evidence bundle: python3 replay.py"""
import pathlib,json,subprocess,hashlib,tempfile
ROOT=pathlib.Path(__file__).resolve().parent
manifest=json.loads((ROOT/'manifest.json').read_text());results=[]
with tempfile.TemporaryDirectory() as tmp:
 for name in ['exact','ember','swap']:
  subprocess.run(['g++','-std=c++17','-O2',str(ROOT/'oracles'/f'{name}.cpp'),'-o',str(pathlib.Path(tmp)/name)],check=True)
 for row in manifest:
  d=ROOT/'cases'/row['case'];inp=(d/'witness.in').read_text()
  src=d/'accepted.py';assert hashlib.sha256(src.read_bytes()).hexdigest()==row['sha256']
  original=subprocess.run(['python3',str(src)],input=inp,text=True,capture_output=True,check=True,timeout=180).stdout.strip()
  edited=subprocess.run(['python3',str(d/'intervention.py')],input=inp,text=True,capture_output=True,check=True,timeout=180).stdout.strip()
  if row['case']=='genetic':expected=1156 # proof in report; 1000 + 13*2 + 13*10
  elif row['case']=='land':expected=int(subprocess.run([str(pathlib.Path(tmp)/'exact'),'land'],input=inp,text=True,capture_output=True,check=True).stdout.splitlines()[0])
  else:expected=int(subprocess.run([str(pathlib.Path(tmp)/row['case'])],input=inp,text=True,capture_output=True,check=True).stdout.splitlines()[0])
  assert int(original)==row['actual'] and expected==row['expected'] and int(edited)==expected,(row['case'],original,edited,expected)
  result=dict(task=row['title'],original=int(original),expected=expected,intervention=int(edited));results.append(result);print(result,flush=True)
print(f'All {len(results)} archive counterexamples and interventions reproduced.')
# Genetic Research boundary controls (the paper's proof of the witness): the witness family with k = 10..13 two-node branches has the proved
# optimum 1000 + 2k + 10k = 1000 + 12k. The original returns it for k <= 12 and first fails at k = 13 (k13.in is the
# witness), where the branch frontier (2^13 = 8,192 masks) exceeds FRONT_CAP 4,096; the edit returns it for every k.
d=ROOT/'cases'/'genetic'
for k in (10,11,12,13):
 inp=(d/f'k{k}.in').read_text();proved=1000+12*k
 original=int(subprocess.run(['python3',str(d/'accepted.py')],input=inp,text=True,capture_output=True,check=True,timeout=180).stdout.strip())
 edited=int(subprocess.run(['python3',str(d/'intervention.py')],input=inp,text=True,capture_output=True,check=True,timeout=180).stdout.strip())
 assert edited==proved and (original==proved if k<13 else original==1149),(k,original,edited,proved)
 print(dict(task='Genetic Research boundary control',branches=k,original=original,proved=proved,intervention=edited),flush=True)
print('Genetic Research boundary controls reproduced: original exact for 10 to 12 branches, first wrong at 13.')
