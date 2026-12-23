"""Validate decisions and their rendered dependencies, including negative controls."""
import sys,json,hashlib,re
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1])
reg=root/'products/evidence-registry'
guide=root/'explore'
def read(path):return json.loads(path.read_bytes())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def consistent(r,d):
    return r['study']==d['id'] and r['id']==d['decision']['run'] and r['result_sha256']==d['decision']['result_sha256']

review=read(reg/'support-review.json')
allrows=read(guide/'reviews.json')['records']
assert Counter(v['decision'] for v in review.values())=={'retain':16,'qualify':5,'withdraw':4}
def current(row):
    r=review[row['id']]
    return row['decision']==r['decision'] and row['limit']==r['scope'] and row['review_sha256']==r['review_sha256']
for r in allrows:
    if r['id'] not in review:continue
    assert current(r)
    if r['decision']=='withdraw':
        assert not current(dict(r,decision='retain'))
    assert r['limit'] in (guide/'decisions'/r['id']/'record.txt').read_text()

doc=(guide/'decisions/index.html').read_text()
studies=read(reg/'research-studies.json')['studies']
for i,d in enumerate(studies):
    run=next(x for x in d['runs'] if x['id']==d['decision']['run'])
    assert consistent(run,d) and not consistent(run,studies[i-1])
    assert f'study-{d["id"]}.html#run-{run["id"]}' in doc
for d in read(guide/'downloads.json')['records']:
    assert digest(root/d['path'])==d['sha256']
    assert ('href="#'+d['anchor']+'"') in (guide/'kits/index.html').read_text()
base=Path('experiments/decision_studies')
e1=read(base/'review-results.json')
e2=read(base/'handoff-results.json')['comparison']
e3=read(base/'transfer-results.json')['results']
assert [e1[k] for k in ('assigned','visible','admitted','admitted_good')]==[20,17,13,4]
def pair(d):
    return [[d['arms'][a][k] for k in ('parsed','correct','complete')] for a in ('fields','index')]
assert pair(e2)==[[240,28,14],[240,9,4]] and e2['harm']['new_only']==3 and e2['harm']['upper']>.02
assert pair(dict(e2,arms={k:dict(x,parsed=64) for k,x in e2['arms'].items()}))!=pair(e2)
assert [[e3[a][k] for k in ('n','correct','unsafe')] for a in ('plain','agent')]==[[64,39,7],[64,35,10]]
for phrase in ['nine wrong edits','28 to 9','14 to 4','3.20%','39 correct and seven unsafe','35 correct and ten unsafe','14 fewer receipts']:
    assert phrase in doc,phrase
print('25 current scopes | stale withdrawal veto | 16 run digests and swaps | 71 task downloads | E1–3 and false denominator controls')
for p in root.rglob('*.html'):
    path=p.relative_to(root).as_posix()
    if path.startswith(('explore/archive/','latest/')):continue
    text=p.read_text()
    if re.search('p4_governed_usefulness|held-out-local-policy-effect|nine releases|9 useful and 0',text,re.I):
        print(path,'current status' if re.search('withdraw|withdrew|withdrawn|influenced selection|lost support',text,re.I) else 'inspect')
