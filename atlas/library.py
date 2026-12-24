"""Registered sources, assigned chapters and hosted manuscripts are different sets."""
from pathlib import Path
from urllib.parse import quote
import json, re, collections, html
from html import escape as e
from addresses import shard
from collections_site import REG, link, box, load

ROOT=Path(__file__).resolve().parents[1]
SHAW='ext_shaw_transformer_mdl_2026'

# Reader access observed for this edition. Keep the recorded origins intact in
# the research inventory. Recheck access before linking a replacement original.
RESTRICTED = frozenset({
    'coilmoecot', 'moecot', 'moecot_md', 'orcp_moecot', 'road_to_agi',
    'talos_md', 'coherence_exchange', 'vcm_editable',
})
MISSING = 'field_of_god_ai_constitution'
# Link-shared documents and conversations can change audience or content.
SHARED = frozenset({
    'attd', 'temporal_coil_research', 'capability_ratchet_whitepaper',
    'corben_chatgpt_kiss_irreducible_intelligence_2026', 'corben_chatgpt_onecell_theseus_2026',
})
FALLBACKS = RESTRICTED | SHARED | {MISSING}


def note_url(identifier, book):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', identifier) or not re.fullmatch('[0-9a-f]{40}', book):
        raise ValueError('Invalid source note destination')
    path = f'sources/source_notes/{identifier}.md'
    if not (ROOT/path).is_file():
        raise ValueError('Missing source note for '+identifier)
    return '/explore/notes/#'+identifier


def source_note(identifier, book):
    return link(note_url(identifier, book), 'Read the book’s source note')


def appendix_sources(path, doc, book):
    if path not in ('appendices/A_source_matrix.html', 'appendices/G_corben_source_corpus.html'):
        return doc
    inventory = {r['id']: r for r in load(ROOT/'sources/source_inventory.json')}
    for identifier in sorted(FALLBACKS):
        original = link(inventory[identifier]['url'], 'source')
        if doc.count(original) != 1:
            raise ValueError('Recheck source access for '+identifier)
        label = 'Original link unavailable' if identifier == MISSING else 'Original has limited access'
        if identifier in SHARED:
            label = 'Shared document or conversation'
        doc = doc.replace(original, label+'. '+source_note(identifier, book))
    return doc


def build(src,out,page,save,book,by,papers):
    bib=src/REG/'bibliographies'
    catalog={r['source_id']:r for r in load(ROOT/'papers/paper_library.json')['records']}
    inventory=load(ROOT/'sources/source_inventory.json')
    chapters={c['id']:c for p in load(ROOT/'book_structure.json')['parts'] for c in p['chapters']}
    external={r['id']:r for r in load(bib/'external.json')}
    assert set(catalog)=={f.stem for f in (src/'papers').glob('*.html') if f.stem!='index'}
    assert set(external)=={r['id'] for r in inventory if r['priority']=='external_literature'}
    terms=load(ROOT/'atlas/source-terms.json')
    sections={v['path']:{s['anchor']:s['file'] for s in v['sections']} for v in load(src/'agent/sections.json')['volumes']}
    assignments=collections.defaultdict(list)
    for k,c in chapters.items():
        assert set(c['source_ids'])=={x['source_id'] for x in c['claim_source_mappings']}
        for m in c['claim_source_mappings']:
            i=m['source_id']
            entry=next(r for chapter,r in by[i] if chapter==k)
            refs=re.findall(r'/chapters/'+re.escape(k)+r'[.]html#([\w.-]+)',entry.get('note',''))
            path='/chapters/'+k+'.html'
            locators=[x for x in m['passage_refs'] if x.startswith('https://arxiv.org/')]
            uses=list(dict.fromkeys(path+'#'+a.rstrip('.') for a in refs if not a.startswith('manifest-source-assignment')))
            u=dict(chapter=k,title=c['title'],url=uses[0] if uses else path,passages=uses,locators=locators,
                   bibliography='/'+REG+'bibliographies/'+k+'.html',evidence_effect='none')
            packets=[]
            for url in uses:
                label=url.split('#')[1]
                file=sections.get(path[1:],{}).get(label)
                if not file:continue
                packet=load(src/file)
                assert packet['url'].endswith(url)
                packets.append('/'+file)
                for locator in tuple(locators):
                    prefix=locator.partition('#')[0]
                    for target in re.findall(re.escape(prefix)+r'#page=\d+',json.dumps(packet['links'])):
                        locators.append(target)
            reading=m.get('external_reading') or m.get('author_reading') or {}
            u.update(schema='source-use/1',claim=m['mapped_support'],limit=m['limits'],
                     scope='Section assignment' if packets else 'Chapter only. No section packet assigned.',
                     packets=packets,packet=packets[0] if packets else None,locators=sorted(set(locators)),
                     result=reading.get('finding') or 'No separate finding recorded in this assignment.',
                     proposal=m['passage_review_note'] if i==SHAW else None,
                     provenance='book_structure.json · '+k+' · claim_source_mappings · '+i)
            assignments[i].append(u)
    records=[];chunks=collections.defaultdict(dict)
    for n,x in enumerate(sorted(inventory,key=lambda a:a['title'].casefold())):
        i=x['id'];b=external.get(i,{})
        paper=catalog.get(i,{})
        authors=[author.get('literal') or ' '.join(filter(None,[author.get('given'),author.get('family')])) for author in b.get('author',[])]
        year=str(b.get('issued',{}).get('date-parts',[[str(x.get('published',''))[:4]]])[0][0])
        credit=', '.join(authors) or (paper.get('author_credit','Corben Sorenson') if paper else x.get('citation_label','Unspecified'))
        status='External reference' if b else ('Hosted manuscript' if paper else 'Registered reference')
        path='/explore/library/list-%02d.html#source-'%(1+n//24)+i
        title=x['title'];arxiv=x.get('arxiv_id','');doi=x.get('doi','')
        aliases=[i,'source:'+i,title,doi,arxiv,x.get('citation_label','')]
        aliases+=terms.get(i,[])
        for author,name in zip(b.get('author',[]),authors):
            family=author.get('family','')
            aliases.extend([name,family])
            if family:
                aliases.extend([family+' et al.',family+', '+author.get('given',''),''.join(w[0]+'. ' for w in author.get('given','').split())+family])
        if doi:aliases.extend(['https://doi.org/'+doi,'doi:'+doi])
        if arxiv:aliases.extend(['arXiv:'+arxiv,'https://arxiv.org/abs/'+arxiv,'https://arxiv.org/pdf/'+arxiv+'.pdf'])
        versions=sorted({v for u in assignments[i] for l in u['locators'] for v in re.findall(re.escape(arxiv)+r'(v[0-9]+)',l) if arxiv})
        aliases.extend(arxiv+v for v in versions)
        kind=paper.get('document_class') or b.get('type') or x.get('source_type') or 'reference'
        hosted='/papers/'+i+'.html' if paper else ''
        original=b.get('URL','')
        if original and not original.startswith(('https://','http://')):original=''
        uses=assignments[i]
        reason=''
        if paper and not uses:
            assert paper.get('series_id') and i.startswith('governed_intelligence_')
            reason='Derived synthesis of the book. The proposed chapter targets are not bibliography assignments. This manuscript supplies no independent confirmation.'
        version=('Manuscript in edition '+book[:9] if hosted else ('arXiv '+', '.join(versions) if versions else 'Check the cited record'))
        if not re.fullmatch(r'[0-9]{4}',year):year='Year unavailable'
        r=dict(id=i,title=title,versions=versions,aliases=sorted(set(a for a in aliases if a)),kind=kind,year=year,credit=credit,arxiv=arxiv,doi=doi,
               status=status,version=version,path=path,hosted=hosted,original=original,uses=uses,unmapped=reason,
               reuse='Attribution retained. No additional redistribution rights inferred.')
        records.append(r);chunks[shard(i)][i]=r
    save(out/'sources.json',dict(book=book,records=records))
    for k,v in chunks.items():save(out/'sources'/(k+'.json'),dict(book=book,entries=v))
    parts=load(ROOT/'book_structure.json')['parts']
    families={c['id']:p['title'] for p in parts for c in p['chapters']}
    owners={o['chapter_id']:o for u in load(src/'reader/conclusion-claim-crosswalk.json')['units'] for o in u['owners']}
    nav=[];search=[]
    for j in range(0,len(records),24):
        subset=records[j:j+24];file=subset[0]['path'].split('#')[0]
        label=f'{j+1}–{j+len(subset)} · '+subset[0]['title'][:20]+' …'
        nav.append(link(file,label));items=''
        for r in subset:
            i=r['id']
            topics=sorted({families[u['chapter']] for u in r['uses']})
            states=sorted({owners[u['chapter']]['support_state'] for u in r['uses']})
            tasks=['Read manuscript'] if r['hosted'] else []
            if any(u['passages'] for u in r['uses']):tasks.append('Trace a passage')
            if r['original'] or r['doi'] or r['arxiv']:tasks.append('Check original')
            search.append([r['title'],r['path'],r['kind'],r['credit'],r['year'],r['status'],[u['chapter'] for u in r['uses']],' '.join(r['aliases']+[u['url'] for u in r['uses']]),bool(r['hosted']),topics,states,tasks])
            cite=' · '.join(filter(None,[r['credit'],r['title'],r['year'],r['version'],r['original'] or r['doi'] or r['arxiv'] or r['hosted'],i,book]))
            actions=[f'<a download="{e(i)}.txt" href="data:text/plain;charset=utf-8,{quote(cite,safe="")}">Download citation</a>']
            if r['hosted']:actions.append(link(r['hosted'],'Read manuscript'))
            if r['original']:actions.append(link(r['original'],'External record'))
            if r['doi']:actions.append(link('https://doi.org/'+r['doi'],'DOI '+r['doi']))
            if r['arxiv']:actions.append(link('https://arxiv.org/abs/'+r['arxiv'],'arXiv '+r['arxiv']))
            target='external' if i in external else r['uses'][0]['chapter'] if r['uses'] else None
            if target:
                actions.append(link('/'+REG+'bibliographies/'+target+'.bib','Download bibliography'))
            detail=''
            if i==SHAW:
                raw=(bib/'external.bib').read_text()
                citation=re.search(r'^@\w+\{'+i+r',.*?^\}',raw,re.M|re.S)[0]
                detail=f'<p>Reported measurements from the paper. The compiled start supplies a rule. Existence, discovery and the cost of sending a program are separate questions. The fourth condition is proposed and unobserved here.</p><details><summary>Copy BibTeX</summary><pre>{e(citation)}</pre><button class="btn" data-copy>Copy entry</button><span role="status"></span></details>'
            if not (r['original'] or r['doi'] or r['arxiv'] or r['hosted']):
                detail+=f'<p>{source_note(i,book)} for context and limits. This record summarizes the source. It does not include the primary document.</p>'
            uses=''
            for u in r['uses']:
                refs=' · '.join(link(url,'PDF page '+url.split('=')[-1]) for url in u['locators'] if '#page=' in url)
                for pos,url in enumerate(u['passages'][1:],2):
                    refs+=' · '+link(url,f'Passage {pos}')
                lead='Passage' if u['passages'] else 'Chapter'
                note=''.join(f'<p><strong>{name}</strong> · {e(u[key])}</p>' for key,name in [('claim','Interpretation'),('result','Reported finding'),('limit','Limit'),('proposal','Try next')] if u.get(key))
                uses+=f'<li>{e(u["scope"])} · {lead} · {link(u["url"],u["title"])} · {link(u["bibliography"],"Bibliography")} {refs}{note}</li>'
            items+=f'''<article id="source-{i}"><small>{e(r['status'])} · {e(r['kind'])} · {e(r['year'] or 'Year unavailable')}</small>
<h2>{e(r['title'])}</h2><p>{e(r['credit'])} · {e(r['version'])}</p><p>{' · '.join(actions)}</p>{detail}
<p>{e(r['reuse'])}</p><p>{e(r['unmapped'])}</p><ol>{uses}</ol><p>{link(r['path'],'Permanent record')} · <a href="/explore/notebook/?id=source:{i}">Save source</a> · <a href="/explore/library/">Return to sources</a></p></article>'''
        page(file.removeprefix('/explore/'),'Source register',box('Source register',link('/explore/library/','Find another source')+items+'<script defer src="/explore/library.js"></script>'))
    searches=json.dumps(search,ensure_ascii=False).replace('<','\\u003c')
    counts=collections.Counter(r['kind'] for r in records)
    def label(k,v):
        if k!='kind':return v
        return {'author_architecture_composite':'Architecture overview by the author'}.get(v,v.replace('_',' ').capitalize())
    filters=''
    for k,options in [('kind',{r['kind'] for r in records}),('year',{r['year'] for r in records}),('status',{r['status'] for r in records}),('chapter',set(chapters))]:
        def choices(values):
            return ''.join(f'<option value="{e(v)}">{e(label(k,v))}</option>' for v in sorted(values) if v)
        rare={v for v in options if k=='kind' and counts[v]<4}
        opts=choices(options-rare)
        if rare:opts+='<optgroup label="Less common sources">'+choices(rare)+'</optgroup>'
        filters+=f'<label>{k.title()} <select name="{k}"><option value="">All</option>'+opts+'</select></label>'
    for name,title,j in [('family','Book part',9),('support','Associated chapter claim',10),('task','Task',11)]:
        options=sorted({a for row in search for a in row[j]})
        filters+=f'<label>{title} <select name="{name}"><option value="">All</option>'+''.join(f'<option>{e(v)}</option>' for v in options)+'</select></label>'
    page('library/index.html','Sources in context',box('Sources in context',f'''<p>{len(records)} registered sources · {len(external)} external references · {len(catalog)} hosted manuscripts. <a href="/products/evidence-registry/bibliographies/">Browse the chapter bibliographies</a> or <a href="/papers/">open the paper library</a>. A chapter use records where to read. Check the claim separately.</p>
<p>Chapter support describes the associated claim. A source assignment alone grants no support.</p>
<form id="sources" hidden><label>Title, phrase or identifier <input name="words" type="search" class="field"></label><label>Author or credit <input name="credit" type="search"></label><div class="row">{filters}<label><input type="checkbox" name="hosted"> Available here</label><button type="reset" class="btn">Reset</button><button type="submit" class="btn">Show matches</button></div>
<a id="share-filters" href="/explore/library/">Share these filters</a> · Includes the words and author you enter. Keep private queries off shared links.</form>
<p id="found" role="status"></p><ol id="matches"></ol><script id="register" type="application/json">{searches}</script><script defer src="/explore/library.js"></script>
<h2>Browse by title</h2><p>Each list contains up to 24 entries. <a href="/explore/sources.json">Download the register</a>.</p><div class="row">{' · '.join(nav)}</div>
<h2>Hosted papers and their uses</h2><p>Pin a paper while reading. When credits or dates are missing, consult the title page.</p><div id="hosted">{papers}</div>'''))
