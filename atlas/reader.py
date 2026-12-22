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
    panel=f'''<div class="atlas-reader" data-unit="{u['unit_id']}" data-source="{source}" data-reader="{u['human_reader_source_sha256']}" data-page="{p}">
<details><summary>{action}</summary><p>{e(u['central_question'])}</p>{lead}{entries}
<a href="/reader/conclusion-claim-crosswalk.json">Full source, proof and test crosswalk</a></details>
<div id="reading-tools"></div></div><script defer src="/explore/citations.js"></script><script defer src="/explore/store.js"></script><script defer src="/explore/reader.js"></script>'''
    doc=doc.replace('</header>\n\n', '</header>\n\n',1)
    marker=re.search(r'<header id="title-block-header".*?</header>',doc,re.S)
    if not marker: raise ValueError(p)
    doc=doc[:marker.end()]+panel+doc[marker.end():]
    if u['unit_id']=='unit-19' and here:
        doc=re.sub(r'(<section id="parameter-history-reader".*?</h2>)',r'\1<p><a data-hop href="/explore/gemma/">Try the 12B comparison</a></p>',doc,count=1,flags=re.S)
    return doc
