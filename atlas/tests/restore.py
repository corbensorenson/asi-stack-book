"""Offline storage drill in an independent staging directory. Never writes to the supplied copies."""
from pathlib import Path
import hashlib,sys,shutil,tempfile,json,time,subprocess,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import candidate,history,host_check
from candidate import identity,read
root,old,bundle=map(Path,sys.argv[1:4])
d=read(root/'candidate.json')
pin=identity(root/'candidate.json')
controls=[]
def reject(label,func):
    try:func()
    except (AssertionError,ValueError,FileNotFoundError,KeyError) as exc:
        controls.append(label);print('Rejected',label,str(exc)[:100]);return
    raise AssertionError(label)
assert candidate.inspect(root,pin)==d
with tempfile.TemporaryDirectory() as t:
    temp=Path(t)
    for path in ('objects','stage','candidate.json'):
        (temp/path).symlink_to((root/path).resolve())
    reject('altered descriptor',lambda:candidate.restore(temp,temp/'bad','0'*64))
    start=time.monotonic()
    candidate.restore(temp,temp/'site',pin)
    assert candidate.inspect(temp,pin)==d
    print('Restoration plus verification seconds',round(time.monotonic()-start,2))
    def damage(path,data):
        p=temp/'site'/path;orig=p.read_bytes();assert orig!=data
        p.write_bytes(data)
        reject(path,lambda:candidate.inspect(temp,pin))
        p.write_bytes(orig)
    for path in ('explore/data/map.json','explore/data/units/unit-19.json','agent/sections/unit-19/parameter-history-reader.json'):
        damage(path,(old/path).read_bytes())
    profile=read(temp/'site/architecture/layers.json');profile['models'][0]['revision']='0'*40
    damage('architecture/layers.json',json.dumps(profile).encode())
    damage('experiments/course_lab/course-lab-v1.zip',b'incomplete')
    (temp/'stage').unlink();shutil.copytree(root/'stage',temp/'stage')
    (temp/'stage/dist/server/index.js').write_text('changed')
    reject('changed worker',lambda:candidate.inspect(temp,pin))
    for field,v in [('book',candidate.git('rev-parse','7d5de135b')),('pin',''),('adapter','0'*40)]:
        opts=dict(book=d['book'],adapter=d['adapter'],pin=d['book_pin'],bundle=bundle,out=temp/'refused',history=old)
        opts[field]=v
        reject('unexpected '+field,lambda:candidate.build(argparse.Namespace(**opts)))
    cmd=[sys.executable,'atlas/candidate.py','build','--book',d['book'],'--adapter',d['adapter'],'--bundle',str(bundle),'--history',str(old),'--out',str(temp/'refused')]
    cp=subprocess.run(cmd,capture_output=True)
    assert cp.returncode and b'--pin' in cp.stderr
    print('Missing required pin rejected')
    (temp/'objects').unlink();shutil.copytree(root/'objects',temp/'objects')
    (temp/'objects'/d['objects'][0]).write_bytes(b'partial')
    reject('interrupted object',lambda:candidate.restore(temp,temp/'incomplete',pin))
    assert not (temp/'incomplete').exists()
key='a#old'
for state,successors in [('removed',[]),('renamed',['a#new']),('moved',['b#old']),('split',['a#two','b#one'])]:
    assert history.transition('a','old',set(successors),{key:successors})==(state,successors)
assert history.transition('a','old',{key},{})==('present',[key])
reject('invalid successor',lambda:history.transition('a','old',set(),{key:['b#missing']}))
# No deployment involved. This synthetic exact-byte fixture never authorizes a provider insert.
base=b'<html><head></head></html>';start=base.index(b'</head>')
insert=b'<script>window.fixture=true</script>'
sha=lambda x:hashlib.sha256(x).hexdigest()
fixture={'at':start,'bytes':len(insert),'sha256':sha(insert)}
patched=base[:start]+insert+base[start:]
assert host_check.insertion(patched,sha(base),fixture)
assert not host_check.insertion(patched,sha(base),None)
for wrong in [patched.replace(b'true',b'null'),patched+insert,insert+base,patched+b' ',base]:
    assert not host_check.insertion(wrong,sha(base),fixture)
print('Restore controls',len(controls),'history states 5, no live changes, exact insertion fixture and 6 refusals')
