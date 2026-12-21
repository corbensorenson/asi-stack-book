"""Field provenance, distinct challenges, rendered records and frozen sample."""
import json, sys, hashlib, html, csv
from pathlib import Path
site=Path(sys.argv[1])
read=lambda k:json.loads((site/k).read_bytes())
reg='products/evidence-registry/'
r=read('explore/frontier.json')
sources=read(reg+'research-studies.json')['studies']
cards=r['records']
front=(site/'explore/frontier/index.html').read_text()
ev=(site/'explore/evidence/index.html').read_text()
assert len(cards)==22 and len(sources)==16 and cards[0]['state']=='superseded' and cards[1]['state']=='current'
for i,a in enumerate(read(reg+'citation-current.json')['passages'][:3:2][::-1]):
    assert cards[i]['finding']==a['summary'] and cards[i]['limit']==a['limit']
assert len(r['contrasts'])==3 and r['contrasts'][1]['unit'] is None
for record,source in zip(cards[2:18],sources):
    assert record['id']==source['id'] and record['date']==source['date']
    assert record['finding']==source['summary'] and record['limit']==source['limit']
    for k in ['claim','finding','limit','population','intervention','comparator','method','rival','assumption','test','next','reverse','state']:
        assert record['provenance'][k] and str(record[k]) in html.unescape(front),(k,record['id'])
    assert source['summary'] in html.unescape(ev)
for k in ('rival','assumption','test','next'):
    assert len({r[k] for r in cards[2:18]})==16
for f in cards[18:21]:
    assert 'unresolved' in f['state'] and 'inconclusive' in f['rule'] and '2028' in f['rule']
claims=read('explore/claims.json')['records']
assert len({c['id'] for c in claims})==len(claims)==89
for c in claims:
    f,k=c['exercise'][1:].split('#')
    assert 'id="'+k+'"' in (site/f).read_text(),c['exercise']
    for key in ['test','rival','assumption','reverse','outcome','intervention','comparator']:
        assert c['provenance'][key] and c[key] in html.unescape(ev)
for c in sorted(claims,key=lambda c:hashlib.sha256(('review-920d0ff/'+c['id']).encode()).digest())[:10]:
    print(c['id'],c['assumption'],c['test'])
print('Checked 16 studies, 2 decisions, 3 unresolved forecasts, 3 contrasts, 89 claims')
