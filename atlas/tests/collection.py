"""Check every local search result and the offline reader without sockets."""
from collections import Counter
from pathlib import Path
import re, sys, json, hashlib, html, runpy, io, contextlib
from urllib.parse import urlsplit,unquote
root = Path(sys.argv[1]).resolve()
def read(name):
    return json.loads((root/name).read_bytes())
def deny(event, args):
    if event.startswith('socket.'):
        raise AssertionError(event)
sys.addaudithook(deny)
index = read('agent-index.json')
delivery = index['delivery']
client = root/delivery['client']
assert hashlib.sha256(client.read_bytes()).hexdigest()==delivery['sha256']
def replay(*args):
    sys.argv = [str(client),'--base',str(root),*args]
    with contextlib.redirect_stdout(io.StringIO()) as out:
        runpy.run_path(str(client),run_name='__main__')
    answer = json.loads(out.getvalue())
    assert answer['book_revision']==index['source_commit']
    assert all(v.startswith(root.as_uri()+'/') for v in answer['delivery_links'].values())
    return answer
assert replay('--scifact-example')['case_id']==7
assert replay('--case-inputs','evidence_case:three-paper-selection--7')['inputs']
assert replay('--find','booking-key','--brief')['queries'][0]['matches']
keys=set()
for shard in (root/'products/evidence-registry/knowledge-graph/nodes').glob('*.json'):
    for rec in read(shard)['records'].values():
        for ref in rec['node'].get('case_sources',[]):
            sha=ref['sha256']
            if sha not in keys:
                assert hashlib.sha256((root/delivery['cases'].format(sha256=sha)).read_bytes()).hexdigest()==sha
                keys.add(sha)
assert len(keys)==32
print('Offline replay, case inputs, lookup and',len(keys),'distinct case files verified')
rows=read(delivery['search'])['rows']
anchors={}
missing=[]
for key,title,url,kind,note in rows:
    addr=urlsplit(url)
    assert not addr.netloc and url.startswith('/') and isinstance(note,str)
    path=root/unquote(addr.path[1:])
    if path.is_dir():path=path/'index.html'
    if not path.is_file():
        missing.append(url)
    elif addr.fragment:
        if path not in anchors:
            anchors[path]={html.unescape(x) for x in re.findall(r'\s(?:id|name)="([^"]+)"',path.read_text())}
        if unquote(addr.fragment) not in anchors[path]:
            missing.append(url)
print(len(rows),Counter(r[3] for r in rows),len(missing),'missing',missing[:7])
assert not missing
