"""Offline restoration, semantic replay, and release rejection controls."""
import hashlib,sys,json,subprocess,tempfile,zipfile,shutil,os,gzip
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assemble import read,sha,require,BOOK
import runpy

root=Path(sys.argv[1]).resolve()
url=sys.argv[2]
store=Path(sys.argv[3])
manifest=read(root/'explore/manifest.json')
BOOK=manifest['release']['source_commit']
checks={}
def reject(why,fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,TypeError):
        print('Rejected',why);return
    raise AssertionError(why)
manifest_id=sha((root/'explore/manifest.json').read_bytes())
assert manifest_id==read(store/'edition.json')['id']
for name in ('explore/data/units/unit-19.json','explore/data/map.json','explore/stack.svg','architecture/layers.json'):
    data=(root/name).read_bytes()
    if name.endswith('layers.json'):
        d=json.loads(data);d['models'].reverse();data=json.dumps(d).encode()
    else:data=data.replace(BOOK.encode(),b'0'*40)+b' '
    reject(name,lambda:require(sha(data)==manifest['files'][name][0],'changed bytes'))
client=runpy.run_path(str(root/'products/evidence-registry/read_book.py'))
index,packet=client['record'](url,client['EXAMPLE'])
case=packet['node']
assert index['source_commit']==BOOK
# A bad expected digest must reject an otherwise correct source.
ref=case['case_sources'][0]
local=Path('experiments/scifact_three_papers/results.json').resolve()
blob=client['fetch'](local.as_uri(),ref['sha256'])
with tempfile.TemporaryDirectory() as td:
    t=Path(td)
    f=t/'case.json';f.write_bytes(blob+b' ')
    reject('raw case digest',lambda:client['fetch'](f.as_uri(),ref['sha256']))
    for p in ('experiments/training_journeys','experiments/inference_lab'):
        shutil.copytree(root/p,t/p)
    for d,cmd in [('training_journeys',['verify.py']),('training_journeys',['-m','unittest','test_lab.Data','test_lab.Lessons']),('inference_lab',['audit.py']),('inference_lab',['-m','unittest','test_lab.Archive'])]:
        cp=subprocess.run([sys.executable,'-B',*cmd],cwd=t/'experiments'/d,capture_output=True,env={'PATH':os.environ['PATH'],'PYTHONNOUSERSITE':'1'})
        require(cp.returncode==0,cp.stderr[-320:]);print('isolated',d,cmd,'OK')
    for leaf in ('experiments/last_shift/last_shift.zip','products/evidence-registry/asi-stack-reader.zip'):
        source=t/Path(leaf).name
        source.write_bytes(urlopen(url+leaf).read());assert sha(source.read_bytes())==manifest['files'][leaf][0]
        with zipfile.ZipFile(source)as z:
            assert all('..' not in Path(x).parts and not Path(x).is_absolute()for x in z.namelist());z.extractall(t)
    subprocess.run([sys.executable,'-ISB','run.py','--case','LS-07'],cwd=t,check=True,stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable,'-ISB','asi-stack-reader/scripts/read_book.py','--base',url,'--find','parameter-history','--brief'],cwd=t,check=True,stdout=subprocess.DEVNULL)
    print('downloaded LS-07 and reader kit OK')
print('independent legacy, fresh and rollback controls OK')
