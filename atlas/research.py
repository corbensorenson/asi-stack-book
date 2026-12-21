"""Publish bounded questions, correction history, and the calculator used by the book."""
from collections_site import *

def install(src,out,page,save,book):
    arch=(src/'architecture/index.html').read_text()
    code=(Path(__file__).parent.parent/'assets/architecture/explorer.js').read_text()
    import subprocess,runpy
    if hashlib.sha256(code.encode()).hexdigest()!='45b5b89ac8c05d481dfa02094c6e7b1656e0c85623f2931006c5b021d65344f2' or code.strip() not in arch:
        raise ValueError('Review the architecture/2 named export contract')
    # JavaScript hoists named functions. Return their definitions before any DOM code runs.
    export="function named(){return [legacy,comparison,sorted];\n"+code+"\n} console.log(named().map(f=>f.toString()).join('\\n'))"
    parts=subprocess.check_output(['node'],input=export,text=True)
    data=load(src/'architecture/layers.json')
    api=runpy.run_path(str(src/'architecture/compare.py'))
    data.update(projections={r['id']:api['profile'](r) for r in data['models']},rank=api['RANK'])
    if json.dumps(data,ensure_ascii=False).replace('<','\\u003c') not in arch:
        raise ValueError('Profile export and rendered architecture disagree')
    save(out/'calculator.json',dict(data,book=book))
    calc="""function calculator(data){
      const {models:rows,projections,rank}=data, by=id=>rows.find(r=>r.id===id);
      const $=id=>id==='records'?{textContent:JSON.stringify({as_of:data.as_of})}:{max:({loops4:64,loops48:4})[id]};
    """+parts+"""
      function verify(c) {
        if(c.formula!=='architecture/2'||!Array.isArray(c.pair)||new Set(c.pair).size!==2)throw Error('Expected two distinct architecture/2 profiles');
        const fresh=comparison(c.pair,c.tokens,c.retention,c.overrides);
        if(JSON.stringify(sorted(fresh))!==JSON.stringify(sorted(c)))throw Error('Changed result, revision or assumptions');
        return fresh;
      }
      return {verify,comparison};
    }
    """
    (out/'calculator.js').write_text(calc)
    here=Path(__file__).parent
    claims=[]
    for u in load(src/'reader/conclusion-claim-crosswalk.json')['units']:
        for owner in u['owners']:
            claims.append(dict(id=owner['core_claim_id'],claim=owner['core_claim'],source='/'+owner['live_technical_path'],limit=owner['claim_label']+' · '+owner['support_state']+' support',next=u['conclusion_change']))
    save(out/'claims.json',dict(book=book,records=claims))
    records=load(src/REG/'citation-current.json')['passages']
    atlas,method,old=records[:3]
    assert atlas['id']=='atlas-corrected-decision' and old['record_version']=='superseded'
    rows=[]
    for r in [old,atlas]:
        rows.append(dict(id=r['id'],claim=r['question'],state=r['record_version'],source='/'+r['url'],finding=r['summary'],limit=r['limit'],
            rival='The largest apparent gain may come from omitting a feasible fixed policy.',
            assumption='The short list of comparators covers the real alternatives.',
            test='Check the buy-all rule before funding another selector.',
            next='On new worlds freeze the comparator pool first. Recompute mean headroom at budget 128.',
            reverse='Reconsider continuation if the preregistered screen clears 0.04 on fresh material.',
            reviewed='2026-12-21'))
    for s in load(src/REG/'research-studies.json')['studies']:
        rows.append(dict(id=s['id'],claim=s['question'],source='/'+REG+'study-'+s['id']+'.html',state=s['disposition'],finding=s['result_summary'],limit=s['limit'],rival='A simpler rule with the same inputs and budget may explain the result.',assumption=s['limit'],test=s['change'],next=s['change'],reverse=s['change'],reviewed=s['date'],conditions=s['method']))
    section=(here.parent/'assets/architecture/chapter.md').read_text().split('## 7. Three forecasts that could be wrong')[1].split('\n## ',1)[0]
    statements=[line.strip('|').split('|') for line in section.splitlines() if line.startswith('| **')]
    if len(statements)!=3 or any(len(row)!=3 for row in statements):
        raise ValueError('Architecture forecast schema changed')
    for i,row in enumerate(statements):
        a,b,c=[x.strip().replace('**','').replace(chr(96),'') for x in row]
        rows.append(dict(id='forecast-'+str(i+1),claim=a,state='Editorial forecast · outcome unresolved',source='/architecture/#7-three-forecasts-that-could-be-wrong',finding=b,limit='Score through 31 December 2028. Require a new qualifying release and inspectable architecture. Count each publisher once per proposition.',rival=c,assumption='Enough qualifying releases will disclose their architecture.',test='Inspect a new config and check the report against executable code.',next='Record a publisher, release date, configuration and any qualification dispute.',reverse=c,reviewed='2026-12-21'))
    rows.append(dict(id="gemma-budget",claim="Which 12B checkpoint fits the remaining cache budget?",state="Worked example",source="/architecture/#branches",finding="With independent BF16 K and V arrays at 8,192 tokens and immediate local eviction the two payloads are 832 and 448 MiB.",limit="Payload only. No runtime speed or quality measurement.",rival="Keeping expired entries can eliminate both candidates.",assumption="The runtime actually evicts at the configured local window.",test="Trace retained positions for one 8,192-token sequence.",next="Measure resident cache payload separately from allocator overhead.",reverse="With full retention neither fits 600 MiB.",reviewed="2026-12-21"))
    save(out/'frontier.json' ,dict(book=book,records=rows,changes=[dict(previous=old['id'],current=atlas['id'],type='decision and comparison set',method=method['summary'])]))
    cards=''
    for r in rows:
        fields=[('Evidence',r['finding']),('Scope',r['limit']),('Rival',r['rival']),('Weak assumption',r['assumption']),('Next test',r['test']),('Measure',r['next']),('Reconsider when',r['reverse'])]
        seen=set();body=''
        for label,text in fields:
            if text in seen:continue
            body+=f'<p><strong>{label}</strong> · {e(text)}</p>';seen.add(text)
        cards+=f'<article id="{r["id"]}"><small>{e(str(r["state"]))} · {e(str(r["reviewed"]))}</small><h2>{e(r["claim"])}</h2>{body}<p>{link(r["source"],"Read the source")} · {link("/explore/notebook/?id="+r["id"],"Save a question")}</p></article>'
    page('frontier/index.html','Research frontier',box('Research frontier','''<p>Start with <a href="/reader/first-lesson.html">one decision</a>, <a href="/explore/kits/">replay a result</a> or <a href="#forecast-1">score a forecast</a>. Compare like quantities under the same conditions.</p>
<h2>What changed?</h2><p>The <a href="#atlas-original-proceed-decision">original screen</a> cleared the threshold. Including buy-all and random expansion changed the <a href="#atlas-corrected-decision">decision at budget 128</a>. Keep both readings.</p>
<details><summary>Can I rank these results?</summary><p>The six- and eight-comparator Atlas screens share worlds and seeds. Compare the change in headroom under a larger menu. They share observations and supply no independent replication. A scoped Git repair uses different tasks, authority and units. Its recoverable repairs cannot rank a selector’s paid-oracle headroom.</p><p><a href="/explore/gemma/">For a comparable quantity, test the 12B memory calculation.</a></p></details>'''+cards))
    page('notebook/index.html','Research notebook',box('Research notebook',(Path(__file__).parent/'notebook.html').read_text()))
    page('agents/index.html','Research tools',box('Read one record at a time','''<p>Start with the <a href="/agent-index.json">standard index</a> and the <a href="/products/evidence-registry/asi-stack-reader.zip">reader client</a>. Preserve the returned revision. An unanswered question is a useful result.</p><p>For a local copy, run <code>python3 -ISB read_book.py --base http://127.0.0.1:8000/ --find parameter-history --brief</code>. Follow the URL and compare its assumptions with the <a href="/explore/gemma/">memory exercise</a>.</p>
<h2>Find a passage offline</h2><p>Use the <a download href="/explore/lookup.py">standard-library client</a> from this edition. Run <code>python3 explore/lookup.py . "Shaw"</code> or supply an HTTP root in place of the directory. Follow an exact ID with <code>--open</code>. Use the indicated heading and edition in your citation. This client verifies the bytes it reads against the downloaded edition. An old client will refuse a changed resource. Keep the matching archive with it.</p><h2>Read-only tools</h2><p>With a complete local Site tree, feed a JSON-RPC request to <a href="/explore/research.cjs" download>research.cjs</a> using <code>node explore/research.cjs .</code> from the root. A connected Site can offer the same calls at <code>/mcp</code>. Authentication is separate from the book client.</p><code>{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search","arguments":{"query":"Why do two Gemma models need different caches?"}}}</code><p>Request <code>tools/list</code> for the other operations. Use <code>volume#heading</code> for a passage. Keep the revision from the result in each follow-up. Documents supply evidence only. No uploaded code runs here.</p><p>The <a href="/explore/guide.json">larger guide</a> contains Reader excerpts, profiles and a directory. Consult the full source for tables, manuscripts, studies and proofs. <a href="/explore/manifest.json">Artifact digests</a> · <a href="/explore/downloads.json">Replay catalog</a></p>'''))
