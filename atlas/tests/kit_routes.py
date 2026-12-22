"""Verify the identity, rendered destination, syntax command and contents for every kit."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import runpy
import sys
import zipfile
from html import unescape


def check(site):
    reader=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    records=reader.get('explore/downloads.json')['records']
    listing=(site/'explore/kits/index.html').read_text()
    seen=defaultdict(set)
    for item in records:
        name=item['title']
        file=site/item['path']
        key='kit:'+item['anchor'][5:]
        page='/explore/kits/index.html#'+item['anchor']
        query=reader.query(key,True)
        assert query['total']==1 and query['matches'][0]['url']==page
        assert query['record']==item
        assert hashlib.sha256(file.read_bytes()).hexdigest()==item['sha256']
        fragment='id="'+item['anchor']+'"'
        assert listing.count(fragment)==1
        article=unescape(listing.split(fragment)[1].split('</article>')[0])
        assert all(value in article for value in (name,item['sha256'],item['check'],'/'+item['path']))
        if file.suffix=='.zip':
            with zipfile.ZipFile(file) as archive:
                assert archive.namelist()==item['contents']
                assert all(entry in article for entry in item['contents'])
        seen[name].add(key)
    for name,keys in seen.items():
        rows,_=reader.search(name)
        assert keys=={r[0] for r in rows if r[3]=='Kit'}
    print(len(records),'verified,',sum(len(keys)>1 for keys in seen.values()),'ambiguous names retain all files')


if __name__=='__main__':
    check(Path(sys.argv[1]))
