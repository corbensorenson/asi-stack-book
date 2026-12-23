"""Check the candidate against a reviewable change set, independent of the v4 build."""
from pathlib import Path
import hashlib, json, gzip, re, collections

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,reason):
    if not ok:raise ValueError(reason)

def _stylesheet(existing,folder):
    targets=[k for k in existing if re.fullmatch(re.escape(folder)+'/bootstrap-[a-f0-9]+[.]min[.]css',k)]
    check(len(targets)==1,('ambiguous stylesheet',folder))
    return targets[0]

def styles(paths):
    existing=set(paths)
    aliases={}
    for a,b in read(HERE/'aliases.json').items():
        folder=a.rsplit('/',1)[0]
        missing={a,b}-existing
        if missing:
            target=_stylesheet(existing,folder)
            for old in missing:aliases[old]=target
    return aliases

# The v6 stylesheet names are additional bookmarks, independent of the v4 pairs.
_V6_STYLES = (
    'site_libs/bootstrap/bootstrap-c4a7cd4694e15ffd9d5e20c56b21cf08.min.css',
    'reader/site_libs/bootstrap/bootstrap-25d41b4dafbbcd7b6fc2ea3a1d1d7457.min.css',
    'papers/site_libs/bootstrap/bootstrap-2fcca83e8ddcdc6daa376ea923afaa8f.min.css',
)
# The public root stylesheet changed since v6. Keep both the Linux release
# name and its macOS equivalent when Quarto generates the other one.
_PAGES_STYLES = (
    'site_libs/bootstrap/bootstrap-ad7c51cbb36304dcd572cfaa02f291dd.min.css',
    'site_libs/bootstrap/bootstrap-86f8e1d13dbc029c3b0ee692ed55d3f6.min.css',
)
_TOURNAMENT = 'agent/compact/unit-19/architecture-tournaments-need-full-costs.json'

def compatibility(paths):
    existing=set(paths)
    aliases=styles(existing)
    for key in _V6_STYLES + _PAGES_STYLES:
        if key in existing:continue
        folder=key.rsplit('/',1)[0]
        aliases[key]=_stylesheet(existing,folder)
    if _TOURNAMENT not in existing:
        # A former child became a sibling. Preserve the compact interface using
        # the current leaf, without attributing the old child to it.
        source=_TOURNAMENT.replace('/compact/','/sections/')
        check(source in existing,'missing tournament passage')
        aliases[_TOURNAMENT]=source
    return aliases

def compatibility_bytes(key,content,book):
    if key!=_TOURNAMENT:return content
    packet=json.loads(content)
    check(packet['source_commit']==book and packet['url'].endswith(
        '/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#architecture-tournaments-need-full-costs')
        and 'subsections' not in packet,'invalid tournament revision or identity')
    return json.dumps(dict(packet,subsections=[]),ensure_ascii=False,separators=(',',':')).encode()

def inventory(src,old,book):
    policy=read(HERE/'change.json')
    # A release can change its own adapter without changing a book input.
    # Keep the exact CI bundle pin and reject any other Git tree difference.
    if book != policy['commit']:
        import subprocess
        check(re.fullmatch('[0-9a-f]{40}',book),'invalid book revision')
        subprocess.run(['git','merge-base','--is-ancestor',policy['commit'],book],cwd=ROOT,check=True)
        subprocess.run(['git','diff','--quiet',policy['commit'],book,'--','.',':(exclude)atlas/'],cwd=ROOT,check=True)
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
    oldkeys={v['path']+'#'+s['anchor'] for v,s in before.values()}
    newkeys={v['path']+'#'+s['anchor'] for v,s in current.values()}
    check(oldkeys-newkeys==set(policy['moves']) and all(set(a)<=newkeys for a in policy['moves'].values()),'unexpected transition')
    check(sorted(current.keys()-before.keys())==policy['headings'],'unexpected changed heading set')
    for k,(v,s) in current.items():
        p=src/s['file'];row=read(p)
        check(row['source_commit']==book and row['url'].endswith(v['path']+'#'+s['anchor']),k)
        if k in before:check(before[k][0]['path']==v['path'] or before[k][0]['path']+'#'+s['anchor'] in policy['moves'],k)
    for k in ('architecture/layers.json',):
        model_delta(read(old/k),read(src/k),policy['models'])
    counts=dict(sources=len(ids),assignments=sum(len(c['source_ids']) for c in owners),headings=len(current),
                nodes=len(graph['nodes']),edges=len(graph['edges']),unresolved=len(graph['unresolved']),
                manuscripts=len(list((src/'papers').glob('*.html')))-1)
    check(counts==policy['counts'],counts)
    return counts


def model_delta(old,new,approved):
    def index(data):
        result={r['id']:r for r in data['models']}
        check(len(result)==len(data['models']),'duplicate model')
        return result
    a,b=index(old),index(new)
    check(set(a)<=set(b),'missing model')
    check({k:v for k,v in old.items() if k not in ('as_of','models')}=={k:v for k,v in new.items() if k not in ('as_of','models')},'unreviewed table semantics')
    changes={k:dict(old=a.get(k),new=r) for k,r in b.items() if a.get(k)!=r}
    check(changes==approved,'unreviewed model update')
    check(old==new or changes and new['as_of']>old['as_of'],'unversioned model update')
    for row in changes.values():
        r=row['new']
        check(r['revision'] and r['evidence'] and r['config'] and r['context_limit']>0,'missing model provenance')
        check(r['blocks']==len(r['pattern']) and dict(collections.Counter(r['pattern']))==r['counts'],'schedule')
        check(all(type(r[k])==int and r[k]>0 for k in ('width','blocks','head_dim','q_heads','kv_heads')),'dimensions')
        check(r['applications']==r['blocks']+(r['loop_core'] or 0)*((r['passes'] or 1)-1),'repetition')
    return changes
