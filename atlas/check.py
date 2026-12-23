"""Verify exact on-disk byte preservation and audit every internal HTML route."""
from assemble import *
from urllib.parse import urljoin
import origin
import csv,gzip,collections,zipfile,io
def csvout(path,rows):
    with path.open('w',newline='') as f:
        wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)

def audit(root,src,auditdir,output):
    output.mkdir(parents=True,exist_ok=True)
    def known(name):return list(csv.DictReader((auditdir/name).open()))
    baseline={r['path']:r for r in known('files.csv')}
    pages={r['path']:r for r in known('pages.csv')}
    release=read(root/'explore/manifest.json')
    data=release['files']
    anchors={};targets=[];paths=[];errors=[];counts=collections.Counter()
    global BOOK
    BOOK=release['release']['source_commit']
    actual={p for p,_ in files(src) if not p.startswith('latest/')}
    aliases=edition.compatibility(actual)
    require(set(baseline)<=actual|set(aliases),'lost audit paths')
    for missing,target in aliases.items():
        baseline.setdefault(target,baseline.get(missing,{}))
    for name in actual|set(aliases):
        baseline.setdefault(name,{'owner':'M01','local_build_sha256':''})
    require(set(data)|{'explore/manifest.json'}=={p for p,_ in files(root)},'unlisted files')
    require(release['release']==read(root/'explore/release.json'),'wrong edition')
    projected = {}
    if release['release'].get('search') == 'literal-and-identifiers':
        import source_delivery
        projected = source_delivery.outputs(src, root, BOOK)
    def parse(doc):
        text=re.sub(r'<!--.*?-->|<(script|style)\b[^>]*>.*?</\1>', '',doc,flags=re.I|re.S)
        text=re.sub(r'<link rel="canonical" href="https://corbensorenson.github.io/asi-stack-book/[^"]*">','',text)
        # Metadata names are not HTML anchors. Keep all other checks intact.
        text=re.sub(r'<meta\s[^>]*>', '', text, flags=re.I)
        ids=set(html.unescape(id) for _,id in re.findall(r'''\s(?:id|name)=(["'])(.*?)\1''',text))
        return ids,[html.unescape(href)for _,href in re.findall(r'''\s(?:href|src|poster)=(["'])(.*?)\1''',text)]
    for p,(fingerprint,size,typ,owner) in data.items():
        b=(root/p).read_bytes()
        require(sha(b)==fingerprint and len(b)==size,p)
        key=p.removeprefix('latest/')
        if key!=p:require(data[key][0]==fingerprint,p)
        if key in baseline:
            require(data['latest/'+key][0]==data[key][0],p)
            original=(src/aliases.get(key,key)).read_bytes()
            if key in projected:require(b==projected[key],p)
            elif not key.endswith('.html'):require(b==origin.present(key,edition.compatibility_bytes(key,original,BOOK),origin.policy()),p)
        if key==p and p.endswith('.html'):
            anchors[p],links=parse(b.decode())
            targets.extend((p,h) for h in links)
            if key in baseline:
                old,_=parse(original.decode());require(old<=anchors[p],('lost anchors',p,sorted(old-anchors[p])[:5]))
        if key==p and p.endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(b))as z:require(z.testzip() is None,p)
        if key==p:counts[Path(p).suffix]+=1
        if b'/Users/' in b or b'file:///' in b:errors.append((p,'machine path'))
    def check(p,h):
        if not h:return 'empty'
        if h.startswith(PUBLIC):errors.append((p,'Pages navigation',h));return h
        if h.startswith(('data:','mailto:','tel:')):return 'inline'
        url=urlsplit(urljoin('https://atlas.invalid/'+p,h))
        if url.netloc!='atlas.invalid':return 'external'
        name=unquote(url.path.lstrip('/'))
        if not name or name.endswith('/'):name+='index.html'
        if name not in data and name+'/index.html' in data:name+='/index.html'
        if name not in data and name!='explore/manifest.json':
            errors.append((p,'missing',name));return name
        frag=unquote(url.fragment).split(':~:')[0]
        if frag and name.endswith('.html') and frag not in anchors[name.removeprefix('latest/')] and frag!='top':
            errors.append((p,'fragment',name,frag))
        return name
    for p,h in targets:check(p,h)
    for p,(fp,n,t,owner) in data.items():
        key=p.removeprefix('latest/');row=baseline.get(key,{})
        original=sha((src/aliases.get(key,key)).read_bytes()) if row else None
        status='preserved' if original==fp else 'enhanced' if row else 'native'
        link=(pages.get(key)or{}).get('original_redirect','')
        if key in aliases:status='historical stylesheet alias'
        if link:check(key,link);status='legacy redirect'
        paths.append(dict(path=p,object=owner,canonical=PUBLIC+key if row else '',destination='/'+p,alias_target=link,status=status,
                          revision=BOOK,original_audit=row.get('local_build_sha256',''),approved=original,sha256=fp,bytes=n,media=t,ticket=row.get('owner','Atlas'),
                          fallback=('/'+key if key!=p else 'approved Pages copy' if row else 'book directory'),
                          verification='byte inventory and anchor scan' if t=='text/html' else 'byte inventory',
                          limitation='Functional controls sampled by journey. HTTP coverage reported separately.'))
    routes=read(root/'explore/routes.json')
    for v in routes['volumes']:
        for s in v['sections']:
            check('',v['path']+'#'+s['anchor'])
            obj=read(root/s['file']); require(obj['source_commit']==BOOK and obj['url'].endswith(v['path']+'#'+s['anchor']),s['file'])
    for r in routes['crosswalk']:
        for p in [r['technical_path'],'reader/'+r['reader_path']]:
            require('data-unit="'+r['unit_id']+'"' in (root/p).read_text(),p)
    links=known('reader-links.csv')
    for row in links:
        h=local(row['href'])
        row['destination']=h
        if h.startswith('/'):check('',h)
        if h.startswith('#read/'):row['destination']='/'+read(HERE/'v1/links.json')['units'][h.split('/')[1]]['path']
    refrows=[]
    for path in (auditdir/'hardcoded.txt').read_text().splitlines():
        cat='source identity or citation'
        if re.search(r'(?:archive|evidence|run|result|histor|ledger|snapshot)',path):cat='retained record'
        if path.startswith(('scripts/','skills/','tests/','.github/')):cat='public defaults or validation contract'
        if 'schema' in path:cat='schema identity'
        refrows.append(dict(path=path,classification=cat,action='preserve source identity and public defaults. Rebase operational navigation in the private projection.'))
    csvout(output/'references.csv',refrows);csvout(output/'paths.csv',paths);csvout(output/'reader-links.csv',links)
    stats=dict(manifest=sha((root/'explore/manifest.json').read_bytes()),revision=BOOK,paths=len(paths),pages=len(anchors),local_targets=sum(1 for _,h in targets if not urlsplit(h).scheme),target_count=len(targets),errors=errors,types=dict(counts),reader_links=len(links),folds=sum(bool(x['original_redirect'])for x in pages.values()),changed_from_audit=sum(x['approved']!=x['original_audit']for x in paths if x['approved']and not x['path'].startswith('latest/')))
    save(output/'inventory.json',stats)
    print(len(targets),'link occurrences;',len(errors),'issues',errors[:4],counts['.zip'],counts['.py'],flush=True)
    require(not errors,'inspect inventory.json')
if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
