"""Check the candidate against a reviewable change set, independent of the v4 build."""
from pathlib import Path
import hashlib, json, gzip, re, collections

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,reason):
    if not ok:raise ValueError(reason)

def styles(paths):
    existing=set(paths)
    aliases={}
    for a,b in read(HERE/'aliases.json').items():
        folder=a.rsplit('/',1)[0]
        targets=sorted(k for k in existing if re.fullmatch(re.escape(folder)+'/bootstrap-[a-f0-9]+[.]min[.]css',k))
        missing={a,b}-existing
        if missing:
            check(len(targets)==1,('ambiguous stylesheet',folder))
            for old in missing:aliases[old]=targets[0]
    return aliases

def inventory(src,old,book):
    policy=read(HERE/'change.json')
    check(book==policy['commit'],'review change set for book')
    oldmeta=read(old/'explore/manifest.json')
    check(sha(old/'explore/manifest.json')==policy['previous'],'unverified previous build')
    for name in ['agent/sections.json','architecture/layers.json','explore/data/legacy.json','products/evidence-registry/knowledge-graph/graph.json.gz']:
        check(sha(old/name)==oldmeta['files'][name][0],name)
    sources=read(ROOT/'sources/source_inventory.json')
    owners=[c for p in read(ROOT/'book_structure.json')['parts'] for c in p['chapters']]
    ids={s['id'] for s in sources}
    check(len(ids)==len(sources) and all(set(c['source_ids'])<=ids for c in owners),'source registration')
    graphfile='products/evidence-registry/knowledge-graph/graph.json.gz'
    graph=json.load(gzip.open(src/graphfile))
    previous=json.load(gzip.open(old/graphfile))
    def nodes(g):return {n['id'] for n in g['nodes']}
    def edges(g):return collections.Counter((e['from'],e['predicate'],e['to']) for e in g['edges'])
    newEdges=edges(graph)-edges(previous)
    check(not edges(previous)-edges(graph) and not nodes(previous)-nodes(graph),'unexpected graph removal')
    check(nodes(graph)-nodes(previous)==set(policy['nodes']),'unexpected graph additions')
    check(sorted([*k,n] for k,n in newEdges.items())==policy['edges'],'unreviewed edge delta')
    check(graph['source_commit']==book and not graph['unresolved'],'graph revision or closure')
    def packets(base):
        volumes=read(base/'agent/sections.json')['volumes']
        return {v['id']+'#'+s['anchor']:(v,s) for v in volumes for s in v['sections']}
    current,before=packets(src),packets(old)
    check(not before.keys()-current.keys() and sorted(current.keys()-before.keys())==policy['headings'],'unexpected changed heading set')
    for k,(v,s) in current.items():
        p=src/s['file'];row=read(p)
        check(row['source_commit']==book and row['url'].endswith(v['path']+'#'+s['anchor']),k)
        if k in before:check(before[k][0]['path']==v['path'],k)
    for k in ('architecture/layers.json',):
        check(sha(src/k)==sha(old/k),'changed model table')
    counts=dict(sources=len(ids),assignments=sum(len(c['source_ids']) for c in owners),headings=len(current),
                nodes=len(graph['nodes']),edges=len(graph['edges']),unresolved=len(graph['unresolved']),
                manuscripts=len(list((src/'papers').glob('*.html')))-1)
    check(counts==policy['counts'],counts)
    return counts
