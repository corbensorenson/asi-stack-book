"""Verify rendered public pages, aliases, inert references and local assets."""
import base64
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from urllib.parse import unquote, urljoin, urlsplit

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from island import META
from source_delivery import INVENTORY, REGISTRY, INSTALL, tree

BASE='/asi-stack-book/'
HOST='https://book.invalid'
CHANGED={'agent-index.json','llms.txt','sitemap.xml',INVENTORY,REGISTRY,INSTALL}


def check_discovery(src, root, files):
    def locations(folder):
        return [loc.text for loc in ET.parse(folder/'sitemap.xml').iterfind('.//{*}loc')]

    entries = locations(root)
    assert len(set(entries)) == len(entries)
    assert set(locations(src)) <= set(entries)
    prefix = 'https://corbensorenson.github.io'+BASE
    for url in entries:
        assert url.startswith(prefix),url
        name = url[len(prefix):]
        assert name and not name.startswith('latest/'),name
        if name.endswith('/'):
            name += 'index.html'
        assert name in files,name
    for name in files:
        if not name.startswith('explore/') or not name.endswith('.html'):
            continue
        page = (root/name).read_text()
        expected = prefix+name.removesuffix('index.html')
        assert re.findall(r'<link rel="canonical" href="([^"]+)"',page)==[expected],name
        private = name in ('explore/notebook/index.html','explore/backup/index.html','explore/move/index.html')
        assert ('noindex' in page.split('</head>',1)[0]) == private,name
        assert (expected in entries) != private,name
    for name in ('explore/about/index.html','explore/backup/index.html','explore/notebook/index.html',
                 'explore/agents/index.html','products/evidence-registry/reader-skill.html','llms.txt'):
        text = (root/name).read_text().lower()
        for obsolete in ('chatgpt sites','chatgpt.com/docs/sites','chatgpt.site','an authenticated tool',
                         'on the old origin','in the previous reader','download the site reader',
                         'the installed app','a connected site','authorized offline copy'):
            assert obsolete not in text,(name,obsolete)


class Document(HTMLParser):
    def __init__(self, raw, original=False):
        super().__init__()
        self.original=original
        self.ids=set()
        self.links=[]
        self.references=0
        self.feed(raw)
        self.close()

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag!='meta':
            self.ids.update(a[key] for key in ('name','id') if a.get(key))
        if self.original:
            return
        if 'data-reference' in a:
            if 'href' in a:
                raise ValueError('Clickable outside reference')
            self.references+=1
        if tag=='base' or a.get('ping') or a.get('srcdoc'):
            raise ValueError('Unexpected navigation surface')
        if tag=='meta' and a.get('http-equiv','').lower()=='refresh':
            target=re.fullmatch(r'0;\s*url=(\S+)',a['content'],re.I)
            if not target:raise ValueError('Unknown redirect')
            self.links.append((target[1],None))
        if tag=='link' and a.get('rel')=='canonical' and urlsplit(a['href']).netloc:
            if not a['href'].startswith('https://corbensorenson.github.io'+BASE):
                raise ValueError('Unexpected canonical address')
            return
        for key in ['src','href','poster','action','formaction','xlink:href']+(['data'] if tag=='object' else []):
            if a.get(key):
                self.links.append((a[key],a.get('integrity')))
        if a.get('srcset'):
            for candidate in a['srcset'].split(','):
                self.links.append((candidate.strip().split()[0],None))


def destination(name,value):
    if value.startswith(('data:','blob:')):return None
    if '\\' in value or value.startswith('//'):raise ValueError('Invalid navigation')
    url=urlsplit(urljoin(HOST+BASE+name,value))
    if url.scheme!='https' or url.netloc!='book.invalid' or not url.path.startswith(BASE):
        raise ValueError('Outside book')
    key=unquote(url.path[len(BASE):])
    if '..' in key.split('/'):raise ValueError('Escaping address')
    if not key or key.endswith('/'):key+='index.html'
    return key,unquote(url.fragment).split(':~:')[0],url.query


def audit(src,root):
    def load(name):
        return json.loads((root/name).read_bytes())
    manifest=load('explore/manifest.json')
    files=manifest['files']
    # Check the names from the published Linux build even on a Mac.
    for folder,token in (('', 'ad7c51cbb36304dcd572cfaa02f291dd'),
                         ('reader/', 'b8aeb1c9362ec33f08ab6c25ee243fb0'),
                         ('papers/', '5e48fc81158f764ddbe3b5eecda07dca')):
        key = folder+'site_libs/bootstrap/bootstrap-'+token+'.min.css'
        source, = (src/folder/'site_libs/bootstrap').glob('bootstrap-*.min.css')
        digest = sha256(source.read_bytes()).hexdigest()
        for prefix in ('', 'latest/'):
            if files[prefix+key][0]!=digest:
                raise ValueError('Legacy stylesheet does not match its volume '+prefix+key)
    release=manifest['release']
    assert release==load('explore/release.json') and release['access']=='public'
    assert release['source_commit']==load('agent-index.json')['source_commit']==load('status/canonical-public-status.json')['source_commit']
    assert load('explore/origin.json')['base']==BASE
    assert 'Disallow: /' not in (root/'robots.txt').read_text()
    check_discovery(src,root,files)
    assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(files)|{'explore/manifest.json'}
    receipt=load(INSTALL)
    assert tree(receipt['files'])==receipt['payload_tree_sha256']
    for item in receipt['files']:
        assert files['products/'+item['path']][:2]==[item['sha256'],item['size']],item['path']
    ids={}; links=[]; counts=Counter(); errors=[]
    for name,row in files.items():
        key=name.removeprefix('latest/')
        body=(root/name).read_bytes()
        assert row[:2]==[sha256(body).hexdigest(),len(body)],name
        assert b'/Users/' not in body and b'file:///' not in body,name
        if name!=key:
            assert files[key]==row,name
            counts['aliases']+=1
            continue
        if not name.endswith('.html'):continue
        assert META.encode() in body,name
        doc=Document(body.decode())
        ids[name]=doc.ids
        links.extend((name,*x) for x in doc.links)
        # Identical HTML resolves relative URLs against two different bases.
        alias = 'latest/'+name
        if alias in files:
            links.extend((alias,*x) for x in doc.links)
        counts['documents']+=1
        counts['references']+=doc.references
    for path in src.rglob('*'):
        if not path.is_file():continue
        name=path.relative_to(src).as_posix()
        if name.startswith('latest/'):continue
        assert files['latest/'+name]==files[name],name
        if name.endswith('.html'):
            lost=Document(path.read_text(),True).ids-ids[name]
            if lost:errors.append((name,'lost',sorted(lost)[:4]))
        elif name not in CHANGED:
            assert sha256(path.read_bytes()).hexdigest()==files[name][0],name
        counts['originals']+=1
    for name,link,integrity in links:
        try:
            target=destination(name,link)
            if target is None:continue
            key,fragment,query=target
            if key not in files and key+'/index.html' in files:key+='/index.html'
            if key not in files and key!='explore/manifest.json':raise ValueError('Missing destination')
            if fragment and fragment!='top' and key.endswith('.html') and fragment not in ids[key.removeprefix('latest/')]:
                raise ValueError('Missing fragment')
            if query.startswith('asset='):
                digest=files[key][0]
                if query!='asset='+digest or integrity!='sha256-'+base64.b64encode(bytes.fromhex(digest)).decode():
                    raise ValueError('Asset fingerprint')
                counts['pinned']+=1
            counts['links']+=1
        except ValueError as exc:
            errors.append((name,str(exc),link[:135]))
    for url in ['https://example.org/a','//example.org','/outside','../../escape','%2e%2e/escape','javascript:void(0)']:
        try:destination('index.html',url)
        except ValueError:continue
        raise AssertionError('Outside route accepted')
    print(dict(counts),'errors',len(errors))
    if errors:raise ValueError(errors[:12])
    assert counts['originals']>=7517 and counts['references']>7000 and counts['pinned']>500


if __name__=='__main__':
    if not __debug__:raise ValueError('Assertions must be enabled')
    audit(*map(Path,sys.argv[1:]))
