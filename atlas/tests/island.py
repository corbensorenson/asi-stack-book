"""Check independent reference handling, the static pack, and staging limits."""
from pathlib import Path
import datetime
from html.parser import HTMLParser
import json
import re
import sys
from urllib.parse import urlsplit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hosting import check_staging, plan
from island import META


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.citations = 0
        self.pinned = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'data-reference' in a:
            assert 'href' not in a
            self.citations += 1
        for key in (['src','poster','action','formaction','href']+(['data'] if tag=='object' else [])):
            if not a.get(key) or (tag == 'link' and a.get('rel')=='canonical'):
                continue
            link = urlsplit(a[key])
            if link.scheme in ('data','blob'):
                continue
            assert not link.netloc and not link.scheme, (tag,key,link.hostname)
            if link.query.startswith('asset='):
                assert manifest['files'][link.path.lstrip('./')][0] == link.query[6:]
                assert a['integrity'].startswith('sha256-')
                self.pinned += 1
        if tag=='meta' and a.get('http-equiv','').lower()=='refresh':
            assert '://' not in a['content'] and '//' not in a['content']


def reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('Unexpected authorization')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    release=Path(sys.argv[1])
    manifest=json.loads((release/'site/explore/manifest.json').read_bytes())
    total=pinned=pages=0
    for key in manifest['files']:
        if not key.endswith('.html'):
            continue
        doc=(release/'site'/key).read_text()
        assert META in doc,key
        audit=Audit()
        audit.feed(doc)
        audit.close()
        total+=audit.citations
        pinned+=audit.pinned
        pages+=1
    assert total>7000 and pinned>500
    print(pages,'documents,',total,'inert reference occurrences,',pinned,'pinned resource checks')
    cfg={'capabilities':['mcp'],'r2':'BUCKET'}
    before=datetime.date(2026,12,23)
    check_staging(cfg,before)
    reject(lambda:check_staging(dict(cfg,d1='DB'),before))
    reject(lambda:check_staging(cfg,datetime.date(2027,1,30)))
    reject(lambda:check_staging(cfg,datetime.date(2027,2,1)))
    store=release/'objects'
    for n in (0,100000,100000000):
        assert plan([store],n)['public_release']=='HOLD'
    reject(lambda:plan([store],-1))
    print('No public authorization. Unknown resources and expired hosting review rejected.')
