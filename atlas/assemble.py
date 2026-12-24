"""Project an approved, fully tested book onto the private Sites installation."""
import argparse, hashlib, html, json, mimetypes, os, re, shutil, subprocess, sys
from pathlib import Path
import front, decisions, courses
import edition, addresses, reader, discover, collections_site, research, augment
from urllib.parse import urlsplit, unquote, urlencode

HERE = Path(__file__).resolve().parent
BOOK = '9dc787ac7689b98563782e649a5ab4a42f7c58e8'
PUBLIC = 'https://corbensorenson.github.io/asi-stack-book/'
esc = html.escape

def essay_sections(doc):
    """Give each linked explanation its own region, apart from interactive labs."""
    start=doc.index('<article>')
    end=doc.index('</article>',start)
    # Preserve the article's existing typography and full-width scrolling tables.
    def styles(match):
        css=match[0].replace('article>*:not(section,.scroll)',
            'article>*:not(section,.scroll),.essay-passage>*:not(.scroll)')
        css=css.replace('article>.scroll table','article>.scroll table,.essay-passage>.scroll table')
        return re.sub(r'(?<![\w.-])section(?=[ {])','section:where([id])',css)
    head=re.sub(r'<style\b[^>]*>.*?</style>',styles,doc[:start],flags=re.S)
    article=doc[start:end].replace('<article>', '<article role="main">',1)
    # Only top-level essay headings have IDs. End before the next heading
    # or lab so a neighboring exercise never becomes part of this reading.
    def section(m):
        return f'<section class="essay-passage" aria-labelledby="{m[1]}">{m[0]}</section>\n'
    article=re.sub(r'^<h[23] id="([\w-]+)">.*?(?=^<(?:h[23] id=|section\b)|\Z)',
                   section,article,flags=re.M|re.S)
    return head+article+doc[end:]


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
        if f.is_file() and f.name!=".DS_Store":
            yield f.relative_to(root).as_posix(), f

def media(p):
    return {'.py':'text/x-python','.gz':'application/gzip','.lean':'text/plain','.bib':'application/x-bibtex','.json':'application/json','.jsonl':'application/x-ndjson','.ndjson':'application/x-ndjson','.md':'text/markdown','.js':'text/javascript'}.get(Path(p).suffix, mimetypes.guess_type(p)[0] or 'application/octet-stream')


def bind_browser_assets(dest,ui):
    """Bind each active document to its own generated code and styles during switches."""
    from base64 import b64encode
    from hashlib import sha256
    assets={f.name:'sha256-'+b64encode(sha256(f.read_bytes()).digest()).decode()
            for f in (dest/'explore').iterdir() if f.suffix in ('.js','.css') and f.is_file()}
    tag=re.compile(r'''<(?:script|link)\b[^>]*?\s(?:src|href)=["'](?:\.\./)*?/?explore/([\w.-]+\.(?:js|css))["'][^>]*>''')
    pins = {name:sha((dest/'explore'/name).read_bytes()) for name in assets}
    def pin(match):
        require(match[1] in assets and 'integrity=' not in match[0],match[0])
        # Only versioned static code and styles can be reused without revalidation.
        asset = match[1]
        tag = match[0].replace('explore/'+asset, 'explore/'+asset+'?asset='+pins[asset], 1)
        return tag[:-1]+' integrity="'+assets[asset]+'">'
    for path in dest.rglob('*.html'):
        page=path.read_text()
        if '<meta name="atlas-build" content="'+ui+'">' not in page:
            continue
        updated=tag.sub(pin,page)
        require(updated!=page,str(path))
        path.write_text(updated)


def source_id():
    # A change to a task, alias or ranking table changes what the reader
    # sees even when neither the executable nor the book has changed.
    return sha(encode({p:sha(f.read_bytes()) for p,f in files(HERE)
                       if p.split('/')[0] in {'web','v1','edge','transfers','approved.sha256'}
                       or p.endswith('.py') or '/' not in p and p.endswith(('.json','.psv','.html'))}))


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
    save(out/'bookmark-map.json',dict(book=BOOK,legacy=legacy))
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

def build(src, dest, manifest, history=None, baseline=None, preview=None, prior=None, reading=False, last=None, compatible=None, v29=None, v31=None, *, pages_site=False):
    import origin,offline_math
    delivery=origin.policy()
    if pages_site:
        import public_pages
        delivery=public_pages.policy()
    out=dest/'explore'
    shutil.copytree(HERE/'web',out,ignore=shutil.ignore_patterns('.DS_Store'))
    init=(src/'site_libs/quarto-diagram/mermaid-init.js').read_text()
    event='window.addEventListener(\n  "load",'
    require(init.count(event)==1,'Review Quarto diagram initialization')
    (out/'render-diagrams.js').write_text(init.replace(event,event.replace('"load"','"atlas-diagrams"')))
    table=offline_math.equations(src)
    styles=offline_math.styles(src,out)
    volumes=read(src/'agent/sections.json')['volumes']
    models=read(src/'architecture/layers.json')
    require([m['id'] for m in models['models']]==read(src/'agent-index.json')['investigations']['checkpoints'],'profile order or identity')
    shutil.copyfile(HERE/'v1/models.json',out/'v1-models.json')
    nodes=guide(src,out,volumes,models)
    allrows=discover.records(src,out,volumes,models,read,save,BOOK)
    save(out/'directory.json',dict(book=BOOK,rows=allrows))
    ui=sha(encode([source_id(),'reading'])) if reading else source_id()
    figures=augment.PaperFigures(src)
    routes={}; originals={}
    for row in manifest['site']['files']:
        p=row['path']
        if p.startswith('latest/'): continue
        data=(src/p).read_bytes()
        require(sha(data)==row['sha256']==sha((src/'latest'/p).read_bytes()),p)
        originals[p]=row['sha256']
        if p.endswith('.html'):
            doc=data.decode()
            if p.startswith('papers/'):
                doc=figures.describe(p,doc)
            ids=sorted(set(re.findall(r'''\sid=["']([^"']+)["']''',doc)))
            routes[p]=ids
            # Keep canonical source references and archives. Rebase only live navigation.
            doc=re.sub(r'''(<(?:a|area)\b[^>]*?\bhref=["'])'''+re.escape(PUBLIC),r'\g<1>/',doc,flags=re.I)
            if not re.search('http-equiv="refresh"',doc,re.I):
                doc=decisions.annotate(p,enhance(p,doc,ui,src,nodes,reading))
            doc=offline_math.render(doc,table)
            doc=re.sub(r'href="[^"]*?site_libs/bootstrap/(bootstrap-[a-f0-9]+.min.css)"',
                       lambda m:'href="/explore/'+m[1]+'"' if m[1] in styles else m[0],doc)
            if p=='reader/quickstart.html':
                doc=origin.restore_lines(doc)
                routes[p]+= ['cb10-'+str(i) for i in range(2,7)]
            data=doc.encode()
        if p.endswith(('.html','.xml')) or p=='robots.txt':
            data=origin.present(p,data,delivery)
        for key in (p,'latest/'+p):
            target=dest/key
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
    figures.finish()
    augment.tabsets(src,dest)
    for old,new in edition.compatibility(originals).items():
        for prefix in ['','latest/']:
            target=dest/(prefix+old)
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(edition.compatibility_bytes(old,(dest/(prefix+new)).read_bytes(),BOOK))
    save(out/'routes.json' ,dict(source_commit=BOOK,anchors=routes,volumes=volumes,crosswalk=read(src/'reader/route-map.json')['routes']))
    pages(src,out,nodes,ui,models,volumes)
    import citation
    citation.install(src,out,save,BOOK,ui)
    import train
    train.install(out,BOOK,ui)
    addresses.install(out,save,BOOK)
    decisions.install(out,BOOK,ui)
    import packets
    packets.install(out,save,BOOK,ui)
    front.about(out,BOOK,ui)
    import destinations
    destinations.install(out,BOOK,ui)
    destinations.notes(out,BOOK,ui)
    if reading:
        import portable
        portable.install(src,out,BOOK)
    import island
    if not pages_site:
        island.install(out, originals, BOOK, ui)
    destinations.catalogue(src,out,save,BOOK)
    import evolution
    evolution.install(out,BOOK,ui)
    for file in out.rglob('*.html'):
        content=file.read_text()
        if '<link rel="canonical"' not in content:
            file.write_text(content.replace('</head>','<meta name="robots" content="noindex,nofollow"></head>'))
    urls=['/'+p for p in sorted(routes) if 'http-equiv="refresh"' not in (src/p).read_text().lower()]

    (out/'collections.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+esc(PUBLIC+x[1:])+'</loc></url>' for x in urls)+'</urlset>')
    save(out/'release.json',dict(schema='asi-stack/site-1',source_commit=BOOK,frontend=ui,book_tree=manifest['site']['tree_sha256'],access='owner-only',canonical=PUBLIC))
    if history:
        from history import install
        install(src,out,history,save,BOOK)
        if baseline:install(src,out,baseline,save,BOOK,'history-v6')
        if preview:install(src,out,preview,save,BOOK,'history-preview')
        if prior:install(src,out,prior,save,BOOK,'history-v9')
        if last:install(src,out,last,save,BOOK,'history-v11',compatible=compatible)
        if v29:install(src,out,v29,save,BOOK,'history-v29')
        if v31:install(src,out,v31,save,BOOK,'history-v31')
    save(out/'origin.json',dict(book=BOOK,**delivery))
    if reading:
        # This profile is separate from the frozen discovery experiment.
        # It never changes the grades or relies on them to infer intent.
        path=out/'search/index.html'
        content=path.read_text()
        control='<label><input type="radio" name="mode" value="leads"> Suggested readings</label>'
        require(content.count(control)==1,'Review search profile')
        path.write_text(content.replace(control,'').replace(
            'The text index loads','Suggestions for open-ended questions are unavailable. The text index loads'))
        path=out/'agents/index.html'
        content=path.read_text().replace('Why do two Gemma models need different caches?', 'asi-is-a-stack-not-a-model#core-claim')
        path.write_text(content.replace('In the installed app,','Search here accepts an exact identifier or full title. For wording within a volume use <a href="/explore/search/">book text search</a>. In the installed app,').replace('lookup.py . "Shaw"', 'lookup.py . "asi-is-a-stack-not-a-model#core-claim"'))
        release=read(out/'release.json')
        save(out/'release.json',dict(release,search='literal-and-identifiers'))
    if pages_site:
        public_pages.prepare(src, dest, BOOK, originals)
    addresses.bind(out,save,BOOK,reading=reading,frontend=ui)
    island.isolate(dest)
    bind_browser_assets(dest,ui)
    if pages_site:
        public_pages.mount(dest)
    if reading:
        import source_delivery
        source_delivery.install(src,dest,BOOK, base=delivery["base"])
    if pages_site:
        public_pages.delivery(src,dest,BOOK)
    rows={}
    for p,f in files(dest):
        key=p.removeprefix('latest/')
        rows[p]=[sha(f.read_bytes()),f.stat().st_size,media(p),key if key in originals else 'atlas/'+key.removeprefix('explore/')]
    index=dict(release=read(out/'release.json'),columns=['sha256','bytes','media_type','source'],files=rows)
    save(out/'manifest.json',index)
    print('Release',sha(encode(index)),len(rows)+1,'files',sum(r[1] for r in rows.values())+len(encode(index)),'bytes')

def enhance(p,doc,ui,src,nodes,reading=False):
    from library import appendix_sources
    doc=appendix_sources(p,doc,BOOK)
    if reading and p=='products/evidence-registry/reader-skill.html':
        import portable
        doc=doc.replace('<p><a href="asi-stack-reader.zip"',portable.HELP+'<p><a href="asi-stack-reader.zip"')
    if p.startswith('papers/') and p!='papers/index.html':
        doc=doc.replace('</head>','<meta name="atlas-paper" content="'+p+'"></head>')
    doc=doc.replace('return filterRegex.test(href) || localhostRegex.test(href)','return new URL(href, location.href).origin === location.origin || filterRegex.test(href) || localhostRegex.test(href)')
    doc=doc.replace('site_libs/quarto-html/quarto.js"', 'site_libs/quarto-html/atlas-quarto.js"')
    # Diagram controls can change frame height. Write layout outside WebKit's observer delivery.
    doc=doc.replace('new ResizeObserver(update).observe(frame)', 'new ResizeObserver(()=>requestAnimationFrame(update)).observe(frame)')
    if '<details>' in doc:
        from disclosures import Disclosures
        doc=Disclosures(doc).bind(doc)
    if p=='reader/first-lesson.html':
        doc=doc.replace('<p>A flexible ticket says', '<p><a href="/explore/train/">Predict the outcome in the interactive puzzle</a> before reading the rules.</p><p>A flexible ticket says',1)
    doc=courses.insert(src,p,reader.augment(src,p,doc,BOOK))
    head=f'<meta name="book-revision" content="{BOOK}"><meta name="atlas-build" content="{ui}"><link rel="stylesheet" href="/explore/book.css"><link rel="stylesheet" href="/explore/menu.css"><script defer src="/explore/book.js"></script>'
    if 'rel="canonical"' not in doc: head+=f'<link rel="canonical" href="{PUBLIC+p}">'
    head+='<meta name="atlas-path" content="'+esc(p)+'">'
    if p=='architecture/index.html':
        doc=essay_sections(doc)
        v1=(HERE/'v1/app.js').read_text()
        doc=doc.replace('</html>', '<script>'+v1[v1.index('function plain('):v1.index('const murl')]+'</script></html>')
        head+='<script defer src="/explore/citations.js"></script><script defer src="/explore/store.js"></script><script defer src="/explore/experiment.js"></script>'
        # Earlier, immutable Quarto material predates the native group role.
        doc=doc.replace('id="years" aria-label="Generation year"', 'id="years" role="group" aria-label="Generation year"')
        doc=doc.replace('<section class="compare" id="compare">','<section class="compare" id="compare"><div class="atlas-lab"><a href="/explore/evolution/">Family timelines</a> · <a href="/explore/forecasts/">Forecasts</a> · <a href="/explore/gemma/">Predict the 12B result</a> · <a href="#branches">Inspect global keys</a> · <a href="/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#parameter-history-reader">Return to Unit 19</a><div id="geometry"></div><button type="button" id="save-pair">Save comparison</button> <a href="/explore/notebook/">Notebook</a><p id="pair-status" role="status"></p><details><summary>Restore a historical Atlas v1 file</summary><input type="file" id="historical" accept=".json" aria-label="Historical scenario"><p id="conversion" role="status"></p></details></div>')
    target=re.search(r'<main\b[^>]*\sid="([^"]+)"',doc)
    if not target:
        doc,count=re.subn(r'<main\b','<main id="main"',doc,count=1)
        if not count:
            doc=re.sub(r'<(article|h1|section)\b(?![^>]*\sid=)',r'<\1 id="main"',doc,count=1)
    doc=re.sub(r'<a class="asi-skip-link"[^>]*>.*?</a>','',doc)
    nav=front.masthead(p,target[1] if target else 'main')
    base='../'*p.count('/')
    head=head.replace('href="/explore/', 'href="'+base+'explore/').replace('src="/explore/','src="'+base+'explore/')
    doc=doc.replace('src="/explore/reader.js"','src="'+base+'explore/reader.js"')
    if '</head>' in doc:
        doc=doc.replace('</head>',head+'</head>',1)
    else:
        doc=doc.replace('</title>','</title>'+head,1)
    if re.search(r'<body\b',doc,re.I):
        return re.sub(r'(<body\b[^>]*>)',lambda m:m[1]+nav,doc,count=1,flags=re.I)
    return re.sub(r'<(?:header|main|nav|article|h1|section)\b',lambda m:nav+m[0],doc,count=1,flags=re.I)

def pages(src,out,nodes,ui,models,volumes):
    def page(name,title,body):
        target=out/name
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title} · The ASI Stack</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="book-revision" content="{BOOK}"><meta name="atlas-build" content="{ui}">
<link rel="icon" href="/explore/stack.svg"><link rel="stylesheet" href="/explore/style.css"><link rel="stylesheet" href="/explore/menu.css"><script defer src="/explore/book.js"></script></head>
<body>{front.masthead('explore/'+name)}
<main id="main">{body}</main><footer><div class="wrap top"><a href="/">Complete book</a><a href="/explore/agents/">Agent access</a> · <a href="/agent-index.json">Agent index</a><a href="/explore/guide.json">Reader text, profiles and directory (JSON)</a><a href="/explore/release.json">Edition {BOOK[:9]}</a></div></footer></body></html>''')
    js='import {stack,thumb} from "./art.js";console.log(JSON.stringify([stack(),thumb(0),thumb(1),thumb(2)]))'
    art=json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=out))
    art[0]=re.sub(r'#map/(\d+)',lambda m:'/explore/map/#unit-'+m[1].zfill(2),art[0])
    cards=[('Reader','26 units','Follow the book from first principles to recursive improvement.','/reader/'),('Architecture explorer','53 models','Compare model families, layer patterns and memory costs.','/architecture/'),('Reading connections','26 concepts','Trace links between memory, planning and learning.','/explore/map/')]
    tiles=''.join(f'<a class="tile t{i}" href="{url}"><div class="art">{art[i+1]}</div><div class="info"><small>{count}</small><h3>{name}</h3><p>{text}</p></div></a>' for i,(name,count,text,url) in enumerate(cards))
    home = front.home((out.parent/'index.html').read_text(), art[0], BOOK, ui)
    for path in ['index.html','latest/index.html']:
        (out.parent/path).write_text(home)
    page('index.html','Investigate',f'''<div class="wrap page story"><h1>Investigate a result</h1>
<p>Start with a decision, inspect the record and try a different input.</p>
<p><a href="{front.TRAIN}">Try the train puzzle</a> · <a href="/explore/paths/">Three investigations</a> · <a href="/explore/evidence/">Check a claim</a></p>
<h2>What would you check first?</h2>
<p><a href="{front.GIT}">When plain Git tied our method</a> · <a href="{front.CORRECTION}">Why we withdrew a policy claim</a></p>
<p><a href="/training/guide.html#ticket-bridge">27 valid tickets, 22 wrong stops</a> · <a href="{front.REFLEX}">What if a system changes what we see?</a></p>
<p><a href="/reader/quickstart.html#scoped-writer">Build a writer</a> · <a href="/reader/quickstart.html#retry-table">Decide whether to retry</a> · <a href="/llms.txt">Agent chapter index</a></p></div>
<div class="wrap tiles">{tiles}</div>
<section class="wrap story"><h2>Trace a result through the book</h2>
<p>Start in the <a href="/products/narrative-book/">narrative book</a>, inspect the <a href="/products/architecture-reference/">architecture reference</a> for implementation details and use the <a href="/products/evidence-registry/">evidence registry</a> to check a case. All three views use this book revision.</p>
<p><a href="/appendices/B_glossary.html">Glossary</a> · <a href="/terminology/subject-index.html">Subject index</a> · <a href="/chapters/open-research-agenda-and-bibliography-plan.html">Research agenda</a> · <a href="/appendices/J_release_editions.html">Release editions</a> · <a href="/versions/index.json">Version index</a></p>
<p><a href="/explore/decisions/">Review decisions</a> · <a href="/explore/evolution/">Checkpoint families</a> · <a href="/explore/backup/">Recover an older link</a></p></section>
<div class="wrap investigations"><h2>Continue investigating</h2>
<a href="{pair('google/gemma-3-12b-pt','google/gemma-4-12B-it')}">Compare two 48-layer models</a>
<a href="/training/guide.html">Train a model</a><a href="/inference/guide.html">Improve inference</a>
<a href="/papers/">Read a paper</a><a href="/explore/frontier/">Check revised conclusions</a>
<a href="/explore/library/">Trace a source</a><a href="/explore/kits/">Replay an experiment</a>
<a href="/reader/quickstart.html">Try twelve decisions</a></div>
<details class="wrap"><summary>Explore the system by layer</summary>{art[0]}</details>''')
    research.install(src,out,page,save,BOOK)
    collections_site.views(src,out,page,nodes,save,BOOK)
    investigation=read(src/'agent-index.json')['investigations']
    branch=investigation['branches']
    import paths
    lessons=paths.install(src,out,page,save,BOOK,models,branch)
    payload=lessons['payload']
    launch=pair(*(r['id'] for r in branch))
    page('gemma/index.html','Gemma 12B',f'''<div class="wrap page story"><span class="micro">Architecture investigation · 12B</span><h1>Will the second conversation fit?</h1>
<p>Two 48-layer models both read 8,192 tokens. You have 600 MiB left for the next conversation’s keys and values. Assume BF16, separate key and value arrays, no prefix sharing and immediate eviction beyond each local window. Ignore allocator overhead.</p>
<h2>Read the two sources</h2><p>Compare the <a href="{branch[0]["source"]}">Gemma 3 reference class on GitHub</a> with the <a href="{branch[1]["source"]}">Gemma 4 text configuration on Hugging Face</a>. Trace one global read after five local reads. Which head counts and widths apply?</p>
<fieldset><legend>Predict which payload fits</legend>{''.join(f'<label><input type="radio" name="guess" value="{i}"> {t}</label>' for i,t in enumerate(['Only Gemma 3','Only Gemma 4','Both','Neither']))}</fieldset>
<details id="calculation"><summary>Check the arithmetic</summary>
<p>Both 12B models repeat five local blocks and one global block eight times. For one 8,192-token sequence, count two bytes per BF16 element in each of two separate arrays, one for keys and one for values.</p>
<p>With eviction, the 40 local blocks each keep 1,024 tokens. Both models spend 40 × 1,024 × 8 × 256 × 4 bytes, or 320 MiB, on these blocks.</p>
<p>All eight global blocks keep every token. Gemma 3 uses {branch[0]["global_key"][0]} KV heads × {branch[0]["global_key"][1]} elements per head. Gemma 4 uses {branch[1]["global_key"][0]} KV head × {branch[1]["global_key"][1]} elements. Each head doubles in width, but the number of heads falls eightfold. The global payload falls from 512 to 128 MiB.</p>
<p>Gemma 3 needs {payload["bounded"][0]} MiB. Only Gemma 4 fits the 600 MiB budget at {payload["bounded"][1]} MiB. These figures exclude allocator overhead.</p>
<label><input id="all-tokens" type="checkbox"> Retain all local tokens</label><p id="bill" data-costs="{esc(json.dumps(payload))}" role="status"></p>
<p>Full retention raises the common local cost to 2,560 MiB. The totals are {payload["full"][0]:,} and {payload["full"][1]:,} MiB. Neither fits. Test an early amendment and ask for an exact quotation before making any judgment about retrieval quality.</p></details>
<h2>Make the decision reproducible</h2><p><a id="launch" href="{launch}">Open the pair with these settings</a> and export the comparison. The general calculator declines the specialized Gemma 4 estimate. The exercise above adds explicit array assumptions. Its allocation is illustrative.</p>
<p>Save <a href="/architecture/compare.py" download>compare.py</a>, <a href="/architecture/layers.json" download>layers.json</a> and <a href="/architecture/sources.json" download>sources.json</a> alongside the export. Run <code>python3 -ISB compare.py --verify comparison.json</code> to check the profile and exchange.</p><p><a href="/{investigation['reader']}">Return to the exact Reader passage</a> · <a href="/architecture/#branches">Read the derivation</a> · <a href="/explore/notebook/?id=gemma-budget">Save a prediction</a></p></div>''')
    text_pins=json.dumps({k:sha((src/(k+'search.json')).read_bytes()) for k in ('','reader/','papers/')})
    page('search/index.html','Search','''<div class="wrap page story"><h1>Search the book</h1>
<p>Search titles, headings, definitions, studies, papers and graph records together. For exact wording inside a chapter or paper, choose one volume. The text index loads when you submit. Searches stay in this tab.</p>
<script type="application/json" id="text-pins">'''+text_pins+'''</script>
<form id="ask"><label for="question">Text or exact identifier</label><input type="search" maxlength="320" id="question" autocomplete="off" disabled class="field" required placeholder="Enter a phrase or passage ID"><fieldset id="find-mode"><legend>Look in</legend>
<label><input type="radio" name="mode" value="text" checked> Search by words</label>
<label><input type="radio" name="mode" value="exact"> Find an exact ID</label>
<label><input type="radio" name="mode" value="leads"> Suggested readings</label></fieldset>
<div class="row"><select hidden name="collection" aria-label="Collection"><option value="">All collections</option>'''+''.join(f'<option>{c}</option>' for c in ['Model','Reader','Chapter','Passage','Paper','Proof','Case','Term','Claim','Study','Run','Source','Guide','Essay','Activity'])+'''</select><select name="volume" aria-label="Volume"><option value="all">All collections</option><option value="">Technical book</option><option value="reader/">Human Reader</option><option value="papers/">Manuscripts</option></select>
<label id="within-label">Show <select name="within"><option value="">Every type</option>''' + ''.join(f'<option>{kind}</option>' for kind in ['Dictionary','Reader','Chapter','Appendix','Training','Inference','Paper','Source','Study','Run','Graph','Download','Guide']) + '''</select></label>
<button class="btn primary" disabled>Search</button><button type="reset" class="btn">Clear</button></div></form>
<p id="lead-limit" hidden>Suggestions are leads. Their reliability on unfamiliar questions remains unqualified. Check the cited passage and its limits.</p>
<p><a href="/#contents">Contents</a> · <a href="/explore/library/">Sources</a> · <a href="/explore/evidence/">Studies</a> · <a href="/explore/decisions/">Current claim decisions</a></p>
<noscript><p>Search requires JavaScript. Use the chapter directory below to browse the book.</p></noscript>
<p role="status" id="search-status"></p><ol id="hits"></ol>
<p>Checking an older result? <a href="/products/evidence-registry/claim-citations.html#reviews">Find the current decision</a>, then paste the exact claim or transition ID above. Check the study and the population before comparing counts.</p>
<p><a href="/explore/gemma/">Compare two 12B models</a> · <a href="/products/architecture-reference/">Chapter directory</a> · <a href="/products/evidence-registry/">Evidence</a> · <a href="/explore/agents/">Agent access</a> · <a href="/agent-index.json">Agent index</a></p></div><script defer src="/explore/resolve.js"></script><script defer src="/explore/search.js"></script>''')
    import trails
    trails.install(src,out,volumes,BOOK,page,read,save)
    page('../404.html','Missing record','<div class="wrap page"><h1>Record unavailable</h1><p>Check the edition or the spelling of the identifier.</p><a href="/explore/search/">Search by exact ID</a> · <a href="/versions/index.json">Edition history</a> · <a href="/explore/">Explore the book</a></div>')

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
