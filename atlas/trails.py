"""Compile task readings from edition packets, keeping the originating section address."""
import collections
from html import escape as esc, unescape
from pathlib import Path
import re
import lexicon
from addresses import pack_evidence

HERE = Path(__file__).parent
LIMIT = 'A guided reading. The separate practice files exercise a related mechanism. Their checks cannot establish transfer to your setting.'

def receiver_comparison(src):
    """Keep each denominator beside the observation that changed."""
    quickstart='reader/quickstart.html'
    blocks=lexicon.Quickstart((src/quickstart).read_text()).blocks
    steps=[
        ('fresh-effect-comparison','Read the journal',
         'In 16 authored cases per workflow, the ordinary route closed 12 and held four. A receiver journal let the second route close all 16. Lost acknowledgments or delayed commits accounted for the four holds at receivers without deduplication.',
         ('12 16','lost acknowledgments or delayed commits','journal')),
        ('crossed-receiver-comparison','Give both sides a status check',
         'In a separate simulation, the first status lookup supported 128 closures in 160 cases. The extra read raised that to 144 only because it sometimes supplied a fresh observation when status was stale or missing. A new response timestamp can still describe old state. Where commitment remains uncertain and the receiver cannot deduplicate a retry, hold.',
         ('128/160 144/160','stale','deduplicate')),
        ('matched-receiver-access','Equalize access',
         'In 288 paired local cases the primary lookup alone verified 48 closures. Giving the caller or the gateway the second projection produced 80 in either placement. The gateway cut caller requests from 480 to 288 while the status payload rose from 75,960 to 130,128 bytes. These local comparisons leave production rates and operator time open.',
         ('48 closures','verify 80','480 to 288','75,960 to 130,128')),
    ]
    result=[]
    for anchor,label,text,checks in steps:
        if not all(check in ' '.join(blocks[anchor]) for check in checks):
            raise ValueError('Recheck the comparison against '+anchor)
        result.append(dict(label=label,text=text,url='/'+quickstart+'#'+anchor))
    return result


def examples(glossary, alternatives, sections):
    """Associate competing actions with real passages, independently of ranking."""
    uses=collections.defaultdict(dict)
    for line in (HERE/'examples.psv').read_text().splitlines()[1:]:
        key,action,words=line.split('|')
        [(v,s)]=sections[key]
        url='/'+v['path']+'#'+s['anchor']
        for word in words.split():
            if not re.fullmatch('[a-z]+',word) or key in uses[word]:
                raise ValueError('Invalid sense binding '+word+' '+key)
            uses[word][key]=[key,action[0].upper()+action[1:],url,'Passage',v['title'],'passage']
    for word,actions in uses.items():
        if len(actions)<2 and word not in glossary:
            continue
        rows=list(actions.values())
        labels=[r[1][0].lower()+r[1][1:] for r in rows[:3]]
        if len(labels)>1:
            prompt='Do you want to '+', '.join(labels[:-1])+' or '+labels[-1]+'?'
        else:
            prompt='For example, do you want to '+labels[0]+'?'
        glossary[word]=' '.join(filter(None,[glossary.get(word),prompt]))
        alternatives[word]=rows+alternatives.get(word,[])


def decision_links(glossary, alternatives, sections):
    """Keep contrastive questions independent of example order and ranking weights."""
    assigned=set()
    for line in (HERE/'decisions.psv').read_text().splitlines()[1:]:
        terms,prompt,targets=line.split('|')
        links={}
        for key in targets.split():
            [(v,s)]=sections[key]
            url='/'+v['path']+'#'+s['anchor']
            links[url]=[key,s['heading'],url,'Passage',v['title'],'passage']
        if len(links)<2 or len(links)!=len(targets.split()) or not prompt.endswith('?'):
            raise ValueError('Incomplete choice for '+terms)
        for term in terms.split():
            if term not in glossary or term in assigned:
                raise ValueError('Invalid decision term '+term)
            assigned.add(term)
            glossary[term]=prompt
            # Preserve both existing leads. Give each extra action a visible
            # destination even if the original list fills the results page.
            old=alternatives[term]
            by_url={r[2]:r for r in old}
            rows=[by_url.get(url,row) for url,row in links.items()]
            alternatives[term]=list({r[2]:r for r in old[:2]+rows+old[2:]}.values())


def reader_choices(policy, alternatives, sections, filename='reader-choices.psv'):
    """Compile a pair of possible actions with the evidence for each.

    The normal action resolver still requires two cues and declines ties.
    Keep only the cue words in the initial index. The two labels and their
    section links travel together in the existing glossary shards.
    """
    glossary=policy['clarify']
    for line in (HERE/filename).read_text().splitlines()[1:]:
        term,objects,actions,left,first,right,second,*modifiers=line.split('|')
        if len(modifiers) != int(filename=='reader-contrasts.psv'):
            raise ValueError('Invalid columns for '+term)
        if modifiers and modifiers[0]:
            policy['ambiguity'].setdefault('qualifiers',{})[term]=modifiers[0]
        if term in glossary or not term.strip() or first==second or not left or not right or left==right:
            raise ValueError('Invalid reader choice '+term)
        rows=[]
        for source in (first,second):
            [(v,s)]=sections[source]
            url='/'+v['path']+'#'+s['anchor']
            rows.append([source,s['heading'],url,'Passage',v['title'],'passage'])
        glossary[term]='Do you need to '+left+' or '+right+'?'
        alternatives[term]=rows
        policy['ambiguity']['actions'].append([term,objects,actions])


def article_body(page):
    """Exclude the explorer's data export and code after the closing article."""
    articles=re.findall(r'<article\b[^>]*>(.*?)</article>',page,re.S|re.I)
    if len(articles)!=1:
        raise ValueError('Review architecture article boundaries')
    return re.sub(r'<(script|style)\b[^>]*>.*?</\1>',' ',articles[0],flags=re.S|re.I)


def install(src,out,volumes,book,page,read,save):
    index=read(out/'seek.json')
    sections=collections.defaultdict(list)
    for volume in volumes:
        for s in volume['sections']:
            for k in (s['anchor'],volume['id']+'#'+s['anchor']):
                sections[k].append((volume,s))
    kits={Path(r['path']).stem:r for r in read(out/'downloads.json')['records'] if r['path'].endswith('.zip')}
    routes=[]
    links=[]
    unique=lambda text:sorted(set(map(lexicon.stem,text.lower().split())))
    comparison=receiver_comparison(src)
    for line in (HERE/'routes.psv').read_text().splitlines()[1:]:
        slug,title,decision,core,support,keys,kit=line.split('|')
        ident='guide:'+slug
        url='/explore/guides/'+slug+'/'
        row=[ident,title,url,'Guide',decision,'passage']
        routes.append([unique(core),unique(support),row])
        links.append(f'<li><a href="{url}">{esc(title)}</a></li>')
        sources=[]
        parts=[]
        launches={
            'start':('decisions','booking','Try the booking rule'),
            'takeover':('decisions','review','Run a withdrawal drill'),
            'effects':('decisions','reply','Inspect the missing reply'),
            'continuity':('dispatch','','Run the last shift'),
            'incident':('dispatch','','Try the dispatch decision'),
            'remedy':('dispatch','','Test the last ride'),
            'booking':('decisions','booking','Try the renumbering test'),
            'access':('decisions','booking','Try the separate train renumbering exercise'),
        }
        launch=''
        if slug in launches:
            file,anchor,label=launches[slug]
            target='/experiments/intelligence_development/'+file+'.html'+('#'+anchor if anchor else '')
            launch=f'<p><a class="btn" href="{target}">{label}</a> in this browser</p>'

        notes=comparison if slug in ('receiver','effects') else []
        comparison_link=(' · <a href="#receiver-comparisons">Compare the three receiver tests</a>'
                         if notes else '')
        for n,key in enumerate(keys.split(),1):
            [(v,s)]=sections[key]
            packet=read(src/s['file'])
            heading=esc(s['heading'])
            owner='/'+v['path']
            path=owner+'#'+s['anchor']
            sid=v['id']+'#'+s['anchor']
            sources.append(dict(id=sid,locator=f'{url}#reading-{n}',heading=s['heading'],url=path,packet='/'+s['file'],owner=v['title']))
            body=''.join('<p>'+esc(p)+'</p>' for p in packet['text'].split('\n\n')[1:] if p.strip())
            parts.append(f'<details id="reading-{n}" class="reading"><summary>{n}. {heading}</summary>'
                         f'<p><a href="{esc(path)}">Original section, tables and notes</a> in '
                         f'<a href="{esc(owner)}">{esc(v["title"])}</a>{comparison_link}</p>{body}</details>')
        worked=''
        if notes:
            items=''.join(f'<li><a href="{item["url"]}">{esc(item["label"])}</a><p>{esc(item["text"])}</p></li>' for item in notes)
            worked=f'<section id="receiver-comparisons"><h2>Does the second check need its own service?</h2><p>Change one assumption at a time. The three experiments use different case sets.</p><ol>{items}</ol></section>'
        k=kits[kit]
        save(out/'guides'/(slug+'.json'),dict(book=book,id=ident,title=title,decision=decision,
            sources=sources,practice=k,limit=LIMIT,comparisons=notes))
        page('guides/'+slug+'/index.html',esc(title),f"""<article class="wrap page story">
<p><a href="/explore/guides/">Research guides</a> / Guided reading</p>
<h1>{esc(title)}</h1><p>{esc(decision)}</p>
{launch}{worked}<h2>Compare the passages</h2>
<p>Each heading opens the passage here. A search may open the closest passage for you. Use the original for equations, diagrams and table layout.</p>
{''.join(parts)}
<h2>Try a related exercise</h2><p>{LIMIT}</p>
<p><a href="/{esc(k['path'])}">Download {esc(kit)} (ZIP)</a> · <a href="{esc(k['route'])}">Instructions</a></p>
<p>After extraction, check the files with <code>{esc(k['check'])}</code>.</p>
<p>ZIP SHA-256 <code>{k['sha256']}</code></p>
<p><a href="/explore/guides/{slug}.json">Section IDs and exercise record</a> · <a href="/explore/search/">Ask another question</a></p></article>""")
    page('guides/index.html','Research guides','<article class="wrap page story"><h1>Research guides</h1>'
        '<p>Choose a decision, compare the original passages and try a related exercise.</p><ol>'+''.join(links)+'</ol></article>')
    # The standalone architecture essay lives outside the chapter packet index.
    essay=article_body((src/'architecture/index.html').read_text())
    headings={key:unescape(re.sub('<[^>]+>','',title)).strip() for key,title in
              re.findall(r'<h[234] id="([^"]+)"[^>]*>(.*?)</h[234]>',essay,re.S)}
    index['architecture']=[]
    for line in (HERE/'architecture.psv').read_text().splitlines()[1:]:
        key,primary,context=line.split('|')
        row=['architecture:'+key,headings[key],'/architecture/index.html#'+key,'Essay','Check the design assumptions.','passage']
        index['architecture'].append([unique(primary),unique(context),row])
    extra=list(lexicon.supplement(src,out,book,read))
    for _,_,row in index['architecture']:
        anchor=row[2].split('#')[1]
        block=essay.split('id="'+anchor+'"',1)[1]
        prose=re.split(r'<h[234] ',block,1)[0]
        # This essay already supplies named branches outside Quarto sections.
        notes=[(unescape(re.sub('<[^>]*>','',caption)).strip(),fragment)
               for fragment,caption in re.findall(
                   r'<details class="branches" id="([a-z0-9-]+)"><summary>(.*?)</summary>',prose,re.S)]
        if notes:row.extend([row[0],notes])
        extra.append((row,unescape(re.sub('<[^>]*>',' ',prose)),row[1]))
    index['activitiesIndex']=[r for r,_,_ in extra if r[3]=='Activity']
    # File cards are addressed directly, and offered for file-oriented
    # requests only. Archive names alone are poor evidence of conceptual scope.
    kit_rows=read(out/'downloads.json')['records']
    # Resolve cue addresses once. Use small ordinals on the wire and load the
    # same landing as lexical matches. Do not duplicate titles in the shell.
    keys={}
    for v in volumes:
        for s in v['sections']:
            key=v['id']+'#'+s['anchor']
            keys[key]=len(keys)
    for r,_,_ in extra:keys[r[0]]=len(keys)
    for name,ordinal in list(keys.items()):keys.setdefault(name.split('#')[-1],ordinal)
    subjects=[]
    for file in ('topics.psv','cues.psv'):
        for line in (HERE/file).read_text().splitlines()[1:]:
            key,a,b=line.split('|')
            subjects.append([' '.join(unique(a)),' '.join(unique(b)),keys[key]])
    actions=[]
    for line in (HERE/'actions.psv').read_text().splitlines()[1:]:
        key,topic,action=line.split('|')
        actions.append([' '.join(unique(topic)),' '.join(unique(action)),keys[key]])
    # Invert cues into the same buckets as passage postings. Tags record
    # which half of each two-part query feature is present.
    features=collections.defaultdict(list)
    index['subjects']=[]
    # Pair a subject with an operation or distinction. These only nominate
    # an alternative to a text match. Never create a new destination.
    contrasts=[]
    destinations={r[0] for _,_,r in routes+index['architecture']}
    destinations.update(r[0] for r in index['activitiesIndex'])
    for line in (HERE/'contrasts.psv').read_text().splitlines()[1:]:
        key,topic,operation=line.split('|')
        if key not in destinations:raise ValueError('Unknown comparison '+key)
        contrasts.append((' '.join(unique(topic)),' '.join(unique(operation)),key))
    index['contrasts']=len(subjects)+len(actions)
    for j,(a,b,target) in enumerate(subjects+actions+contrasts):
        left,right=set(a.split()),set(b.split())
        index['subjects'].append([target,len(left)+len(right)])
        for word in sorted(left|right):
            features[word].append(4*j+int(word in left)+2*int(word in right))
    index['actions']=len(subjects)
    skip=set(map(lexicon.stem,lexicon.STOP))
    index['functionWords']={t:features.pop(t) for t in list(features) if len(t)<=2 or t in skip}
    prior=read(HERE/'domains.json')
    weights=prior.pop('weights')
    # Use the same word shards as the lexical index. Short and stop words
    # never issue their own requests and stay in the small shared table.
    prior['common']={t:weights.pop(t) for t in list(weights) if len(t)<=2 or t in skip}
    index['termBuckets']=lexicon.GROUPS
    index['landingBuckets']=lexicon.LANDINGS
    index['shortStop']=sorted(lexicon.SHORT_STOP)
    # Give each source the same vocabulary used by its own catalogue entries.
    aliases=collections.defaultdict(list)
    for file in ('topics.psv','cues.psv','actions.psv','examples.psv','architecture.psv'):
        for line in (HERE/file).read_text().splitlines()[1:]:
            key,topic,action=line.split('|')
            if file=='architecture.psv':key='architecture:'+key
            aliases[keys[key]].extend((topic,action))
    index['modelFamilies']=lexicon.FAMILIES
    index['essays']={r[0]:keys[r[0]] for _,_,r in index['architecture']}
    worked,index['intents']['passageAsks']=lexicon.build(src,out,save,book,volumes,extra,kit_rows,features,weights,aliases)
    from disclosures import Disclosures
    worked.update('/reader/quickstart.html#'+k
                  for k in Disclosures((src/'reader/quickstart.html').read_text()).worked)
    # Shortcuts bypass the ordinary landing records. Only carry the IDs of
    # shortcuts whose own section has a verified second entry point.
    index['worked']={
        'shortcuts':sorted(r[0] for r in index['quick']+index['activitiesIndex'] if r[2] in worked),
        'comparison':{
            'essay':'architecture:can-the-same-diagram-use-a-different-cache',
            'storageTitle':'Why a tied projection can still require two cache arrays',
            'storage':[r'gemmas?',r'kv|cache|keys?|values?|arrays?',r'tie|tied|tying|reconstruct(?:s|ed|ion)?|shared projection|alias(?:ing)?'],
            'requires':[r'gemmas?',r'12 bs?',r'cache|kv|memory|keys|retention|eviction|mib|gib'],
            'exclude':r'plot|chart|slider|axis|graph|filter|catalog|catalogue|source|citations?|download|provenance',
            'row':['activity:gemma-retention','Compare the two 12B cache calculations',
                   '/explore/gemma/#calculation','Activity','BF16 payload with and without local eviction. Actual allocation requires a runtime trace.','passage']
        },
        'explain':r'why|how|what|when|which|who|does|did|do|would|will|can|could|should|is|are|answer|solution|explain|worked|calculate|compare|result|outcome|resend|retry|republish|resubmit|reissue|(?:send|submit|apply|issue|run)(?: [a-z]+){0,2} again',
        'practice':r'practice|practise|quiz|worksheet|exercise for|exercise to|(?:which|what) (?:[a-z]+ )?exercise|(?:do|run|edit|start|repeat|try) (?:a |an |the )?(?:[a-z]+ )?exercise|starter (?:code|file|kit)|command|try|attempt|by myself|on my own|no (?:answers?|solutions?|spoilers?)|without (?:the |an? )?(?:answers?|solutions?|spoilers?|help)|hint|download|where (?:can|do) i|find|locate'
    }

    offset=len(extra)+sum(len(v['sections']) for v in volumes)
    index['files']=[]
    for n,r in enumerate(kit_rows):
        labels=re.sub('[^a-z0-9]+',' ',r['path'].lower())
        if r['title']=='compare.py':labels+=' comparison utility'
        if r['title'].endswith('.zip'):labels+=' archive bundle'
        index['files'].append([offset+n,' '.join(unique(labels))])

    index['prior']=prior
    index['prior'].update(read(HERE/'companion.json'))
    # Clarification text is read only for the selected sense. Keep the key
    # directory local to the first request, and hash-pin each payload.
    # Only a request for missing evidence needs the detailed explanations.
    outcomes=read(HERE/'outcomes.json')
    joint=read(HERE/'joint-evidence.json')
    frame=read(HERE/'study-frame.json')
    for pattern in [frame[k] for k in ('pointer','signal','condition')]+[p for p,_ in frame['actions']]:
        if re.compile(pattern).match(''):raise ValueError('Empty frame selector')
    joint['replication']['frame']=frame
    plan=read(HERE/'measurement-plan.json')
    for group in ('rules','control'):
        for tests,action in plan[group]:
            if not action or not tests or any(re.compile(t).match('') for t in tests):
                raise ValueError('Incomplete measurement operation')
    joint['replication']['plan']=plan
    observation=read(HERE/'observation-scope.json')
    for kind,patterns,notice in observation['observations']:
        if not patterns or not notice or any(re.compile(p).match('') for p in patterns):
            raise ValueError('Incomplete observation scope')
    index['intents']['fieldActors']=observation.pop('human')
    save(out/'senses/evidence-observation.json',pack_evidence(dict(book=book,**observation)))
    designs=read(HERE/'evidence-designs.json')
    cohort=read(HERE/'cohort.json')
    for slot in ('events','conditions'):
        for key,pattern,notice in cohort[slot]:
            if not key or not notice or re.compile(pattern).match(''):
                raise ValueError('Incomplete cohort measurement')
    designs['participant']['cohort']=cohort
    # A passenger or operator can be mentioned in a service-rate question.
    # Resolve units within an already established evidence boundary.
    operating=read(HERE/'operating-measures.json')
    for pattern in (operating['ask'],operating['observed'],operating['exclude']):
        if re.compile(pattern).match(''):raise ValueError('Empty measurement selector')
    for tests,notice in operating['measures']:
        if len(tests)<2 or any(re.compile(t).match('') for t in tests) or not notice.startswith('No '):
            raise ValueError('Incomplete operating measurement')
    for kind in ('participant','runtime'):
        designs[kind]['operating']=operating
    for slot in ('observables','conditions','comparisons'):
        for tests,action in joint['replication'][slot]:
            if not tests or not action or any(re.compile(p).match('') for p in tests):
                raise ValueError('Incomplete repeat-study requirement')
    re.compile(joint['replication']['contrast'])
    for design in designs.values():
        for slot in ('outcomes','conditions','paired','contrasts','measures','qualifiers'):
            for tests,action in design.get(slot,()):
                if not tests or not action or any(re.compile(t).match('') for t in tests):
                    raise ValueError('Incomplete evidence requirement')
    related=read(HERE/'related.json')
    # Subjects and outcomes select a boundary. Fetch the explanation only
    # for the selected class, keeping the other notices out of ordinary search.
    policy=index['intents']
    records=read(HERE/'observation-records.json')
    policy['recordTrigger']=records.pop('trigger')
    for context,tests,notice in records['records']:
        patterns=[policy['recordTrigger'],records['ask'],records['exclude'],*records['contexts'][context],*tests]
        if not tests or not notice.startswith('No ') or any(re.compile(p).match('') for p in patterns):
            raise ValueError('Incomplete observation record')
    save(out/'senses/evidence-records.json',pack_evidence(dict(book=book,**records)))
    policy['roles']=read(HERE/'measurement.json')
    policy['boundary']=lexicon.measurement_weights(read(HERE/'measurement-weights.json'))
    language=collections.defaultdict(list)
    for rule in policy['limits']:
        group=language[rule[0]]
        group.append(rule[3])
        rule[3]=len(group)-1
    explanations=policy.pop('details')
    explanations['methods']=[]
    outcomes['methods']=[]
    for label,details in explanations.items():
        # Related material may establish a different quantity. Bind each
        # suggestion to a unique source, separate from the missing outcome.
        links=[]
        for subject,metric,key in related[label]:
            [(v,s)]=sections[key]
            links.append([subject,metric,[v['id']+'#'+s['anchor'],s['heading'],
                          '/'+v['path']+'#'+s['anchor'],'Passage',v['title'],'passage']])
        save(out/'senses'/f'evidence-{label}.json',
             pack_evidence(dict(book=book,details=details,outcomes=outcomes[label],related=links,reasons=language[label],
                  **({'design':designs[label]} if label in designs else {}),
                  **({'joint':joint[label]} if label in joint else {}))))
    # Bind each unsupported extrapolation to the passage describing the
    # narrower observation. Keep the full explanations off ordinary requests.
    bounds=[]
    policy['studyBounds']=[]
    for key,conditions,notice in read(HERE/'study-bounds.json'):
        [(volume,section)]=sections[key]
        if len(conditions)<2 or not notice.startswith('No ') or any(re.compile(c).match('') for c in conditions):
            raise ValueError('Invalid study boundary '+key)
        url='/'+volume['path']+'#'+section['anchor']
        row=[key,section['heading'],url,'Passage',volume['title'],'passage']
        policy['studyBounds'].append(conditions)
        bounds.append([row,notice])
    save(out/'senses/studies.json',dict(book=book,entries=bounds))
    glossary=index['intents']['clarify']
    # The notebook, library and agent instructions are tools, not book
    # passages. Allow direct follow-up without adding a synthetic document.
    for key,title,hint in [
        ('notebook','Back up or recover research notes','Local to this browser. Export a copy before changing devices.'),
        ('library','Browse the manuscript and source catalogue','Check the record and the limits of the cited work.'),
        ('agents','Find a book record with an agent','Inspect the source before using a search result as evidence.'),
    ]:
        index['activitiesIndex'].append(['activity:'+key,title,'/explore/'+key+'/', 'Activity',hint,'passage'])
    directory={r[0]:r for r in index['quick']+index['activitiesIndex']+[r for _,_,r in routes]}
    alternatives={}
    for line in (HERE/'meanings.psv').read_text().splitlines()[1:]:
        words,names=line.split('|')
        choices=[directory[k] for k in names.split()]
        if len({r[2] for r in choices})!=len(choices) or len(choices)<2:
            raise ValueError('Distinct alternatives required for '+words)
        for word in ([words] if words in glossary else words.split()):
            if word in alternatives or word not in glossary:
                raise ValueError('Unknown or duplicate sense '+word)
            alternatives[word]=choices
    examples(glossary,alternatives,sections)
    decision_links(glossary,alternatives,sections)
    reader_choices(policy,alternatives,sections)
    # Only complete contrasts use the more restrictive routing rule. Keep
    # the labels and both destinations in their ordinary sense shard.
    policy['ambiguity']['contrasts']=len(policy['ambiguity']['actions'])
    policy['ambiguity']['frame']=(
        'a an the is it am are should will would can could do does did what how which who when '
        'where why if as this these those that my our i you we they to of from in on at for '
        'be been by really just please already now again here there kind sort about '
        'need needs more most much any help with whether their themselves has have still '
        'after happens happen going actually want make know and tell me')
    reader_choices(policy,alternatives,sections,'reader-contrasts.psv')
    # Two signals are required. An overlapping word cannot do both jobs.
    for sense,objects,actions in policy['ambiguity']['actions']:
        a,b=set(objects.split()),set(actions.split())
        if sense not in glossary or not a or not b or a & b:
            raise ValueError('Invalid action distinction for '+sense)
    for word in glossary:
        urls=[r[2]for r in alternatives.get(word,[])]
        if len(urls)<2 or len(set(urls))!=len(urls):
            raise ValueError('Incomplete or repeated destinations for '+word)
    groups=256
    index['intents']['clarify']={word:j%groups for j,word in enumerate(sorted(glossary))}
    for group in range(groups):
        entries={k:[glossary[k],alternatives.get(k,[])] for k,v in index['intents']['clarify'].items() if v==group}
        save(out/'senses'/f'{group}.json',dict(book=book,entries=entries))
    index['members']=[[keys[s['id']] for s in read(out/'guides'/(row[0][6:]+'.json'))['sources']]
                      for _,_,row in routes]
    # Keep query terms in the guide directory as space-delimited lists.
    # Resolve short passage labels by URL, even when anchors repeat.
    index['guides']=routes
    for a in ('architecture','guides'):
        index[a]=[[' '.join(x),' '.join(y),r] for x,y,r in index[a]]
    urls={'/'+v['path']+'#'+s['anchor']:keys[v['id']+'#'+s['anchor']]
          for v in volumes for s in v['sections']}
    index['shortcuts']={r[0]:urls[r[2]] for r in index['quick'] if r[2] in urls}
    index['selection']=read(HERE/'selection.json')
    index['passageCount']=sum(len(v['sections']) for v in volumes)
    index['passageRank']=read(HERE/'passage-rank.json')
    index['namedReading']=(
        '^(?:(?:please|can you|could you|would you) )?(?:where (?:can i |do i |should i |could i )?(?:read|learn|find|look|see)(?: more)?(?: about| on| up)?'
        '|where (?:does|do) (?:the (?:book|authors?)|you) (?:cover|discuss|explain)'
        '|(?:i (?:want|need|would like) to )?(?:find|locate|open|explain|describe|look up|read about|tell me about|show me|point me to|help me (?:find|understand))'
        '|what (?:is|are)|what about)(?: (?:a |an |the )?(?:passage|section|discussion|introduction|explanation|summary|reading|'
        'limits?|limitations?|scope|caveats?|assumptions?) (?:of|on|to|for|about|behind))? (.+)$')
    save(out/'seek.json',index)
