"""Small versioned buckets. A query string is never sent to a search server."""
import re,unicodedata,collections,json,gzip
from pathlib import Path
from urllib.parse import unquote,parse_qs,urlsplit

def fold(s):
    return ' '.join(unicodedata.normalize('NFKC',s).lower().split())

def shard(s,mod=256):
    n=0
    for ch in fold(s):
        n=(n*31+ord(ch))%mod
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
        group=buckets[shard(key,2048)][fold(key)]
        if item not in group:group.append(item)
    import reviews
    reviewed=reviews.install(out,save,book,put,data)
    import registry_readings
    registry=list(registry_readings.sections(out.parent))
    for row,_ in registry:
        put(row[0],row)
    byTerm={url:i for i,_,url,k,_ in data if k=='Term' and i.startswith('concept:')}
    seek=read('seek.json')
    additions.extend(seek.get('activitiesIndex',[]))
    import lexicon
    for item in read('downloads.json')['records']:
        row=lexicon.kit_row(item)
        additions.append(row)
        put(item['title'],row)
    for group in ('guides','architecture'):
        additions.extend(r for _,_,r in seek.get(group,[]))
    for ident,title,url,kind,hint,*extra in data+quick+additions:
        # One claim may also have a directory node. The reviewed record
        # carries that graph link and retains its title as a lookup alias.
        if ident in reviewed:continue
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
    def simple(x):
        return ' '.join(re.findall(r'[^\W_]+', ''.join(c for c in unicodedata.normalize('NFKD',x.lower()) if not unicodedata.combining(c))))
    def term(name,row):
        if name:put(simple(name),row)
    core=[]
    for c in read('claims.json')['records']:
        if not c.get('question'):continue
        row=['claim:'+c['id'],c['question'],c.get('exercise',c['source']),'Claim',c['limit'],'inspect_claim']
        put(c['question'],row);term(c['question'],row)
        core.append([*row,simple(c['question']+' '+c['id'].replace('.core',''))])
    save(out/'topics.json',dict(book=book,rows=core))
    for unit in json.loads((out.parent/'reader/conclusion-claim-crosswalk.json').read_bytes())['units']:
        row=next(r for r in quick if r[0]==unit['unit_id'])
        put(unit['central_question'],row+['passage'])
    if (out/'sources.json').is_file():
        for s in read('sources.json')['records']:
            row=['source:'+s['id'],s['title'],s['path'],'Source',s['year']+' · '+s['credit'][:80]+' · '+s['version'],'passage']
            for k in sorted(set(s['aliases']+[s['title']])):
                if k=='source:'+s['id']:continue
                for name in sorted({k,simple(k)}):
                    group=buckets[shard(name,2048)][fold(name)]
                    group[:]=[x for x in group if x[0]!=row[0]]
                    put(name,row)
            title=s['title'].split()
            if len(title)>5:
                put(' '.join(title[:5]),row)
                term(' '.join(title[:5]),row)
            # Index contiguous fragments by their first meaningful word.
            for token in sorted(set(simple(s['title']).split())):
                if len(token)>3:put('~'+token,row)
    # Keep manuscript questions distinct from identifiers and aliases.
    # Repeated wording retains all originating passages in reading order.
    questions=collections.defaultdict(lambda:collections.defaultdict(list))
    for v in read('../agent/sections.json')['volumes']:
        for s in v['sections']:
            row=[v['id']+'#'+s['anchor'],s['heading'],'/'+v['path']+'#'+s['anchor'],
                 'Passage',v['title'],'passage']
            body=read('../'+s['file'])['text']
            for sentence in re.findall(r'[^.!?\n]+\?',body):
                key=fold(sentence.strip(' “"'))
                if len(key.split())<5 or len(key)>320:continue
                matches=questions[shard(key,2048)][key]
                if row not in matches:matches.append(row)
    graph=json.load(gzip.open(out.parent/'products/evidence-registry/knowledge-graph/graph.json.gz'))
    import readings
    related=readings.addresses(out.parent,buckets,put,{r['id']:r for r in graph['nodes']})
    for i in range(2048):
        key=f'{i:02x}'
        data=dict(book=book,schema='addresses/1',entries=buckets[key],questions=questions[key])
        if key in related:data['readings']=related[key]
        save(out/'addresses'/(key+'.json'),data)
    save(out/'address-index.json',dict(book=book,schema='addresses/1',buckets=2048,rows=len(data),quick=len(quick)))
    relations=collections.defaultdict(list)
    for edge in graph['edges']:
        for key,other in [('from','to'),('to','from')]:
            if edge['predicate']!='declares_dependency':
                relations[edge[key]].append([key,edge['predicate'],edge[other]])
    docs=collections.defaultdict(dict)
    for node in graph['nodes']:
        identifier=node['id']
        docs[shard(identifier)][identifier]=dict(node=node,links=relations[identifier][:12],total=len(relations[identifier]))
    for row,parts in registry:
        key,heading,url=row[:3]
        entries=docs[shard(key)]
        if key in entries:raise ValueError('Evidence record collision '+key)
        excerpt=' '.join(parts)
        entries[key]=dict(id=key,heading=heading,excerpt=excerpt[:2000],
                          truncated=len(excerpt)>2000,continuation=url,limit=row[4])
    for key,entries in docs.items():
        save(out/'records'/(key+'.json'),dict(book=book,entries=entries))

def pack_rules(s):
    """Minimize JSON bytes over the available non-overlapping copies.

    All inputs are ASCII JSON. Quotes and backslashes need a JSON escape
    and a literal @ needs doubling. A shorter copy can leave a much better
    match at the next position. The decoder and reference format stay fixed.
    """
    alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
    prefix=collections.defaultdict(lambda:collections.deque(maxlen=24))
    matches=[]
    for i in range(len(s)):
        start=0;length=0
        for j in reversed(prefix[s[i:i+6]]):
            if j+6>i:continue
            n=6
            while n<69 and j+n<i and i+n<len(s) and s[j+n]==s[i+n]:n+=1
            if n>length:start,length=j,n
        matches.append((start,length))
        if i+6<=len(s):prefix[s[i:i+6]].append(i)

    cost=[0]*(len(s)+1)
    step=bytearray([1])*len(s)
    for i in reversed(range(len(s))):
        cost[i]=cost[i+1]+1+(s[i] in '"\\@')
        for n in range(6,matches[i][1]+1):
            if 5+cost[i+n]<cost[i]:
                cost[i]=5+cost[i+n]
                step[i]=n

    out=[];i=0
    while i<len(s):
        length=step[i]
        if length==1:
            out.append('@@' if s[i]=='@' else s[i])
        else:
            start=matches[i][0]
            out.append('@'+alphabet[start>>12]+alphabet[start>>6&63]+alphabet[start&63]+alphabet[length-6])
        i+=length
    return ''.join(out)


def pack_evidence(record):
    """Share repeated explanation text. Keep the edition readable before decoding."""
    payload={k:v for k,v in record.items() if k!='book'}
    raw=json.dumps(payload,ensure_ascii=True,separators=(',',':'))
    if 256<len(raw)<=64**3:
        packed=pack_rules(raw)
        if len(json.dumps(packed))+20<len(json.dumps(payload,ensure_ascii=False).encode()):
            return dict(book=record['book'],evidenceWire=packed)
    return record


def pack_postings(index):
    """Two base-80 digits per section. Retain JSON lists if a future book outgrows them."""
    if 'members' not in index or 'subjects' not in index:return
    digits='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_!#$%&()*+,./:;=?'
    def pair(n):
        return digits[n//80]+digits[n%80]
    def valid(n):
        return type(n) is int and 0<=n<6400
    groups=index['members']
    subjects=index['subjects']
    if not all(valid(n) for group in groups for n in group):return
    if not all((valid(k) or isinstance(k,str)) and valid(n) and n<80 for k,n in subjects):return
    # A named activity has no ordinal. Keep its literal ID in encounter order.
    names=[k for k,n in subjects if isinstance(k,str)]
    keys=''.join(('~~' if isinstance(k,str) else pair(k))+digits[n] for k,n in subjects)
    compact=[[''.join(map(pair,group)) for group in groups],keys,names]
    if len(json.dumps(compact))<len(json.dumps([groups,subjects])):
        index['postings80']=compact
        del index['members'],index['subjects']


def pack_search(index):
    """Share repeated words in routing rules and guides. Preserve exact keys, URLs and IDs."""
    if 'vocabulary' in index:return
    pack_postings(index)
    counts=collections.Counter()
    def visit(value,apply):
        if isinstance(value,str):return apply(value)
        if isinstance(value,list):return [visit(v,apply) for v in value]
        if isinstance(value,dict):return {k:visit(v,apply) for k,v in value.items()}
        return value
    def fields(apply):
        index['intents']=visit(index['intents'],apply)
        if 'selection' in index:index['selection']=visit(index['selection'],apply)
        for row in index.get('activitiesIndex',[]):row[4]=apply(row[4])
        for row in index['guides']+index.get('architecture',[]):
            row[0],row[1],row[2][4]=map(apply,(row[0],row[1],row[2][4]))
    def count(s):
        counts.update(re.findall('[A-Za-z]{5,}',s))
        return s
    fields(count)
    alphabet='0123456789abcdefghijklmnopqrstuvwxyz'
    # Each use costs three bytes, each dictionary entry a word and a space.
    savings=[((len(t)-3)*n-len(t)-1,t) for t,n in counts.items()]
    # The second pass already copies most long phrases. A large word table
    # charges for many of those same words again. Keep the highest savings.
    words=[t for saving,t in sorted(savings,reverse=True) if saving>0][:384]
    refs={t:'~'+alphabet[i//36]+alphabet[i%36] for i,t in enumerate(words)}
    fields(lambda s:re.sub('[A-Za-z]{5,}',lambda m:refs.get(m[0],m[0]),s.replace('~','~~')))
    index['vocabulary']=' '.join(words)
    # Store repeated titles and route prefixes once. Preserve array order
    # (including identical records) and keep the search identity outside.
    route_keys=('quick','guides','architecture','activitiesIndex','files')
    directory={k:index[k] for k in route_keys if k in index}
    original=json.dumps(directory,ensure_ascii=False,separators=(',',':'))
    payload=json.dumps(directory,ensure_ascii=True,separators=(',',':'))
    if 256<len(payload)<=64**3:
        packed=pack_rules(payload)
        if len(json.dumps(packed))+16<len(original.encode()):
            index['routesWire']=packed
            for k in directory:del index[k]
    # Regex fragments and punctuation repeat even after word substitution.
    # ASCII offsets agree in Python and JS. Leave the sense directory visible.
    rules={k:v for k,v in index['intents'].items() if k not in ('clarify','boundary')}
    raw=json.dumps(rules,ensure_ascii=True,sort_keys=True,separators=(',',':'))
    if 256<len(raw)<=64**3:
        packed=pack_rules(raw)
        if len(json.dumps(packed))+12<len(raw):
            index['wire']=packed
            for k in rules:del index['intents'][k]


def bind(out,save,book,reading=False,frontend=None):
    """Pin the small index in each client. Never trust the edition string alone."""
    from hashlib import sha256
    from base64 import b64encode
    here=Path(__file__).parent
    index=json.loads((out/'seek.json').read_bytes())
    pack_search(index)
    save(out/'seek.json',index)
    table=collections.defaultdict(dict)
    # The long chapter paths belong to opening a passage. Keep them out
    # of term lookups without increasing the total number of pinned keys.
    search_buckets,section_buckets=896,128
    # Omit repeated directory names and the common suffix on the wire.
    # The path used to read and shard a resource stays unchanged.
    folders=['explore','explore/terms','explore/addresses','explore/landing','explore/senses',
             'explore/sources','explore/records','explore/guides','explore/citations']
    for path in ['senses/*.json','guides/*.json','terms/*.json','landing/*.json','topics.json','citations/*.json','citation-index.json','seek.json','addresses/*.json','records/*.json','frontier.json','claims.json','reviews.json','evidence-*.json',
                 'sources.json','sources/*.json','calculator.json','downloads.json','paths.json','history.json','history-v6.json','history-preview.json','history-v9.json','history-v11.json','history-v29.json','history-v31.json','directory.json','bookmark-map.json','collections.json','words-*.json']:
        for f in out.glob(path):
            name=f.relative_to(out.parent).as_posix()
            directory,_,base=name.rpartition('/')
            key=str(folders.index(directory))+'/'+base.removesuffix('.json')
            entries=table[shard(name,search_buckets)]
            if key in entries or not base.endswith('.json'):raise ValueError(name)
            # Keep all 32 bytes, saving twenty characters per search entry.
            entries[key]=b64encode(sha256(f.read_bytes()).digest()).decode('ascii')
    for f in (out.parent/'agent/sections').glob('*/*.json'):
        name=f.relative_to(out.parent).as_posix()
        table['s'+shard(name,section_buckets)][name]=sha256(f.read_bytes()).hexdigest()
    pins={}
    for k,row in table.items():
        f=out/'integrity'/(k+'.json')
        save(f,dict(book=book,entries=row))
        pins[k]=sha256(f.read_bytes()).hexdigest()
    binding=json.dumps(dict(book=book,frontend=frontend,reading=int(reading),pins=pins,folders=folders,searchDigest="base64",buckets=search_buckets,sectionBuckets=section_buckets,library=int((out/'sources.json').exists())),sort_keys=True,separators=(',',':'))
    js='const trustedEdition='+binding+';\n'+(here/'web/resolve.js').read_text()+'\n'+(here/'web/rank.js').read_text()
    (out/'resolve.js').write_text(js)
    (out/'citations.js').write_text('const citations=(()=>{\n'+js+(here/'web/citations.js').read_text()+'\nreturn citations;})();\n')
    api=(out/'calculator.js').read_text()+js+(here/'edge/tools.js').read_text()
    (out/'tools.js').write_text(api)
    (out/'research.cjs').write_text(api+(here/'edge/cli.cjs').read_text())
    (out/'lookup.py').write_text((here/'lookup.py').read_text().replace("PIN = {}",'PIN = '+binding))
