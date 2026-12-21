"""Project an approved, fully tested book onto the private Sites installation."""
import argparse, hashlib, html, json, mimetypes, os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit, unquote, urlencode

HERE = Path(__file__).resolve().parent
BOOK = '9dc787ac7689b98563782e649a5ab4a42f7c58e8'
PUBLIC = 'https://corbensorenson.github.io/asi-stack-book/'
esc = html.escape
def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':'),sort_keys=True).encode()

def save(path, obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(encode(obj))

def require(value, message):
    if not value:
        raise ValueError(message)

def files(root):
    for f in sorted(root.rglob('*')):
        require(not f.is_symlink(), f)
        if f.is_file():
            yield f.relative_to(root).as_posix(), f

def media(p):
    return {'.py':'text/x-python','.gz':'application/gzip','.lean':'text/plain','.bib':'application/x-bibtex','.json':'application/json','.jsonl':'application/x-ndjson','.ndjson':'application/x-ndjson','.md':'text/markdown','.js':'text/javascript'}.get(Path(p).suffix, mimetypes.guess_type(p)[0] or 'application/octet-stream')

def source_id():
    return sha(encode({p:sha(f.read_bytes()) for p,f in files(HERE)
                  if p.split('/')[0] in {'web','v1','map.json'} or p.endswith('.py')}))

def local(url):
    return '/' + url[len(PUBLIC):] if url.startswith(PUBLIC) else url

def pair(a,b):
    return '/architecture/?'+esc(urlencode(dict(v=2,a=a,b=b,tokens=8192,retention='bounded')))+'#compare'

def guide(src, out, volumes, models):
    # Structure and text belong to the official agent and Reader exports.
    old=read(HERE/'v1/links.json')
    editorial=read(HERE/'map.json')
    units=[]; nodes=[]
    bypath={v['path']:v for v in volumes}
    for n,entry in old['units'].items():
        p=entry['path']; v=bypath[p]; links=set(); sections=[]
        for s in v['sections']:
            item=read(src/s['file'])
            require(item['source_commit']==BOOK and item['url']==PUBLIC+p+'#'+s['anchor'],s)
            for link in item['links']:
                u=link if isinstance(link,str) else link.get('url',link.get('href',''))
                to=urlsplit(local(u)).path.lstrip('/')
                if to in editorial and to!=p: links.add(bypath[to]['id'])
            sections.append(dict(id=s['anchor'],heading=s['heading'],url=item['url'],file=s['file'],text=item['text']))
        require(set(entry['anchors']) <= {s['id'] for s in sections},v['id'])
        u=dict(id=v['id'],title=v['title'],url=PUBLIC+p,path=p,links=sorted(links),sha=BOOK)
        units.append(dict(**u,sections=sections))
        nodes.append(dict(**editorial[p],**u))
        for key in (v['id'],n):
            save(out/f'data/units/{key}.json',units[-1])
    legacy={**old,'units':{n:{**u,'id':bypath[u['path']]['id']}for n,u in old['units'].items()},
            'loops':{m['id']:[m['loop_core'],m['passes']]for m in models['models'] if m['loop_core']}}
    save(out/'data/legacy.json',legacy)
    mapping=dict(sha=BOOK,nodes=nodes)
    save(out/'data/map.json',mapping)
    tech=read(src/'agent/chapters.json')
    save(out/'data/technical.json',tech)
    save(out/'data/models.json',models)
    directory=[{k:v for k,v in u.items() if k!='sections'} for u in units]
    save(out/'data/book.json',dict(sha=BOOK,base=PUBLIC,units=directory))
    index=dict(schema='asi-stack/guide-2',source_commit=BOOK,public_index='../agent-index.json',reader='data/book.json',units=directory,unit='data/units/{id}.json',concepts='data/map.json',models='data/models.json',reference='data/technical.json',bundle='guide.json',usage='Reader text, model profiles, map and directory only. For evidence, full tables, papers and experiments follow the standard index. Cite the public URL with the source revision.')
    save(out/'agent-index.json',index)
    save(out/'guide.json',dict(index=index,units=units,map=mapping,models=models,technical=tech))
    return nodes

def build(src, dest, manifest):
    out=dest/'explore'
    shutil.copytree(HERE/'web',out)
    volumes=read(src/'agent/sections.json')['volumes']
    models=read(src/'architecture/layers.json')
    require([m['id'] for m in models['models']]==read(src/'agent-index.json')['investigations']['checkpoints'],'profile order or identity')
    nodes=guide(src,out,volumes,models)
    ui=source_id()
    routes={}; originals={}
    for row in manifest['site']['files']:
        p=row['path']
        if p.startswith('latest/'): continue
        data=(src/p).read_bytes()
        require(sha(data)==row['sha256']==sha((src/'latest'/p).read_bytes()),p)
        originals[p]=row['sha256']
        if p.endswith('.html'):
            doc=data.decode()
            ids=sorted(set(re.findall(r'''\sid=["']([^"']+)["']''',doc)))
            routes[p]=ids
            # Keep canonical source references and archives. Rebase only live navigation.
            doc=re.sub(r'''(<(?:a|area)\b[^>]*?\bhref=["'])'''+re.escape(PUBLIC),r'\g<1>/',doc,flags=re.I)
            if not re.search('http-equiv="refresh"',doc,re.I):
                doc=enhance(p,doc,ui,src,nodes)
            data=doc.encode()
        for key in (p,'latest/'+p):
            target=dest/key
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
    save(out/'routes.json',dict(source_commit=BOOK,anchors=routes,volumes=volumes,crosswalk=read(src/'reader/route-map.json')['routes']))
    pages(src,out,nodes,ui,models,volumes)
    save(out/'release.json',dict(schema='asi-stack/site-1',source_commit=BOOK,frontend=ui,book_tree=manifest['site']['tree_sha256'],access='owner-only',canonical=PUBLIC))
    rows={}
    for p,f in files(dest):
        key=p.removeprefix('latest/')
        rows[p]=[sha(f.read_bytes()),f.stat().st_size,media(p),key if key in originals else 'atlas/'+key.removeprefix('explore/')]
    index=dict(release=read(out/'release.json'),columns=['sha256','bytes','media_type','source'],files=rows)
    save(out/'manifest.json',index)
    print('Release',sha(encode(index)),len(rows)+1,'files',sum(r[1] for r in rows.values())+len(encode(index)),'bytes')

def enhance(p,doc,ui,src,nodes):
    head=f'<meta name="book-revision" content="{BOOK}"><meta name="atlas-build" content="{ui}"><link rel="stylesheet" href="/explore/book.css"><script defer src="/explore/book.js"></script>'
    if 'rel="canonical"' not in doc: head+=f'<link rel="canonical" href="{PUBLIC+p}">'
    nav='<aside id="atlas-bar" aria-label="Research edition"><a href="/explore/">Explore the stack</a></aside>'
    return re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+nav,doc.replace('</head>',head+'</head>',1),count=1,flags=re.I)

def pages(src,out,nodes,ui,models,volumes):
    def page(name,title,body):
        target=out/name
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title} · The ASI Stack</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="book-revision" content="{BOOK}"><meta name="atlas-build" content="{ui}">
<link rel="icon" href="/explore/stack.svg"><link rel="stylesheet" href="/explore/style.css"><script defer src="/explore/book.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="bar wrap"><a class="brand" href="/explore/"><img width="34" height="34" src="/explore/stack.svg" alt="">The ASI Stack</a>
<nav><a href="/">Book</a><a href="/reader/">Reader</a><a href="/architecture/">Architectures</a><a href="/explore/map/">Map</a></nav>
<div class="actions"><a class="btn" href="/agent-index.json">Agent index</a></div></div></header>
<main id="main">{body}</main><footer><div class="wrap top"><a href="/">Complete book</a><a href="/explore/guide.json">Reader guide JSON</a><a href="/explore/release.json">Edition {BOOK[:9]}</a></div></footer></body></html>''')
    js='import {stack,thumb} from "./art.js";console.log(JSON.stringify([stack(),thumb(0),thumb(1),thumb(2)]))'
    art=json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=out))
    cards=[('Reader','26 units','Follow the book from first principles to recursive improvement.','/reader/'),('Architecture explorer','53 models','Compare model families, layer patterns and memory costs.','/architecture/'),('Reading connections','26 concepts','Trace links between memory, planning and learning.','/explore/map/')]
    tiles=''.join(f'<a class="tile t{i}" href="{url}"><div class="art">{art[i+1]}</div><div class="info"><small>{count}</small><h3>{name}</h3><p>{text}</p></div></a>' for i,(name,count,text,url) in enumerate(cards))
    page('index.html','Explore',f'''<div class="cover"><div class="hero wrap"><div class="copy"><div class="eyebrow"><i></i>Interactive field guide</div><h1>The ASI Stack</h1><p>What makes an AI system more capable? Trace a decision from a model’s layers to the evidence behind it.</p>
<div class="row"><a class="btn primary" href="/reader/first-lesson.html">Start the first lesson</a><a class="btn" href="/products/evidence-registry/">Check a claim</a></div></div>{art[0]}</div></div>
<div class="wrap portals"><h2>Explore the guide</h2><div class="tiles">{tiles}</div></div>
<div class="wrap investigations"><h2>Questions to investigate</h2><a href="{pair('google/gemma-3-12b-pt','google/gemma-4-12B-it')}">How can two 48-layer models differ?<span>Gemma 3 and 4</span></a><a href="/training/guide.html">How does training change a model?</a><a href="/inference/guide.html">What makes inference slow?</a><a href="/papers/">Which papers can I read here?</a></div>''')
    page('map/index.html','Reading connections','<div class="wrap page"><h1>Reading connections</h1>'+''.join(f'<article id="{n["id"]}"><h2>{esc(n["label"])}</h2><p>{esc(n["question"])}</p><a href="/{n["path"]}">{esc(n["title"])}</a></article>'for n in nodes)+'</div>')
    page('../404.html','Missing record','<div class="wrap page"><h1>Record unavailable</h1><p>Check the edition or the spelling of the identifier.</p><a href="/versions/index.json">Edition history</a> · <a href="/explore/">Explore the book</a></div>')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('bundle',type=Path)
    ap.add_argument('dest',type=Path)
    a=ap.parse_args()
    require(not a.dest.exists(),'Choose a new output directory')
    info=read(a.bundle/'tested-site-bundle.json')
    require(info['source_commit']==BOOK and not info['assembly']['allow_local'],'expected production book')
    require(sha((a.bundle/'tested-site-bundle.json').read_bytes())==(HERE/'approved.sha256').read_text().strip(),'unreviewed manifest')
    build(a.bundle/'site',a.dest,info)
