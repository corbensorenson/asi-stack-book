"""Supplement the installed Reader without re-rendering its prose."""
from functools import lru_cache
from html import escape as e
import json,re

@lru_cache(None)
def crosswalk(src):
    units=json.loads((src/'reader/conclusion-claim-crosswalk.json').read_bytes())['units']
    pairs={u['public_path']:u for u in units}
    for u in units:
        for owner in u['owners']: pairs[owner['live_technical_path']]=u
    return pairs

@lru_cache(None)
def navigation(src):
    """Use explicit book links first and equal, distinctive headings second."""
    volumes={v['path']:v for v in json.loads((src/'agent/sections.json').read_bytes())['volumes']}
    owners=crosswalk(src)
    result={p:dict(pairs={},sources={},choices=[]) for p in owners}
    for is_reader in [True,False]:
        order=[p for p in volumes if p in owners and p.startswith('reader/')==is_reader]
        for i,p in enumerate(order):
            for step,what in [(-1,'previous'),(1,'next')]:
                if 0<=i+step<len(order):
                    q=order[i+step]
                    result[p][what]=[q,volumes[q]['title']]
    sample=(src/next(p for p in result if p.startswith('reader/'))).read_text()
    explicit=re.search(r'const passages = new Map\((\[.*?\])\);',sample)
    def connect(a,b,why):
        p,anchor=a.split('#',1)
        q,target=b.split('#',1)
        if p not in result:return
        result[p]['pairs'].setdefault(anchor,[]).append([q+'#'+target,why])
    for a,b in json.loads(explicit[1]) if explicit else []:
        connect(a,b,'Linked technical example')
        connect(b,a,'Related Reader example')
    for p,u in owners.items():
        if p==u['public_path']:continue
        q=u['public_path']
        def choices(path):
            return {s['anchor']:s['heading'] for s in volumes[path]['sections']}
        a,b=choices(p),choices(q)
        for anchor in sorted(a.keys()&b.keys()):
            if len(anchor)<10 or anchor in {'failure-modes','chapter-status','core-claim','what-this-establishes','the-strongest-objection'}:continue
            def title(s):return re.sub(r'^[\d.]+\s*','',s).casefold()
            if title(a[anchor])!=title(b[anchor]):continue
            connect(p+'#'+anchor,q+'#'+anchor,'Same heading in the Reader')
            connect(q+'#'+anchor,p+'#'+anchor,'Same heading in the technical chapter')
        for origin,target,table in [(q,p,a),(p,q,b)]:
            anchor=next((k for k in ['core-claim','what-this-establishes','problem'] if k in table),next(iter(table)))
            result[origin]['choices'].append([target+'#'+anchor,volumes[target]['title']])
    return result


def augment(src,p,doc,revision):
    u=crosswalk(src).get(p)
    if not u: return doc
    here=p==u['public_path']
    entries=''
    for owner in u['owners']:
        if not here and owner['live_technical_path']!=p:continue
        entries+=f'''<p><a data-hop href="/{owner['live_technical_path']}">{e(owner['title'])}</a> · {e(owner['claim_label'])} · {e(owner['support_state'])} support<br>{e(owner['core_claim'])}<br>
<a data-hop href="/explore/evidence/#{owner['core_claim_id']}">Check this claim</a></p>'''
    action='Show the technical basis' if here else 'Reader and evidence'
    lead='' if here else f'<p><a data-hop href="/{u["public_path"]}">Owning Reader unit · {e(u["title"])}</a></p>'
    if here:
        entries='<p>These chapters contribute to the whole unit. A chapter link may cover more than this passage.</p>'+entries
    else:
        k=p.split('/')[-1][:-5]
        entries+=f'<p><a href="/explore/library/?chapter={k}">Chapter sources</a> · <a href="/products/evidence-registry/bibliographies/{k}.html">Citations and passage references</a></p>'
    source=u['human_reader_source_sha256'] if here else next(o['technical_source_sha256'] for o in u['owners'] if o['live_technical_path']==p)
    nav=navigation(src)[p]
    config=json.dumps(nav,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    steps=''.join(f'<a href="/{nav[k][0]}">{label} · {e(nav[k][1])}</a>' for k,label in [('previous','Previous'),('next','Next')] if k in nav)
    outline=''.join(f'<li><a href="#{k}">{e(re.sub("<[^>]+>","",v))}</a></li>' for k,v in
                     re.findall(r'<section id="([^"]+)"[^>]*>\s*<h2[^>]*>(.*?)</h2>',doc,re.S))
    doc=doc.replace('</main>',f'<nav aria-label="Continue reading" class="u-steps">{steps}</nav></main>',1)
    doc=doc.replace('AI / researcher','Technical book')
    panel=f'''<div class="atlas-reader" data-unit="{u['unit_id']}" data-source="{source}" data-reader="{u['human_reader_source_sha256']}" data-page="{p}">
<details><summary>{action}</summary><p>{e(u['central_question'])}</p>{lead}{entries}
<a href="/reader/conclusion-claim-crosswalk.json">Full source, proof and test crosswalk</a></details>
<details class="u-outline"><summary>Chapter outline</summary><ol>{outline}</ol></details>
<details><summary>Reading options</summary><div class="reading-options"></div>
<p><a href="/appendices/B_glossary.html">Glossary</a> · <a href="/#contents">Book contents</a></p></details>
<script type="application/json" id="u-depth">{config}</script>
<div id="reading-tools"><span data-release-error>Reading tools unavailable. Reload this page or continue reading below.</span></div></div><script defer src="/explore/citations.js"></script><script defer src="/explore/store.js"></script><script defer src="/explore/reader.js"></script>'''
    doc=doc.replace('</header>\n\n', '</header>\n\n',1)
    marker=re.search(r'<header id="title-block-header".*?</header>',doc,re.S)
    if not marker: raise ValueError(p)
    doc=doc[:marker.end()]+panel+doc[marker.end():]
    if u['unit_id']=='unit-19' and here:
        doc=re.sub(r'(<section id="parameter-history-reader".*?</h2>)',r'\1<p><a data-hop href="/explore/gemma/">Try the 12B comparison</a></p>',doc,count=1,flags=re.S)
    return doc
