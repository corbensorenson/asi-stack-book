"""Canonical passage data. Keep the publication packet, reading controls and source file distinct."""
import json,hashlib,unicodedata
from collections import defaultdict
from history import crosswalk
from edition import read,sha,check

def canonical(packet):
    # JSON arrays preserve reading order. Sort object keys and normalize strings recursively.
    def clean(x):
        if isinstance(x,str):return unicodedata.normalize('NFC',x.replace('\r\n','\n').replace('\r','\n'))
        if isinstance(x,list):return list(map(clean,x))
        if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
        return x
    row=['section/1']+[clean(packet[k]) for k in ('heading','heading_path','text','tables','links','footnotes')]
    return hashlib.sha256(json.dumps(row,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False).encode('utf8')).hexdigest()

def install(src,out,save,book,ui):
    owners=crosswalk(src)
    uses=defaultdict(list)
    for source in read(out/'sources.json')['records']:
        for use in source['uses']:
            for url in use['passages']:
                uses[url].append(dict(id='source:'+source['id'],pages=use['locators'],
                   limit=use.get('limit') or 'Chapter reference. Check the source before attributing this section.'))
    paths={}
    for v in read(src/'agent/sections.json')['volumes']:
        page=v['path'];owner=owners.get(page,{})
        paths[page]=v['id']
        records={}
        for s in v['sections']:
            p=read(src/s['file']);anchor=s['anchor'];key=v['id']+'#'+anchor
            url='/'+page+'#'+anchor
            check(p['url'].endswith(url) and p['heading']==s['heading'] and p['source_commit']==book,key)
            records[anchor]=dict(schema='passage/1',edition=book,release=ui,id=key,unit=owner.get('unit',v['id']),
                page=page,heading=anchor,title=p['heading'],source=owner.get('source'),packet=s['file'],
                section=canonical(p),packet_sha256=sha(src/s['file']),excerpt=p['text'][:400],canonical=p['url'],
                evidence='Reading passage. Source assignments do not change claim support.',uses=uses[url],
                follow=dict(name='passage',arguments=dict(id=key,revision=book)))
        save(out/'citations'/(v['id']+'.json'),dict(book=book,records=records))
    save(out/'citation-index.json',dict(book=book,release=ui,paths=paths))
