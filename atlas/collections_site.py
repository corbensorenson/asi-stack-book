"""Static views over the public registry, bibliography, downloads and graph."""
from collections import defaultdict,Counter
from pathlib import Path
from urllib.parse import quote
from html import escape as e
import json,re,gzip,zipfile,hashlib

REG='products/evidence-registry/'
GRAPH=REG+'knowledge-graph/'
def load(p):return json.loads(p.read_bytes())
def kit_anchor(path):
    # The same filename can occur in several unrelated experiments.
    return 'file-'+hashlib.sha256(path.encode()).hexdigest()[:16]


def link(url,title):
    return f'<a href="{e(url)}">{e(title)}</a>'
def graph(id):
    return '/'+GRAPH+'?node='+quote(id,safe='')
def box(title,body):
    return f'<div class="wrap page story"><h1>{e(title)}</h1>{body}</div>'
def short(pat,text):
    m=re.search(pat,text,re.S|re.I)
    return re.sub('<[^>]*>','',m[1]).strip() if m else ''

def views(src,out,page,nodes,save,book):
    reg=src/REG
    graphdata=json.load(gzip.open(reg/'knowledge-graph/graph.json.gz'))
    items={n['id']:n for n in graphdata['nodes']}
    coverage=graphdata['coverage']
    if (len(items)!=len(graphdata['nodes']) or graphdata['source_commit']!=book or
        Counter(n['kind'] for n in items.values())!=coverage['nodes'] or
        Counter(e['predicate'] for e in graphdata['edges'])!=coverage['edges']):
        raise ValueError('Inconsistent research graph inventory')
    assert all({r['from'],r['to']}<=items.keys() for r in graphdata['edges'])
    assert not graphdata['unresolved']
    pages=[];rows=[];terms=load(src/GRAPH/'dictionary.json')['terms']
    dictionary={t['id']:t for t in terms}
    for id,n in items.items():
        kind=n['kind']
        k={'study_run':'Run','study':'Study','proof_target':'Proof','claim':'Claim','evidence_case':'Case','source':'Source','concept':'Term','evidence_passage':'Passage'}.get(kind)
        if not k:continue
        dest=graph(id)
        if id in dictionary:
            t=dictionary[id];dest='/'+t['url']
            for a in t['aliases']:rows.append([a,t['term'],dest,k,t['definition']])
        rows.append([id,n['title'],dest,k,n.get('support_state','') or 'Open the record and inspect its typed relationships.'])
    # Keep large exact-identifier directories separate from the initial question response.
    lookup=load(out/'directory.json');lookup['rows'].extend(rows)
    by=defaultdict(list)
    for f in sorted((reg/'bibliographies').glob('*.json')):
        records=load(f)
        if not isinstance(records,list):continue
        for r in records:
            by[r['id']].append((f.stem,r))
    unit_of={r['chapter_id']:r for r in load(src/'reader/route-map.json')['routes']}
    for f in sorted((src/'papers').glob('*.html')):
        if f.name=='index.html':continue
        id=f.stem; path='papers/'+f.name
        title=short('<title[^>]*>(.*?)</title>',f.read_text()).split(' – The ASI Stack')[0]
        lookup['rows'].append([id,title,'/'+path,'Paper','Read the manuscript and check the version and attribution on the title page.'])
        sources={n['id'][7:] for n in items.values() if n['kind']=='source' and n.get('url')==path}|{id}
        owners={owner for s in sources for owner,_ in by[s] if owner in unit_of}
        notes=''.join(f'<li>{link("/chapters/"+c+".html",items["chapter:"+c]["title"])} · {link("/"+REG+"bibliographies/"+c+".html","Bibliography")} · {link("/"+REG+"bibliographies/"+c+".bib","BibTeX")} · {link("/reader/"+unit_of[c]["reader_path"],"Reader unit")}</li>' for c in sorted(owners))
        if not owners:notes='<li>Derived from the book. No assigned chapter bibliography. Suggested chapter targets do not count as independent evidence.</li>'
        pages.append(f'<details id="{id}"><summary>{e(title)}</summary><p>{link("/"+path,"Read the paper")} · {link(graph("source:"+id),"Source record") if "source:"+id in items else link("/papers/","Library")}</p><ul>{notes}</ul></details>')
    if not pages or len(pages)!=len(set(pages)):raise ValueError('Missing or duplicate paper')
    save(out/'directory.json',lookup)
    import library
    library.build(src,out,page,save,book,by,''.join(pages))
    citations=load(reg/'claim-citations.json')
    arguments={c['id']:c for c in load(out/'claims.json')['records']}
    claims=[]
    for u in load(src/'reader/conclusion-claim-crosswalk.json')['units']:
        claims.append(f'<details class="reading-group"><summary>Unit {u["order"]} · {e(u["title"])} ({len(u["owners"])})</summary>')
        for owner in u['owners']:
            id=owner['core_claim_id'];k=owner['chapter_id'];path=owner['live_technical_path']
            links=[link('/'+path,'Argument'),link(graph('claim:'+id),'Evidence relationships'),link('/'+REG+'bibliographies/'+k+'.html','Cited sources'),link('/'+u['public_path'],'Owning unit')]
            scoped=[r for r in citations if r['parent']==id or r['chapter_claim']==id]
            tests=''.join(f'<p>{link("/"+r["url"],r["title"])} · {e(r["state"])}. {e(r["proposition"])} {e(" · ".join(r["limits"]))}</p>' for r in scoped)
            sources=' · '.join(link(graph('source:'+s),items['source:'+s]['title']) for s in owner['source_ids'][:3] if 'source:'+s in items)
            a=arguments[id]
            challenge=''.join(f'<p><strong>{label}</strong> · {e(a[k])}</p>' for k,label in [('question','Exercise'),('intervention','Try'),('misconception','Common mistake'),('rival','Competing explanation'),('unit','Proposed unit'),('measurement','Observation status'),('outcome','Decisive observation'),('assumption','Limit'),('comparator','Alternative'),('test','Proposed check'),('reverse','Reconsider when')])
            claims.append(f'<article id="{id}"><small>{e(owner["claim_label"])} · {e(owner["support_state"])} support</small><h2>{e(owner["title"])}</h2><p>{e(owner["core_claim"])}</p><p>{" · ".join(links)}</p><p>{sources}</p><details><summary>What would change this conclusion?</summary>{challenge}<p>{link(a["exercise"],"Try the chapter exercise")} · {link("/explore/claims.json","Field sources")}</p><p>{e(u["central_question"])}</p><p>{e(str(u["conclusion_change"]))}</p>{tests or "<p>No selected claim-level replay linked here. Use the chapter’s test and compare the simplest rival at equal cost.</p>"}</details></article>')
        claims.append('</details>')
    studies=load(reg/'research-studies.json')['studies']
    study=''
    for s in studies:
        target=items['study:'+s['id']]['url']
        study+=f'<details id="study-{s["id"]}"><summary>{e(s["question"])}</summary><p>{e(s["summary"])}</p><p>{e(s["limit"])}</p><p>{e(s["change"])}</p>{link("/"+target,"Inputs, costs and replay")} · {link("/explore/frontier/#"+s["id"],"Challenge this result")} · {link(graph("study:"+s["id"]),"Runs and cases")}</details>'
    page('evidence/index.html','Check a claim',box('Check a claim','<h2>Did the new reviewer actually catch more mistakes?</h2><p>We cannot tell from this run. The selector could see acceptable answers before delivery. A fair test hides them until both reviewers have committed their choices.</p><form hidden id="evidence-filter"><label>Topic <input type="search" name="topic"></label> <label>Evidence <select name="type"><option value="">Show all</option><option value="studies">Reported studies</option><option value="reading-group">Chapter arguments</option></select></label><button class="btn" type="reset">Clear</button><p role="status"></p></form><script defer src="/explore/filter.js"></script><p><a href="/explore/decisions/">What changed across 25 decisions?</a> · <a href="/explore/decisions/governed-usefulness.held-out-local-policy-effect/">Why the nine releases lost support</a></p><p>A chapter argument and a test of one condition answer different questions. Check the rival, inputs and limitations in the study before transferring its result.</p><p><a href="/products/evidence-registry/citation-history.html">Correction history</a> · <a href="/products/evidence-registry/proof-declarations.html">Exact proof declarations</a> · <a href="/explore/kits/">Replay catalog</a></p><h2>Study questions</h2>'+study+'<h2>Chapter arguments</h2>'+''.join(claims)))
    save(out/'studies.json',{'book':book,'studies':[{k:s[k]for k in ('id','title','question','limit','change','date','summary','result_summary')} for s in studies]})
    reading={n['id']:n for n in nodes}
    mesh='';cards=''
    connected=defaultdict(list)
    for edge in graphdata['edges']:
        for key,other,word in [('from','to','Outgoing'),('to','from','Incoming')]:
            if edge[key].startswith('reader_unit:'):
                label={'teaches_chapter':'explains the reasoning of','illustrated_by':'has a worked illustration in','reader_example':'gives an example for'}.get(edge['predicate'],edge['predicate'].replace('_',' '))
                end=items[edge[other]]
                connected[edge[key]].append(f'<li>{word} · {e(items[edge["from"]]["title"])} {e(label)} {e(items[edge["to"]]["title"])} · {link(graph(end["id"]),"Inspect relationship")}</li>')

    by_unit={u['unit_id']:u for u in load(src/'reader/conclusion-claim-crosswalk.json')['units']}
    for n in nodes:
        unit=by_unit[n['id']]
        first=arguments[unit['owners'][0]['core_claim_id']]
        nearby=reading.get(f"unit-{int(n['id'][-2:])-1:02}") or reading['unit-02']
        context=f'''<p>Background · {link('#'+nearby['id'],nearby['label'])}. {e(nearby['question'])}</p>
<p>Challenge · {e(first['rival'])}</p><p>{link(first['exercise'],'Try a case')} · {e(first['question'])}</p>
<p>{link('#'+n['id'],'Link to this unit')} · {link('/explore/evidence/#'+first['id'],'Inspect the related claim')}</p>'''
        x,y=n['x'],n['y']
        refs=''
        for dest in n['links']:
            other=reading[dest]
            why='Reading sequence' if abs(int(dest[-2:])-int(n['id'][-2:]))==1 else 'Cross-reference'
            refs+=f'<li>{why} to {link("#"+dest,other["label"])} · {e(other["question"])}</li>'
            mesh+=f'<line stroke="#93abd5" x1="{x}" y1="{y}" x2="{other["x"]}" y2="{other["y"]}"/>'
        cards+=f'<details class="reading-group"><summary>{n["id"][-2:]} · {e(n["label"])}</summary><article id="{n["id"]}"><small>{e(n["group"])} · {n["id"]}</small><h2>{e(n["label"])}</h2><p>{e(n["question"])}</p>{link("/"+n["path"],"Read the unit")} · {link(graph("reader_unit:"+n["id"]),"Typed research graph")}{context}<ul>{refs}</ul><details><summary>Research links and direction</summary><ul>{"".join(connected["reader_unit:"+n["id"]]) or "<li>No typed link recorded.</li>"}</ul></details><a href="#overview">Return to map</a></article></details>'
    for n in nodes:
        mesh+=f'<a href="#{n["id"]}" aria-label="{e(n["label"])}"><circle fill="#244fe6" cx="{n["x"]}" cy="{n["y"]}" r="17"/><text x="{n["x"]}" y="{n["y"]+5}" fill="white" text-anchor="middle">{n["id"][-2:]}</text></a>'
    page('map/index.html','Reading connections',box('Reading connections',f'<p>{ " · ".join(link("#unit-"+k,reading["unit-"+k]["label"]) for k in ("13","12","14","10","24")) }</p><p>Choose a numbered unit. The list gives the direction of each reading link. The groups are editorial. Proximity carries no evidence weight.</p><p><a href="/{GRAPH}">Research graph</a> · <a href="/{GRAPH}dictionary.html">Dictionary</a> · <a href="/{GRAPH}works.html">Works</a> · <a href="/terminology/subject-index.html">Subjects</a> · <a href="/terminology/concordance.html">Concordance</a></p><details id="overview" open><summary>Map and zoom</summary><input type="range" id="mapzoom" aria-label="Map magnification" min="100" max="230" value="100"><div style="overflow:auto"><svg viewBox="25 25 970 700" aria-label="Reader unit connections">{mesh}</svg></div></details>'+cards))
    downloads=[]
    for p in sorted(src.rglob('*')):
        if p.suffix not in ['.py','.zip'] or 'latest' in p.relative_to(src).parts:continue
        path=p.relative_to(src).as_posix()
        data=p.read_bytes()
        contents=[]
        if p.suffix=='.zip':
            with zipfile.ZipFile(p) as z:
                assert not z.testzip()
                contents=z.namelist()
        guide=next((f for f in contents if f.lower().endswith('readme.md')),next((f for f in contents if f.endswith('.md')),None))
        purpose=path.rsplit('/',1)[0].split('/')[-1].replace('_',' ')
        check='python3 -m zipfile -t '+p.name if contents else 'python3 -m py_compile '+p.name
        route='/appendices/research-experiment-templates.html' if path.startswith('experiments/') else '/'+REG
        if 'inference' in path:route='/inference/guide.html'
        if 'training' in path:route='/training/guide.html'
        if path.startswith('architecture/'):route='/architecture/'
        downloads.append(dict(path=path,anchor=kit_anchor(path),title=p.name,purpose=purpose,contents=contents,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),check=check,guide=guide,route=route))
    save(out/'downloads.json',dict(book=book,records=downloads))
    tasks={
        'architecture':'Compare model structures','decision lab':'Test a scoring rule',
        'course lab':'Connect training to inference','training journeys':'Fit the ticket model',
        'inference lab':'Check serving cost and output','last shift':'Recover a handoff',
        'maintenance observation':'Check recovery after interruption','neural architecture diagnostics':'Diagnose a model component',
        'review study':'Compare reviewers','review capacity':'Measure review queues',
        'residency':'Check memory placement','precision':'Compare numerical precision',
        'intelligence development':'Break a shortcut','builder transfer':'Try a new task',
        'digits':'Check a small classifier','journey capstone':'Choose a ticket service',
        'compression':'Test what survives a shorter message'}
    by_task=defaultdict(list)
    for r in downloads:
        task=tasks.get(r['purpose'])
        if not task:
            task='Look up and cite a passage' if 'reader' in r['title'] or 'read_book' in r['title'] else 'Replay '+r['title'].split('.')[0].replace('-replay','').replace('-',' ')
        by_task[task].append(link('#'+r['anchor'],r['title']))
    catalog='<details><summary>Choose by task</summary>'+''.join(f'<p>{e(t)} · {" · ".join(by_task[t])}</p>' for t in sorted(by_task))+'</details>'
    kits=catalog+''.join(f'''<article id="{r['anchor']}" class="kit">
<h2>{e(r['title'])} · {e(r['purpose'])}</h2>
<p>{link("/"+r["path"],"Download")} · {r["bytes"]:,} bytes · {link(r["route"],"Lesson or registry")}</p>
<p>SHA-256 <code>{r["sha256"]}</code></p>
<p>Check locally with <code>{e(r["check"])}</code>.</p>
<p>{e("Start with "+r["guide"] if r["guide"] else "Read the script and its dependencies first.")}</p>'''
        + ('<details><summary>Archive contents</summary><ul>'
           + ''.join('<li>'+e(name)+'</li>' for name in r['contents'])+'</ul></details>' if r['contents'] else '')
        + '</article>' for r in downloads)
    page('kits/index.html','Replay catalog',box('Replay catalog',f'<p>Edition {book[:9]}. <a href="https://github.com/corbensorenson/asi-stack-book/blob/{book}/LICENSE.md">Check rights by exact file and release</a> before reuse. A download grants no additional rights. Start in a new folder with Python 3.12. Inspect archive paths and scripts first. Extract only reviewed entries into an empty subfolder. A clean syntax or ZIP check leaves behavior untested. <a href="/explore/paths/">See runnable checks and expected results</a>.</p><p>Compare the SHA-256 digest first. The Python 3 commands check the archive or syntax locally. Expect exit code zero. For the experiment, follow the listed guide in a clean directory, including its runtime and data requirements. The checks alone cannot reproduce a result.</p><p>{link("/training/guide.html","Training")} · {link("/inference/guide.html","Inference")} · {link("/explore/downloads.json","Agent catalog")} · {link("/appendices/research-experiment-templates.html#notice-budget","Try the notice desk")}</p>'+kits))
