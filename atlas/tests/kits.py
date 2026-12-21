"""Restore course and exercise kits in disposable folders and damage only extracted copies."""
from pathlib import Path
import hashlib, json, subprocess, sys, tempfile, zipfile, os, shutil
site=Path(sys.argv[1]).resolve()
data=json.loads((site/'explore/manifest.json').read_bytes())['files']
def execute(cwd,args):
    p=subprocess.run([sys.executable,'-B','-s','-S',*args],cwd=cwd,env={'PATH':os.environ['PATH'],'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,timeout=150)
    if p.returncode:raise AssertionError([args,p.stderr.decode()[-450:],p.stdout.decode()[-280:]])
    print('Executed',args,p.stdout.decode().strip()[:120],flush=True)
def guarded(p,sha):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:raise ValueError('Unrecognized input '+p.name)
def damage(p):
    pin=hashlib.sha256(p.read_bytes()).hexdigest()
    p.write_bytes(p.read_bytes()+b'\nchanged')
    try:guarded(p,pin)
    except ValueError:print('Rejected changed file',p.name)
    else:raise AssertionError(p.name)
def extract(relative,d):
    f=site/relative
    guarded(f,data[relative][0])
    with zipfile.ZipFile(f) as z:
        assert all((d/p).resolve().is_relative_to(d.resolve()) for p in z.namelist())
        assert not z.testzip();z.extractall(d)
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    extract('experiments/course_lab/course-lab-v1.zip',root)
    labs=root/'course-lab-v1/experiments'
    for key,lab,script in [('training','training_journeys','verify.py'),('inference','inference_lab','audit.py')]:
        execute(labs/lab,[script])
    damage(labs/'training_journeys/results.json');damage(labs/'inference_lab/cpu_run.json')
    for name in ('discovery','acquisition','transfer','oversight','oversight_v2','practice'):
        d=root/name
        extract('experiments/intelligence_development/'+name+'.zip',d)
        execute(d,['replay.py' if name=='practice' else 'check_'+name+'.py'])
        damage(next(iter(sorted(d.glob('*.json*')))))
    d=root/'desk'
    extract('experiments/last_shift/desk.zip',d)
    execute(d,['notice_game.py','--world','132','--order','reverse','--save','attempt.json'])
    execute(d,['notice_game.py','--verify','attempt.json','--world','132','--order','reverse'])
    damage(d/'attempt.json')
    if (site/'explore/paths.py').exists():
        for name in ['paths.json','paths.py']:shutil.copy(site/'explore'/name,root)
        execute(root,['paths.py','--check'])
        f=root/'paths.json';x=json.loads(f.read_bytes());x['receipt']['ticket'][1]=17;f.write_text(json.dumps(x))
        assert subprocess.run([sys.executable,'-ISB','paths.py','--check'],cwd=root).returncode!=0
        print('Changed lesson receipt rejected')
print('Two course checks and seven extracted practice checks complete')
