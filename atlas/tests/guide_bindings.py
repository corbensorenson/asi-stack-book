"""Check every guide through the file client and the corresponding visible section."""
import hashlib,json,runpy,sys
from pathlib import Path
from html import unescape
site=Path(sys.argv[1])
read=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
d=read.get('explore/seek.json')
seen=set()
checks=0
for kind in ('guides','architecture'):
    for _,_,row in d[kind]:
        key,title,url=row[:3]
        assert key not in seen
        seen.add(key)
        result=read.query(key,True)
        assert result['matches'][0]['url']==url and result['total']==1
        if kind=='architecture':
            assert result['record']['open']==url
            assert 'id="'+url.split('#')[1]+'"' in (site/'architecture/index.html').read_text()
            continue
        text=unescape((site/url.strip('/')/'index.html').read_text())
        rec=result['record']
        assert rec['decision'] in text and rec['limit'] in text and rec['id']==key
        kit=rec['practice']
        assert kit['sha256'] in text and hashlib.sha256((site/kit['path']).read_bytes()).hexdigest()==kit['sha256']
        for comparison in rec['comparisons']:
            assert comparison['url'] in text and comparison['text'] in text
        if key in ('guide:effects','guide:receiver'):
            assert len(rec['comparisons'])==3
        for n,item in enumerate(rec['sources'],1):
            assert item['locator']==f'{url}#reading-{n}'
            assert f'id="reading-{n}"' in text
            p=read.query(item['id'],True)
            assert p['matches'][0]['url']==item['url'] and item['url'] in text
            passage=read.get(item['packet'].lstrip('/'))
            assert all(line in text for line in passage['text'].split('\n\n')[1:] if line.strip()),item['id']
            checks+=1
print(len(seen),'guide and essay routes,',checks,'original section bindings checked')
