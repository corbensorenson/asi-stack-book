"""Conservative routing inventory. A content match cannot grant redistribution."""
from pathlib import Path,PurePosixPath
import collections,csv,gzip,hashlib,io,json,re,stat,sys,zipfile
site,ledger,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
manifest=json.loads((site/'explore/manifest.json').read_bytes())
rights=list(csv.DictReader(ledger.open()))
historic={r['path']:r for r in rights}
# Alias paths, generated mirrors and archive members can carry identical bytes.
# A later revision of an excluded source needs its own review. Preserve both
# the original route and the exact revision that matched.
excluded=collections.defaultdict(set)
for record in rights:
    if record['tag_route']!='excluded-no-grant':
        continue
    for revision in ('tag_git','book_git','integrated_git'):
        parts=record[revision].split()
        if len(parts)==3 and parts[1]=='blob':
            excluded[parts[2]].add((record['path'],revision))
uses=collections.Counter()
flags=[]
changed=[r for r in rights if r['since_initial_main']=='True']
assert len(changed)==529
with (out/'review.csv').open('w') as f:
    writer=csv.DictWriter(f,list(changed[0])+['decision'])
    writer.writeheader()
    for row in changed:writer.writerow(dict(row,decision='hold for revised grant or exclusion review'))
signatures={
 'private path':rb'/Users/|file:///|/private/var/folders/',
 'key material':rb'BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|gh[pousr]_[a-zA-Z0-9]{34,}|github_pat_[a-zA-Z0-9_]{50,}',
 'personal export':rb'PRIVATE-GUESS|private-note-control|private-asi-notes[.]json|private-draft[.]json',
 'local evaluation':rb'U01-U16-launch-review|paused-search[.]bundle|agent-inputs[.]json|[.]codex/attachments/',
 'private origin':rb'\.corben-workmail\.chatgpt\.site',
}
markers={k:re.compile(v) for k,v in signatures.items()}
hosts=collections.Counter()
def inspect(path,b,origin,depth=0):
    name=PurePosixPath(path.split('!')[-1])
    assert not name.is_absolute() and '..' not in name.parts and '\\' not in path and depth<=4
    digest=hashlib.sha256(b).hexdigest()
    uses[digest]+=1
    entry=historic.get(str(name),{})
    blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    exact=entry.get('tag_git','').endswith(' '+blob)
    for source,revision in sorted(excluded.get(blob,())):
        hits.writerow([path,digest,source,revision,blob,'review before public distribution'])
    category='embedded' if depth else 'archive' if path.startswith('explore/archive/') else 'alias' if path.startswith('latest/') else 'interface' if path.startswith('explore/') else 'book'
    if name.suffix in ('.woff','.woff2'):category='font'
    if name.suffix in ('.svg','.png','.pdf'):category='image or document'
    if 'site_libs/' in path:category='bundled library'
    route=entry.get('tag_route','unlisted') if exact else 'review derivative'
    if path.startswith('explore/fonts/'):route='see bundled SIL OFL notices'
    rows.writerow([path,digest,len(b),category,origin,route,'private only'])
    if uses[digest]==1:
        for what,regex in markers.items():
            if regex.search(b):flags.append([path,what])
        if name.suffix=='.html':
            hosts.update(x.decode(errors='replace') for x in re.findall(rb'<(?:script|iframe|img|video|audio)[^>]+src="https?://([^/"]+)',b))
    if b.startswith(b'PK\x03\x04'):
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            assert len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None
            for info in z.infolist():
                assert not stat.S_ISLNK(info.external_attr>>16)
                if not info.is_dir():inspect(path+'!'+info.filename,z.read(info),digest,depth+1)
    elif name.suffix=='.gz':
        inspect(path+'!'+name.stem,gzip.decompress(b),digest,depth+1)
with (out/'delivery.csv').open('w') as stream, (out/'exclusions.csv').open('w') as exceptions:
    hits=csv.writer(exceptions)
    hits.writerow(['delivery','sha256','excluded_source','matched_revision','git_blob','decision'])
    rows=csv.writer(stream)
    rows.writerow(['path','digest','size','category','derivation','historical_route','audience'])
    for key,(_,_,_,origin) in manifest['files'].items():inspect(key,(site/key).read_bytes(),origin)
    inspect('explore/manifest.json',(site/'explore/manifest.json').read_bytes(),'generator')
(out/'alerts.json').write_text(json.dumps(dict(markers=flags,remote_embeds=hosts),indent=1))
print('Changed inputs',len(changed),'artifacts including members',sum(uses.values()),'unique',len(uses),'flagged',len(flags),'remote embeds',hosts)
if flags or hosts:raise SystemExit('Review redacted paths before release')
