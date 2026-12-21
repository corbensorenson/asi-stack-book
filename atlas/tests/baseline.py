"""Reconcile observations from untouched review probes, including failures."""
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1])
def read(name):
    return json.loads((p/(name+'.json')).read_bytes())
i,r,x=map(read,('inspect','records','exact'))
assert i['first']['stored']==['synthetic alpha'] and i['afterReload']['stored']==['synthetic beta']
assert i['over']['stored']==301 and i['reopen']['rendered']==0
assert (x['first'],x['n'],len(x['fail']))==(3721,4152,431)
assert len(r['miss'])==1325 and r['extra']['Claim']=={'n':4252,'hit':0}
for key in ['asi-is-a-stack-not-a-model#failure-modes','human-intent-as-a-formal-input#codex-test-plan']:
    print(next(v for v in x['fail'] if v['id']==key))
print('v4 failures reproduced',r['book'])
