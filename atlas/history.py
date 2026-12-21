"""Retain verified historical passages. Only content from the reviewed v4 manifest can enter this archive."""
from pathlib import Path
from html import escape
from edition import read, sha, check
import json,hashlib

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
    check(set(choices)<=new,'unknown successor')
    if len(choices)>1:return 'split',choices
    if not choices:return 'removed',[]
    return ('renamed' if choices[0].split('#')[0]==path else 'moved'),choices

def install(src,out,old,save,book):
    manifest=read(old/'explore/manifest.json')
    def verified(path):
        check(sha(old/path)==manifest['files'][path][0],path)
        return read(old/path)
    previous=manifest['release']['source_commit']
    verified('reader/conclusion-claim-crosswalk.json')
    oldPages=crosswalk(old);newPages=crosswalk(src)
    volumes=read(src/'agent/sections.json')['volumes']
    current={v['path']+'#'+s['anchor']:s for v in volumes for s in v['sections']}
    changes={}
    for v in verified('agent/sections.json')['volumes']:
        path=v['path']
        if path not in oldPages:continue
        target=out/'archive'/previous/path
        target.parent.mkdir(exist_ok=True,parents=True)
        sections=[]; entries={}
        for section in v['sections']:
            item=verified(section['file'])
            anchor=section['anchor']
            check(item['source_commit']==previous and item['url'].endswith(path+'#'+anchor),'old packet')
            state,choices=transition(path,anchor,current,{})
            oldHash=digest([item[k] for k in ('text','tables','links','footnotes')])
            change=dict(state=state,successors=choices,section=oldHash,packet=sha(old/section['file']))
            if len(choices)==1:
                nextPacket=read(src/current[choices[0]]['file'])
                change['dataChanged']=oldHash!=digest([nextPacket[k] for k in ('text','tables','links','footnotes')])
            entries[anchor]=change
            links=''.join(f'<a href="/{escape(k)}">Read successor</a>' for k in choices)
            tables=escape(json.dumps(item['tables'],ensure_ascii=False,indent=2)) if item['tables'] else ''
            sections.append(f'<section id="{escape(anchor)}"><h2>{escape(item["heading"])}</h2><p>{escape(item["text"])}</p><pre>{tables}</pre><small>Section SHA-256 {oldHash}</small><p>{links}</p></section>')
        extra=sorted(k for k in current if k.startswith(path+'#') and k.partition('#')[2] not in entries)
        additions=''.join(f'<li><a href="/{escape(k)}">{escape(current[k]["heading"])}</a></li>'for k in extra)
        heading=escape(v['title'])
        target.write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{heading} · archive</title><style>body{{max-width:68ch;margin:3em auto;padding:1rem;font:18px/1.6 system-ui;overflow-wrap:anywhere}}pre{{white-space:pre-wrap}}section{{border-top:1px solid #ccc}}</style><main><p>Archived passage text and tables · {previous}</p><h1>{heading}</h1><a href="/{path}">Current chapter</a> <a href="/explore/notebook/">Notebook</a><h2>New in the next edition</h2><ul>{additions}</ul>'+''.join(sections)+'</main></html>')
        changes[path]=dict(old=oldPages[path],current=newPages.get(path),added=extra,entries=entries)
    save(out/'history.json',dict(book=book,previous=previous,pages=changes,
        calculatorChanged=sha(old/'explore/calculator.js')!=sha(out/'calculator.js'),
        profilesChanged=sha(old/'architecture/layers.json')!=sha(src/'architecture/layers.json'),
        presentationChanged=manifest['release']['frontend']!=read(out/'release.json')['frontend']))
