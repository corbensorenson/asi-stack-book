"""Private release operations. Never attach the credential to a redirect or log it."""
import concurrent.futures, getpass, hashlib, http.client, json, sys, time, urllib.parse
from pathlib import Path
HOST='asi-stack-research.corben-workmail.chatgpt.site'

def call(path,body=None,headers=None,method=None):
    for attempt in range(3):
        c=http.client.HTTPSConnection(HOST,timeout=60)
        try:
            h={'OAI-Sites-Authorization':'Bearer '+token,'Content-Type':'application/octet-stream',**(headers or {})}
            c.request(method or ('POST' if body else 'GET'),'/'+urllib.parse.quote(path,safe='/?=%&'),body,h)
            r=c.getresponse()
            data=r.read()
            if r.status<500 or attempt==2:
                return r.status,r.headers,data
        except (http.client.HTTPException,OSError):
            if attempt==2:raise
        finally:c.close()
        time.sleep(2+attempt)
def seed(k):
    body=(root/k).read_bytes()
    assert hashlib.sha256(body).hexdigest()==k
    code,h,raw=call('_stage/'+k,body)
    print(k,code,len(body),flush=True)
    if code!=200 or json.loads(raw).get('hash')!=k:raise ValueError((code,h.get('Content-Type')))
def start():
    global root,token
    root=Path(sys.argv[1])
    edition=json.loads((root/'edition.json').read_bytes())
    token=getpass.getpass('Private service credential: ')
    if sys.argv[2]=='stage':
        first,*others=edition['blocks']
        seed(first)
        with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(seed,others))
    else:
        for p in sys.argv[2:]:
            status,h,raw=call(p)
            print(p,status,h.get('Content-Type'),h.get('X-Atlas-Release'),len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
if __name__=='__main__':start()
