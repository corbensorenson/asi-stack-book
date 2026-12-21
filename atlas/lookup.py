"""Edition-pinned, read-only ASI Stack discovery. Python 3.9+, no dependencies."""
import argparse, hashlib, json, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

PIN = {}

def fold(s):
    return ' '.join(unicodedata.normalize('NFKC',s).lower().split())

def shard(s):
    n=0
    for c in fold(s):n=(n*31+ord(c))%256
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
    def search(self,q):
        q=q.strip()
        if not 0<len(q)<=320:raise ValueError('Expected 1–320 characters')
        idx=self.get('explore/addresses/'+shard(q)+'.json')
        rows=idx['entries'].get(fold(q),[])
        if rows:return [r for r in rows if r[0]==q] or rows,'Exact address or alias. Follow the indicated record.'
        if re.fullmatch(r'\S*[:/#]\S*',q):return [],'No such identifier in this edition.'
        d=self.get('explore/seek.json')
        i=d['intents']
        t=words(q)
        token=re.sub(r'^(tell me about|what about|explain|help with|show me|how about|what is|which|i need help with) (the )?','',t)
        if token in i['clarify']:return [],i['clarify'][token]
        matches=lambda a,b:all(re.search('(?:^| )('+s+')',t) for s in (a,b))
        quick={r[0]:r for r in d['quick']}
        for _,a,b,why in i['limits']:
            if matches(a,b):return ([quick['notice-budget']] if re.search('where do i try|can i practice|can i try',t) else []),why
        found=[(quick[k],why) for _,a,b,k,why in i['families'] if matches(a,b) and k in quick]
        if found:return [r for r,_ in found],found[0][1]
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
        return [quick[k] for k in dict.fromkeys(ids)],'Practice or analysis' if ids else 'No matching record.'
    def open(self,row):
        k,_,url,kind=row[:4]
        if kind=='Passage' and '#' in k:
            file='agent/sections/'+k.replace('#','/')+'.json'
            obj=self.get(file)
            if not obj['url'].endswith(url):raise ValueError('Wrong anchor')
            return dict(heading=obj['heading'],excerpt=obj['text'][:2000],truncated=len(obj['text'])>2000,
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
        for k,title,url,kind,hint,*op in rows[:20]:
            matches.append(dict(id=k,title=title,url=url,kind=kind,edition=PIN['book'],scope=hint,
                evidence='Reading lead. Check underlying support.',provenance='Edition directory',
                follow=dict(name=op[0] if op else 'passage',arguments=dict(id=k,revision=PIN['book']))))
        result=dict(revision=PIN['book'],reason=reason,matches=matches)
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
