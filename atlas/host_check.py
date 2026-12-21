"""Read back owner-only resources without redirecting credentials off origin."""
import concurrent.futures,getpass,hashlib,json,sys,time,urllib.parse,subprocess,tempfile,zipfile
from pathlib import Path
import service as s

def insertion(body,digest,approved):
    """Only an externally reviewed exact insert at its declared offset may be discounted."""
    if not approved:return None
    start,size=approved['at'],approved['bytes']
    if start<0 or size<1 or start+size>len(body):return None
    added=body[start:start+size]
    if (hashlib.sha256(added).hexdigest()!=approved['sha256'] or
        hashlib.sha256(body[:start]+body[start+size:]).hexdigest()!=digest):return None
    return dict(approved,kind='exact reviewed insertion')

def sample(edition,path,approved=None):
    start=time.monotonic()
    code,h,b=s.call(path)
    name=urllib.parse.unquote(path.partition('?')[0]).removeprefix('latest/')
    if not name or name.endswith('/'):name+='index.html'
    checksum=hashlib.sha256(b).hexdigest()
    info=edition['files'][name]
    transform=None
    if info[-2]=='text/html' and checksum!=info[-1]:
        transform=insertion(b,info[-1],approved)
    ok=(code==200 and h.get('X-Atlas-Release')==edition['id'] and (checksum==info[-1] or transform is not None) and h.get_content_type()==info[-2])
    return dict(path=path,status=code,original=info[-1],transform=transform,mime=h.get_content_type(),sha256=checksum,cache=h.get('cache-control'),etag=h.get('etag'),size=len(b),seconds=round(time.monotonic()-start,3),ok=ok)

def audit(store,save,full):
    e=json.loads((store/'edition.json').read_bytes())
    names=list(e['files'])
    samples=['','latest/','index.html','explore/','reader/','architecture/','agent-index.json','latest/agent-index.json','versions/index.json','status/canonical-public-status.json','reader/first-lesson.html?mode=test','explore/manifest.json','experiments/last_shift/desk.zip','agent/scifact-claim-7.md','appendices/A_source_matrix.html','architecture/compare.py']
    if full:
        samples.extend(next(k for k in names if k.endswith(t)) for t in ('.pdf','.svg','.woff2','.csv','.gz','.js','.css','.lean','.jsonl','.bib','.qmd'))
        samples+=['search.json','products/evidence-registry/knowledge-graph/manifest.json','products/evidence-registry/knowledge-graph/nodes/00.json','explore/search/','explore/notebook/','explore/frontier/']
        samples.extend(p for p in names if p.endswith(('.zip','.py')))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        res=list(pool.map(lambda p:sample(e,p),dict.fromkeys(samples)))
    status,h,b=s.call('agent-index.json',headers={'If-None-Match':res[6]['etag'] or ''})
    negative={p:s.call(p)[0]for p in ('missing.html','absent.json','Agent-index.json','%E2%9C%93.json')}
    wrong=s.call('_stage/'+e['blocks'][0],b'x')[0]
    auth=__import__('http.client').client.HTTPSConnection(s.HOST,timeout=25)
    auth.request('GET','/');anon=auth.getresponse().status;auth.close()
    obj={'edition':e['id'],'anonymous':anon,'conditional':status,'missing':negative,'bad_write':wrong,'samples':res}
    save.write_text(json.dumps(obj,indent=2))
    print(len(res),[r['path']for r in res if not r['ok']],negative,status,wrong,anon)
    assert all(r['ok']for r in res) and all(x==404 for x in negative.values()) and status==304 and wrong in [400,404,405,422] and anon in [401,403,302,307]
if __name__=='__main__':
    s.token=getpass.getpass('Private service credential: ')
    audit(Path(sys.argv[1]),Path(sys.argv[2]),'--full' in sys.argv)
