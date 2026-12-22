"""Separate directory comparison, editorial delta, exact source and delivery census."""
from pathlib import Path
import sys,subprocess,gzip,json,collections,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import candidate
from candidate import read,identity
first,second,v4,inputs=map(Path,sys.argv[1:5])
a,b=[candidate.inspect(p,identity(p/'candidate.json')) for p in (first,second)]
assert first.resolve()!=second.resolve() and a==b
assert a['adapter']==candidate.git('rev-parse','HEAD') and not candidate.git('status','--porcelain')
assert identity(first/'candidate.json')==identity(second/'candidate.json')
for d in ['stage','objects']:
    contents=lambda path:{str(f.relative_to(path)):identity(f) for f in (path/d).rglob('*') if f.is_file() and f.name!='.DS_Store'}
    assert contents(first)==contents(second)
S=first/'site'
m=read(S/'explore/manifest.json')
old=read(v4/'explore/manifest.json')
assert a['previous']==identity(v4/'explore/manifest.json')==read(inputs/'v4/edition.json')['id']
for k,(h,n,*_) in old['files'].items():
    assert identity(v4/k)==h,k
    assert k in m['files'],k
for k,v in read(Path('atlas/aliases.json')).items():
    for root in ['','latest/']:assert identity(S/(root+k))==identity(S/(root+v))
leaf='agent/sections/unit-19/architecture-tournaments-need-full-costs.json'
old_route=leaf.replace('/sections/','/compact/')
for prefix in ('','latest/'):
    if m['files'][prefix+old_route][3].startswith('atlas/'):
        assert read(S/(prefix+old_route))==dict(read(S/(prefix+leaf)),subsections=[])
for k,v in m['files'].items():
    if k.startswith('latest/'):assert v[0]==m['files'][k[7:]][0]
assert read(S/'explore/data/legacy.json')['models']==read(v4/'explore/data/legacy.json')['models']
assert read(S/'explore/data/legacy.json')['units']==read(v4/'explore/data/legacy.json')['units']
g=json.load(gzip.open(S/'products/evidence-registry/knowledge-graph/graph.json.gz'))
subjects={n['id'] for n in g['nodes']};count=collections.Counter()
for e in g['edges']:
    assert {e['from'],e['to']}<=subjects
    count.update([e['from'],e['to']])
assert not g['unresolved']
mapping=[e for e in g['edges'] if e['to']=='source:ext_shaw_transformer_mdl_2026' and e['predicate']=='maps_source_passage']
assert len(mapping)==2 and all(e['qualifiers']['evidence_effect']=='none' for e in mapping)
assert len(read(S/'explore/history.json')['pages'])==115
assert len(read(S/'reader/route-map.json')['routes'])==89
assert len(read(S/'explore/data/map.json')['nodes'])==26
print(json.dumps(dict(pair=2,manifest=a['manifest'],files=len(m['files'])+1,old=len(old['files'])+1,
    counts=a['counts'],isolated=sorted(subjects-set(count)),mappings=mapping,legacyUnits=26)))
