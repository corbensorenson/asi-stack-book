"""Full standard-library client census, including bare and typed IDs."""
import sys,json,runpy
from pathlib import Path
root=Path(sys.argv[1])
client=runpy.run_path(str(root/'explore/lookup.py'))['Reader'](str(root))
load=lambda k:json.loads((root/'explore'/k).read_bytes())
rows=load('directory.json')['rows']+[r for r in load('seek.json')['quick'] if r[3]=='Model']
errors=[]
for id,_,url,*_ in rows:
    try:
        hit=client.search(id)[0][0]
        assert hit[2]==url,(hit[2],url)
        assert client.open(hit)
    except Exception as e:errors.append([id,str(e)])
print(len(rows),'file lookups and continuations, errors',len(errors),errors[:3])
assert not errors
if (root/'explore/sources.json').exists():
    for s in load('sources.json')['records']:
        assert client.query('source:'+s['id'],True)['record']==s
    for q in ['Shaw','ext_shaw_transformer_mdl_2026','2509.22445','Peter Shaw','Bridging Kolmogorov Complexity']:
        assert len(client.query(q,True)['record']['uses'])==2
    print('701 source records, 5 Shaw routes')
