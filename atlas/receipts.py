"""Test-derived evidence. A hand-authored result or an unexecuted command cannot pass."""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json, platform, subprocess, sys, time, os, re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def stamp():return datetime.now(timezone.utc).isoformat()
def require(ok,msg):
    if not ok:raise ValueError(msg)

def identity(out):
    d=read(out/'candidate.json')
    return {k:d[k] for k in ('book','adapter','worker','manifest','directory')}

def execute(out,key,cmd,ids,observed,artifacts=(),scope='local',timeout=1500):
    """Run an actual probe then parse its assertions. A parser cannot mask a command failure."""
    scripts={x:digest(Path(x)) for x in cmd if x.startswith(('atlas/','tests/','scripts/')) and Path(x).is_file()}
    require(scripts,'No probe script')
    binding=identity(out)
    start=stamp()
    path=out/(key+'.log')
    with path.open('wb') as stdout:
        result=subprocess.run(cmd,cwd=ROOT,stdout=stdout,stderr=subprocess.STDOUT,timeout=timeout)
    values=observed(path.read_text()) if not result.returncode else {}
    require(binding==identity(out),'release changed during trial')
    raw=dict(key=key,started=start,ended=stamp(),scope=scope,environment=dict(system=platform.platform(),
          python=sys.version.split()[0],node=subprocess.check_output(['node','-v'],text=True).strip()),
          identity=identity(out),expected=ids,denominator=len(ids),observed=values,excluded=[],exit=result.returncode,
          stdout=digest(path),command=cmd,inputs=scripts,artifacts={str(x.relative_to(out)):digest(x) for x in artifacts})
    write(out/(key+'.json'),raw)
    validate(out,raw,ids)
    return raw

def validate(out,r,expected):
    require(r['scope'] in ('local','independent arithmetic','shared logic','browser automation','developmental'),'External or unexecuted gate')
    require(r['identity']==identity(out),'wrong release')
    require(r['exit']==0 and r['started']<=r['ended'] and r['command'] and r['environment'],'execution')
    require(len(set(expected))==r['denominator']==len(expected)>0 and r['expected']==expected,'denominator')
    require(set(r['observed'])==set(expected),'missing or extra checks')
    for key in expected:
        row=r['observed'][key]
        require(row['expected']==row['actual'] and row['expected'] is not None and row['n']>0,key)
    log=out/(r['key']+'.log')
    require(digest(log)==r['stdout'] and log.stat().st_size,'changed transcript')
    require(r['inputs'] and all(p in r['command'] and digest(ROOT/p)==sha for p,sha in r['inputs'].items()),'missing or changed probe')
    for p,sha in r['artifacts'].items():
        f=out/p
        require(f.resolve().is_relative_to(out.resolve()) and digest(f)==sha,'changed artifact')
        if f.suffix=='.png':
            b=f.read_bytes()
            require(b.startswith(b'\x89PNG\r\n\x1a\n') and b[-8:-4]==b'IEND' and b'IDAT' in b,'capture')
    return True

def summarize(out,plan):
    entries=[]
    mapping=read(plan)
    cases=['QA%02d'%i for i in range(1,43)]+['R%02d'%i for i in range(1,15)]
    require(set(mapping['cases'])==set(cases),'incomplete case plan')
    for key in cases:
        spec=mapping['cases'][key];issues=[];verified=[]
        for test in spec['checks']:
            try:
                result=read(out/(test+'.json'))
                require(result['key']==test,'substituted run')
                validate(out,result,mapping['expected'][test])
                verified.append(test)
            except Exception as e:issues.append(f'{test} {e}')
        gates=spec.get('gates',[])
        require(spec['checks'] or gates,'empty case')
        outcome='failed' if issues else ('bounded' if verified else 'pending') if gates else 'passed'
        entries.append(dict(id=key,status=outcome,checks=' '.join(verified),issues=' | '.join(issues),
                 gates=' | '.join(gates),date=stamp()[:10],**identity(out)))
    write(out/'matrix.json',entries)
    with (out/'matrix.csv').open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(entries[0]),lineterminator='\n');w.writeheader();w.writerows(entries)
    (out/'checklist.md').write_text('# Local evidence review\n\nNo deployment or owner signature.\n\n'+'\n'.join(
        f"- [{'x' if e['status']=='passed' else ' '}] {e['id']} · {e['status']} · {e['checks']} {e['issues']} {e['gates']}" for e in entries)+'\n')
    require(not any(r['issues'] for r in entries),'failed probes')
    return entries

if __name__=='__main__':
    summarize(Path(sys.argv[1]),HERE/'tests/plan.json')
