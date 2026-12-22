"""Small versioned buckets. A query string is never sent to a search server."""
import unicodedata,collections,json,gzip
from pathlib import Path
from urllib.parse import unquote,parse_qs,urlsplit

def fold(s):
    return ' '.join(unicodedata.normalize('NFKC',s).lower().split())

def shard(s):
    n=0
    for ch in fold(s):
        n=(n*31+ord(ch))%256
    return f'{n:02x}'

def install(out,save,book):
    read=lambda p:json.loads((out/p).read_bytes())
    data=read('directory.json')['rows']
    quick=read('seek.json')['quick']
    front=read('frontier.json')['records']
    full={r[2]:r[0] for r in data if '#' in r[0]}
    additions=[[r['id'],r['claim'],'/explore/frontier/#'+r['id'],'Forecast' if r['id'].startswith('forecast-') else 'Study',r['limit'][:160]] for r in front]
    buckets=collections.defaultdict(lambda:collections.defaultdict(list))
    def put(key,item):
        if not key or len(key)>320:return
        group=buckets[shard(key)][fold(key)]
        if item not in group:group.append(item)
    byTerm={url:i for i,_,url,k,_ in data if k=='Term' and i.startswith('concept:')}
    for ident,title,url,kind,hint in data+quick+additions:
        stable=byTerm.get(url,full.get(url,ident))
        if kind=='Passage' and stable.startswith('evidence_passage:'):kind='Evidence passage'
        action='inspect_claim' if kind in ('Study','Claim','Forecast') else 'passage'
        row=[stable,title,url,kind,hint,action]
        if ident=='atlas-corrected-decision' and title=='Revised Atlas decision':continue
        put(ident,row);put(title,row)
        if ':' in ident:put(ident.split(':',1)[1],row)
        if kind in ('Reader','Chapter','Model','Paper','Forecast','Passage'):
            prefix={'Model':'checkpoint'}.get(kind,kind.lower())
            put(prefix+':'+ident,row)
    if (out/'sources.json').is_file():
        for s in read('sources.json')['records']:
            row=['source:'+s['id'],s['title'],s['path'],'Source',s['status'],'passage']
            for k in s['aliases']:
                if k!='source:'+s['id']:
                    group=buckets[shard(k)][fold(k)]
                    group[:]=[x for x in group if x[0]!=row[0]]
                    put(k,row)
    for i in range(256):
        key=f'{i:02x}'
        save(out/'addresses'/(key+'.json'),dict(book=book,schema='addresses/1',entries=buckets[key]))
    save(out/'address-index.json',dict(book=book,schema='addresses/1',buckets=256,rows=len(data),quick=len(quick)))
    graph=json.load(gzip.open(out.parent/'products/evidence-registry/knowledge-graph/graph.json.gz'))
    relations=collections.defaultdict(list)
    for edge in graph['edges']:
        for key,other in [('from','to'),('to','from')]:
            if edge['predicate']!='declares_dependency':
                relations[edge[key]].append([key,edge['predicate'],edge[other]])
    docs=collections.defaultdict(dict)
    for node in graph['nodes']:
        identifier=node['id']
        docs[shard(identifier)][identifier]=dict(node=node,links=relations[identifier][:12],total=len(relations[identifier]))
    for key,entries in docs.items():
        save(out/'records'/(key+'.json'),dict(book=book,entries=entries))

def bind(out,save,book):
    """Pin the small index in each client. Never trust the edition string alone."""
    from hashlib import sha256
    here=Path(__file__).parent
    table=collections.defaultdict(dict)
    for path in ['citations/*.json','citation-index.json','seek.json','addresses/*.json','records/*.json','frontier.json','claims.json',
                 'sources.json','sources/*.json','calculator.json','downloads.json','paths.json','history.json']:
        for f in out.glob(path):
            name=f.relative_to(out.parent).as_posix()
            table[shard(name)][name]=sha256(f.read_bytes()).hexdigest()
    for f in (out.parent/'agent/sections').glob('*/*.json'):
        name=f.relative_to(out.parent).as_posix()
        table[shard(name)][name]=sha256(f.read_bytes()).hexdigest()
    pins={}
    for k,row in table.items():
        f=out/'integrity'/(k+'.json')
        save(f,dict(book=book,entries=row))
        pins[k]=sha256(f.read_bytes()).hexdigest()
    binding=json.dumps(dict(book=book,pins=pins,library=int((out/'sources.json').exists())),sort_keys=True,separators=(',',':'))
    js='const trustedEdition='+binding+';\n'+(here/'web/resolve.js').read_text()
    (out/'resolve.js').write_text(js)
    (out/'citations.js').write_text(js+(here/'web/citations.js').read_text())
    api=(out/'calculator.js').read_text()+js+(here/'edge/tools.js').read_text()
    (out/'tools.js').write_text(api)
    (out/'research.cjs').write_text(api+(here/'edge/cli.cjs').read_text())
    (out/'lookup.py').write_text((here/'lookup.py').read_text().replace("PIN = {}",'PIN = '+binding))
