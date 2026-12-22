"""Edition-pinned, read-only ASI Stack discovery. Python 3.9+, no dependencies."""
import argparse, hashlib, json, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

PIN = {}

def fold(s):
    return ' '.join(unicodedata.normalize('NFKC',s).lower().split())

def shard(s,mod=256):
    n=0
    for c in fold(s):n=(n*31+ord(c))%mod
    return '%02x'%n

def words(s):
    return ' '.join(re.findall(r'\d+(?:\.\d+)?|[^\W\d_]+',fold(s)))

class Reader:
    def __init__(self,base):
        self.base=base
        self.cache={}
        self.requests=self.bytes=0
    def read(self,path,digest):
        if not digest:raise ValueError('Resource outside edition')
        if path not in self.cache:
            if self.base.startswith(('http://','https://')):
                with urlopen(self.base.rstrip('/')+'/'+quote(path),timeout=12) as f:data=f.read()
            else:data=(Path(self.base)/path).read_bytes()
            self.requests+=1
            self.bytes+=len(data)
            if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Changed input')
            obj=json.loads(data)
            if obj.get('source_commit',obj.get('book'))!=PIN['book']:raise ValueError('Revision mismatch')
            self.cache[path]=obj
        return self.cache[path]
    def get(self,path):
        k=shard(path)
        index=self.read('explore/integrity/'+k+'.json',PIN['pins'][k])
        return self.read(path,index['entries'].get(path))
    def rank(self,q,d):
        def normalized(t):return re.sub('(ied|ing|ed|es|s)$','',t) if len(t)>5 else t
        terms=set(map(normalized,q.split()))
        hints=[]
        for a,b,row in d['subjects']:
            left,right=terms.intersection(a),terms.intersection(b)
            n=len(left|right)
            if left and right and n>=2:hints.append((n+1/(len(a)+len(b)),row))
        if hints:return [r for _,r in sorted(hints,key=lambda v:-v[0])[:3]]
        ts=list(dict.fromkeys(normalized(w) for w in q.split() if len(w)>2 and w not in d['stop']))[:6]
        scores={}
        for t in ts:
            for key,w in self.get('explore/terms/'+shard(t)+'.json')['entries'].get(t,[]):
                scores[key]=scores.get(key,0)+w
        return [self.get('explore/landing/%02x.json'%(k%256))['rows'][k//256] for k in
               sorted(scores,key=lambda k:(-scores[k],k))[:2] if scores[k]>=130]
    def search(self,q):
        q=q.strip()
        if not 0<len(q)<=320:raise ValueError('Expected 1–320 characters')
        def simple(x):
            return ' '.join(re.findall(r'[^\W_]+',''.join(c for c in unicodedata.normalize('NFKD',x.lower()) if not unicodedata.combining(c))))
        def address(name):
            items=self.get('explore/addresses/'+shard(name,1024)+'.json')['entries'].get(fold(name),[])
            return [r for r in items if r[0]==name] or items
        m=re.fullmatch(r'(?:arxiv:\s*|https?://(?:www\.)?arxiv\.org/(?:abs|pdf)/)?(\d{4}\.\d{4,5})(v\d+)?(?:\.pdf)?(?:[#?].*)?',q,re.I)
        work,version=m.groups() if m else (re.sub(r'^(https?://(dx\.)?doi\.org/|doi:\s*)','',q,flags=re.I),None)
        rows=address(work)
        phrase=simple(q)
        if not rows and len(phrase.split())<=9 and not re.fullmatch(r'\S*[:/#]\S*',q):
            rows=address(phrase)
            word=next((w for w in phrase.split() if len(w)>3),None)
            if not rows and word and 1<len(phrase.split())<=15:
                rows=[r for r in address('~'+word) if ' '+phrase+' ' in ' '+simple(r[1])+' ']
        if rows:
            if version and not all(version.lower() in re.split('[, ]',r[4]) for r in rows):
                return rows,'Edition mismatch. '+version+' is not documented as reviewed. Related work only.'
            return rows,'Exact address or alias. Follow the indicated record.'
        if re.fullmatch(r'\S*[:/#]\S*',q):return [],'No such identifier in this edition.'
        d=self.get('explore/seek.json')
        i=d['intents']
        t=words(q)
        token=re.sub(r'^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?','',t)
        if token in i['clarify']:return [],i['clarify'][token]
        topics=[x for x in t.split() if x in i['clarify']]
        specific=[x for x in topics if x not in i['broad'].split()]
        target=specific[0] if len(specific)==1 else next((w for w in topics if w not in ('test','change','cost')),topics[-1] if topics else None)
        if target and not set(t.split())-{target}-set(i['broad'].split())-set('test change cost good cheaper trial proof it travel gets which should who a do'.split()):return [],i['clarify'][target]
        matches=lambda a,b:all(re.search('(?:^| )('+s+')',t) for s in (a,b))
        quick={r[0]:r for r in d['quick']}
        for _,a,b,why in i['limits']:
            if matches(a,b):return ([quick['notice-budget']] if re.search('where do i try|can i practice|can i try',t) else []),why
        found=[(quick[k],why) for _,a,b,k,why in i['families'] if matches(a,b) and k in quick]
        found.extend((quick[k],why) for a,b,k,why in i['topics'] if matches(a,b))
        ranked=self.rank(t,d)
        if found:
            if found[0][1]==next(x[-1] for x in i['families'] if x[0]=='model reference') and found[0][0][0]=='parameter-history':ranked.insert(0,quick['architecture-reference'])
            results=[found[0][0],*ranked,*(r for r,_ in found[1:])]
            return [r for j,r in enumerate(results) if r[2] not in [p[2] for p in results[:j]]],found[0][1]
        if t in ('gemma','qwen','deepseek','huginn','ouro'):
            return [r for r in quick.values() if r[3]=='Model' and words(r[1]).startswith(t)],'Checkpoint family'
        literal=set(t.split())
        terms=literal.copy()
        for group in d['groups']:
            if terms.intersection(group.split()):terms.update(group.split())
        def pairs(rules,vocab,stem=lambda w:w):
            for k,left,right in rules:
                a,b=(vocab.intersection(map(stem,g.split())) for g in (left,right))
                if a and b and len(a|b)>1 and k in quick:yield k
        stem=lambda w:re.sub('(ing|ed|es|s)$','',w) if len(w)>5 else w
        ids=list(pairs(d['symptoms'],literal)) or list(pairs(d['activities'],set(map(stem,literal)),stem))
        ids.extend(pairs(d['rules'],terms))
        if ranked:
            lead=[quick[k] for k in dict.fromkeys(ids)]
            results=lead[:1]+ranked+lead[1:]
            return [r for j,r in enumerate(results) if r[2] not in [p[2] for p in results[:j]]],'Related passage · topic or text match'
        if not ids:
            terms={x for x in simple(q).split() if len(x)>3}-set('that this what when where which from have does with would about should could there then will their into show need they than your some more make were book'.split())
            if terms:
                hits=[(len(terms.intersection(row[6].split())),row[:6]) for row in self.get('explore/topics.json')['rows']]
                choices=[row for count,row in sorted(hits,key=lambda x:-x[0]) if count>=min(2,len(terms))][:5]
                if choices:return choices,'Shared terms in the chapter question or title'
        return [quick[k] for k in dict.fromkeys(ids)],'Practice or analysis' if ids else 'No matching record.'
    def open(self,row):
        k,_,url,kind=row[:4]
        if kind=='Passage' and len(row)>6:k=row[6]
        if kind=='Passage' and '#' in k:
            file='agent/sections/'+k.replace('#','/')+'.json'
            obj=self.get(file)
            if not obj['url'].endswith(url):raise ValueError('Wrong anchor')
            return dict(citation=self.get('explore/citations/'+k.split('#')[0]+'.json')['records'][k.split('#')[1]] if PIN['library'] else None,heading=obj['heading'],excerpt=obj['text'][:2000],truncated=len(obj['text'])>2000,
                        tables=len(obj.get('tables',[])),continuation='/'+file)
        if kind in ('Study','Claim','Forecast'):
            data=self.get('explore/'+('claims' if kind=='Claim' else 'frontier')+'.json')
            for r in data['records']:
                if r['id']==re.sub('^(study|claim):','',k):return r
        if kind=='Source' and PIN['library']:
            for r in self.get('explore/sources/'+shard(k[7:])+'.json')['entries'].values():
                if 'source:'+r['id']==k:return r
        if ':' in k:
            return self.get('explore/records/'+shard(k)+'.json')['entries'].get(k,{'open':url})
        return {'open':url,'limit':'Consult the linked resource for the full record.'}
    def query(self,q,follow=False):
        start=(self.requests,self.bytes)
        rows,reason=self.search(q)
        matches=[]
        for k,title,url,kind,hint,*op in rows:
            if kind=='Passage' and len(op)>1:k=op[1]
            matches.append(dict(id=k,title=title,url=url,kind=kind,edition=PIN['book'],scope=hint,
                evidence='Reading lead. Check underlying support.',provenance='Edition directory',
                follow=dict(name=op[0] if op else 'passage',arguments=dict(id=k,revision=PIN['book']))))
        result=dict(revision=PIN['book'],reason=reason,matches=matches)
        result['total']=len(rows)
        if follow:
            if len(rows)!=1:raise ValueError('Use a single precise ID from the directory')
            result['record']=self.open(rows[0])
        result['trace']=dict(requests=self.requests-start[0],bytes=self.bytes-start[1])
        return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('queries',nargs='+')
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    try:
        client=Reader(args.base)
        print(json.dumps(dict(queries=[client.query(q,args.open) for q in args.queries]),ensure_ascii=False))
    except (OSError,ValueError) as e:
        sys.exit('Transport failure' if isinstance(e,OSError) else str(e))
