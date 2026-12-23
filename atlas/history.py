"""Retain verified historical passages. Each edition must match its reviewed manifest."""
from pathlib import Path
from html import escape
from edition import read, sha, check
import json,hashlib,re

def digest(row):
    return hashlib.sha256(json.dumps(row,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def crosswalk(root):
    data=read(root/'reader/conclusion-claim-crosswalk.json')['units']
    pages={}
    for u in data:
        pages[u['public_path']]=dict(source=u['human_reader_source_sha256'],unit=u['unit_id'],
                   support=digest([(o['claim_label'],o['support_state']) for o in u['owners']]))
        for o in u['owners']:
            pages[o['live_technical_path']]=dict(source=o['technical_source_sha256'],unit=u['unit_id'],
                support=digest((o['claim_label'],o['support_state'])))
    return pages

def transition(path,anchor,new,moves):
    key=path+'#'+anchor
    if key in new:return 'present',[key]
    choices=moves.get(key,[])
    check(set(choices).issubset(new),'unknown successor')
    if len(choices)==1 and sum(choices[0] in dest for dest in moves.values())>1:return 'merged',choices
    if len(choices)>1:return 'split',choices
    if not choices:return 'removed',[]
    return ('renamed' if choices[0].split('#')[0]==path else 'moved'),choices

def equivalent_frontend(base,successor,key="v13",previous=()):
    """Coalesce two pinned releases only if every passage agrees."""
    pins=read(Path(__file__).with_name('change.json'))
    def checked(root,key):
        manifest=root/'explore/manifest.json'
        check(sha(manifest)==pins[key],key+' baseline')
        m=read(manifest)
        def verified(name):
            check(sha(root/name)==m['files'][name][0],name)
            return read(root/name)
        index=verified('explore/citation-index.json')
        check(index['book']==m['release']['source_commit'] and index['release']==m['release']['frontend'],key+' identity')
        return index,verified
    original,earlier=checked(base,'v11')
    updated,later=checked(successor,key)
    releases=[original['release'],*previous]
    check(updated['release'] not in releases and
          updated==dict(original,release=updated['release'],compatible=releases),key+' passage index')
    for volume in original['paths'].values():
        path='explore/citations/'+volume+'.json'
        data=earlier(path)
        for record in data['records'].values():
            check(record['release']==original['release'],'wrong original reader')
            record['release']=updated['release']
        check(data==later(path),'changed passage '+volume)
    return updated['release']

def install(src,out,old,save,book,edition='history',moves=None,compatible=None):
    from citation import canonical
    if moves is None:moves=read(Path(__file__).with_name('change.json'))['moves']

    manifest=read(old/'explore/manifest.json')
    def verified(path):
        check(sha(old/path)==manifest['files'][path][0],path)
        return read(old/path)
    previous=manifest['release']['source_commit']
    if edition in ('history-v29','history-v31'):
        key=edition.removeprefix('history-')
        check(sha(old/'explore/manifest.json')==read(Path(__file__).with_name('change.json'))[key],key+' baseline')
        check(previous!=book,'Coalesce same-book revisions only after comparing citations')
    if edition=='history-v11':
        check(sha(old/'explore/manifest.json')==read(Path(__file__).with_name('change.json'))['v11'],'v11 baseline')
        if previous==book:
            # Allow the old UI only after checking every original passage.
            before=verified('explore/citation-index.json')
            index=read(out/'citation-index.json')
            release=manifest['release']['frontend']
            check(before==dict(index,release=release) and index['book']==book,'changed citation index')
            for volume in before['paths'].values():
                path='citations/'+volume+'.json'
                original=verified('explore/'+path)
                current=read(out/path)
                for record in current['records'].values():
                    check(record['release']==index['release'],'unexpected candidate frontend')
                    record['release']=release
                check(original==current,'changed citation fields '+volume)
            save(out/'citation-index.json',dict(index,compatible=[release,*(compatible or [])]))
            return
    if edition=='history-preview':
        check(sha(old/'explore/manifest.json')==read(Path(__file__).with_name('change.json'))['preview'],'preview baseline')
    verified('reader/conclusion-claim-crosswalk.json')
    oldPages=crosswalk(old);newPages=crosswalk(src)
    display = {}
    if edition == 'history-v6':
        fingerprints = read(Path(__file__).with_name('v6-display.json'))
        check(fingerprints['manifest']==sha(old/'explore/manifest.json'),'v6 bookmark baseline')
        display = fingerprints['pages']
    volumes=read(src/'agent/sections.json')['volumes']
    current={v['path']+'#'+s['anchor']:s for v in volumes for s in v['sections']}
    changes={}
    for v in verified('agent/sections.json')['volumes']:
        path=v['path']
        if path not in oldPages and edition=='history':continue
        owner=oldPages.get(path,dict(unit=v['id'],source=None,support=None))
        check(sha(old/path)==manifest['files'][path][0],'historical page')
        binding=re.search(r'class="atlas-reader"[^>]*data-source="([a-f0-9]{64})"',(old/path).read_text())
        owner=dict(owner,bookmarkSource=binding[1] if binding else None)
        target=out/'archive'/previous/path
        target.parent.mkdir(exist_ok=True,parents=True)
        sections=[]; entries={}
        if edition in ('history-preview','history-v9','history-v11','history-v29','history-v31'):
            # Keep the original digest-verified records separate from today's citations.
            original=verified('explore/citations/'+v['id']+'.json')
            check(original['book']==previous,'preview citation revision')
            save(out/'citations'/(edition.removeprefix('history-')+'-'+v['id']+'.json'),dict(book=book,records=original['records']))
        for section in v['sections']:
            item=verified(section['file'])
            anchor=section['anchor']
            check(item['source_commit']==previous and item['url'].endswith(path+'#'+anchor),'old packet')
            key=path+'#'+anchor
            check(key in current or key in moves,'unreviewed removal '+key)
            state,choices=transition(path,anchor,current,moves)
            oldHash=canonical(item)
            change=dict(id=v['id']+'#'+anchor,title=item['heading'],state=state,successors=choices,section=oldHash,packet=sha(old/section['file']))
            if len(choices)==1:
                nextPacket=read(src/current[choices[0]]['file'])
                change['dataChanged']=oldHash!=canonical(nextPacket)
            if anchor in display.get(path, {}):
                change['display'] = display[path][anchor]
            entries[anchor]=change
            links=''.join(f'<a href="/{escape(k)}">Read successor</a>' for k in choices)
            tables=escape(json.dumps({k:item[k] for k in ('tables','footnotes','links') if item[k]},ensure_ascii=False,indent=2))
            sections.append(f'<section id="{escape(anchor)}"><h2>{escape(item["heading"])}</h2><p>{escape(item["text"])}</p><pre>{tables}</pre><small>Section SHA-256 {oldHash}</small><p>{links}</p></section>')
        extra=sorted(k for k in current if k.startswith(path+'#') and k.partition('#')[2] not in entries)
        additions=''.join(f'<li><a href="/{escape(k)}">{escape(current[k]["heading"])}</a></li>'for k in extra)
        heading=escape(v['title'])
        target.write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{heading} · archive</title><style>body{{max-width:68ch;margin:3em auto;padding:1rem;font:18px/1.6 system-ui;overflow-wrap:anywhere}}pre{{white-space:pre-wrap}}section{{border-top:1px solid #ccc}}</style><main><p>Archived passage text and tables · {previous}</p><h1>{heading}</h1><a href="/{path}">Current chapter</a> <a href="/explore/notebook/">Notebook</a><h2>New in the next edition</h2><ul>{additions}</ul>'+''.join(sections)+'</main></html>')
        changes[path]=dict(old=owner,current=newPages.get(path),added=extra,entries=entries)
    save(out/(edition+'.json'),dict(manifest=sha(old/'explore/manifest.json'),release=manifest['release']['frontend'],book=book,previous=previous,pages=changes,compatible=compatible or [],
        calculatorChanged=sha(old/'explore/calculator.js')!=sha(out/'calculator.js'),
        profilesChanged=sha(old/'architecture/layers.json')!=sha(src/'architecture/layers.json'),
        presentationChanged=manifest['release']['frontend']!=read(out/'release.json')['frontend']))
