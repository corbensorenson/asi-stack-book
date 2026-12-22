"""Bounded, offline BM25 index with heading weights and topic cues.

A posting has a two-digit section ordinal and a one-digit saturated weight.
Use a safe JSON alphabet so the local clients can decode without a library.
"""
import collections
import json
from html.parser import HTMLParser
import math
from pathlib import Path
import re
import unicodedata
from addresses import shard, pack_evidence

STOP=set("""able about above across actual actually after again all almost also always and another answer any anyone anything are around ask asked asking back before being best better between big book both build can case check come could did does doing don each either else end enough even example explain few find first for from full get give go goes going good got had half handle happen happens has have heard help here how idea into just keep know let like likely look make makes many matter may mean means might more most much must my need new next not now once one only other ought our out over part people question read really right run same say says second see seen several she should show shows some someone something start still such supposed take task tell text than that the their them then there these they thing think this those time try trying two until us use used very want was way went were what when where whether which while who whole why will with without work worth would wrong yet you your""".split())
DIGITS='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
GROUPS=4608
LANDINGS=1024

def stem(word):
    if len(word)<=4 or word.endswith('ss'):return word
    if word.endswith(('ies','ied')):return word[:-3]+'y'
    return re.sub(r'(?:ing|ed|s|e)$','',word.rstrip('s'))

def terms(text):
    return [stem(w) for w in re.findall(r'\d+(?:\.\d+)?|[^\W\d_]+',unicodedata.normalize('NFKD',text.lower())) if w not in STOP and (len(w)>2 or (len(w)==2 and w.isdigit()))]

def encode(n):
    return DIGITS[n//64]+DIGITS[n%64]

def triple(n):
    if not 0<=n<64**3:
        raise ValueError('Phrase index capacity exceeded')
    return DIGITS[n//4096]+encode(n%4096)


def neighbours(pairs,postings):
    """Exact directed pairs of adjacent content words, stored with the rarer one.

    The client already requests both term shards. There is no separate request
    for a phrase, and no query or phrase text goes to a server. The second term
    is an ordinal in the frozen vocabulary. The low bit stores direction.
    """
    vocab={w:i for i,w in enumerate(sorted(postings))}
    groups=collections.defaultdict(dict)
    for word,j in vocab.items():
        groups[shard(word,GROUPS)][word]=triple(j)
    for (first,second),docs in sorted(pairs.items()):
        if len(docs)>40 or first==second:continue
        a,b=first,second
        if len(postings[b])<len(postings[a]):a,b=b,a
        if len(postings[a])>450:continue
        record=triple(2*vocab[b]+int(a!=first))+DIGITS[len(docs)]+''.join(triple(k) for k in docs)
        groups[shard(a,GROUPS)][a]+=record
    return groups


def kit_row(item):
    return ['kit:'+item['anchor'][5:], item['title']+' · '+item['purpose'],
            '/explore/kits/index.html#'+item['anchor'], 'Kit',
            'Inspect the contents, verify the file and follow the experiment guide.', 'passage']


class Quickstart(HTMLParser):
    """Read rendered prose, omitting navigation, source code and child sections."""
    excluded = ('script','style','pre','nav')

    def __init__(self,source):
        super().__init__()
        self.stack=[]
        self.omit=0
        self.blocks={}
        self.feed(source)
        self.close()

    def handle_starttag(self,tag,attrs):
        if tag=='section':
            self.stack.append(dict(attrs).get('id'))
        elif tag in self.excluded:
            self.omit+=1

    def handle_endtag(self,tag):
        if tag=='section' and self.stack:
            self.stack.pop()
        elif tag in self.excluded:
            self.omit-=1

    def handle_data(self,text):
        if not self.omit and self.stack and self.stack[-1] and text.strip():
            self.blocks.setdefault(self.stack[-1],[]).append(text.strip())


def supplement(src,out,book,read):
    quick=Quickstart((src/'reader/quickstart.html').read_text()).blocks
    for line in Path(__file__).with_name('extra.psv').read_text().splitlines()[1:]:
        path,heading,terms=line.split('|')
        key='activity:'+(path.split('#')[-1] if '#' in path else (path.split('/')[-2] if path.endswith('index.html') else Path(path).stem))
        if path.startswith('reader/quickstart.html#'):
            terms+=' '+' '.join(quick.pop(path.partition('#')[2]))
        yield [key,heading,'/'+path,'Activity','Check the assumptions.','passage'],terms,heading
    for anchor,parts in quick.items():
        heading=parts[0]
        yield ['quickstart:'+anchor,heading,'/reader/quickstart.html#'+anchor,'Activity',
               'Check the example’s scope.','passage'],' '.join(parts),heading
    for r in read(out/'frontier.json')['records']:
        if '/study-' not in r['source']:continue
        row=[r['id'],r['claim'],r['source'],'Study',r['limit'][:160],'inspect_claim']
        yield row,' '.join(str(v) for v in r.values() if isinstance(v,str)),r['id'].replace('-',' ')+' '+r['claim']

def without_number(s):
    return re.sub(r'^\s*(?:[A-Z]|\d+)(?:\.\d+)*[.)]?\s+','',s)


SHORT_STOP=set("am an as at be by do he if in is it me no of on or so to up we".split())


def source_terms(text):
    """Keep short technical terms and quantities in this field only."""
    words=re.findall(r'\d+(?:\.\d+)?|[^\W\d_]+',unicodedata.normalize('NFKD',text.lower()))
    return [stem(w) for w in words if w not in STOP and w not in SHORT_STOP and (len(w)>1 or w.isdigit())]


def source_index(documents):
    """Look up explanations independently of task routes and selector training.

    Heading frequency is computed from visible titles without section numbers.
    A boilerplate title such as 'Summary' is a weaker locator than a named
    example. Include the essay and use existing editorial terms at most once.
    """
    headings=collections.Counter(without_number(r[1]).lower() for _,r,_,_ in documents)
    postings=collections.defaultdict(list)
    for k,row,body,aliases in documents:
        words=source_terms(without_number(body))
        heading=without_number(row[1])
        counts=collections.Counter(words)
        for field in (heading,row[2].partition('#')[2],aliases):
            counts.update(set(source_terms(field)))
        length=.30+.70*len(words)/150
        penalty=.5 if headings[heading.lower()]>4 else 1.
        for word,n in counts.items():
            postings[word].append((penalty*2.25*n/(n+1.25*length),k))
    result=collections.defaultdict(dict)
    for term,group in postings.items():
        idf=math.log1p(len(documents)/len(group))
        best=sorted(group,key=lambda pair:(-pair[0],pair[1]))[:256]
        result[shard(term,GROUPS)][term]=''.join(
            encode(k//2)+DIGITS[32*(k%2)+weight] for tf,k in best
            if (weight:=min(31,round(2*idf*tf))))
    return result


FAMILIES='qwen gemma deepseek ouro huginn mamba rwkv mla deltanet'.split()


def comparison_words(text):
    """Preserve model sizes and labels that ordinary punctuation folding splits."""
    for token in re.findall(r'[a-z]+\d+(?:\.\d+)?[a-z]*|\d+(?:\.\d+)?[a-z]*|[a-z]+',text.lower()):
        if token in STOP or len(token)==1 and token.isalpha():continue
        atoms=re.findall(r'\d+(?:\.\d+)?|[a-z]+',token)
        if len(atoms)>1 and atoms[0] in FAMILIES:yield atoms[0]
        yield token if len(atoms)>1 else stem(token)


def comparison_index(evidence):
    """Score within the essay and its two summaries. Use existing term reads."""
    documents=[text for _,r,text,_ in evidence if r[3]=='Essay']
    for anchor in ('parameter-history','parameter-history-reader'):
        [text]=[text for _,r,text,_ in evidence if r[2].endswith('#'+anchor)]
        documents.append(text)
    if len(documents)>64:raise ValueError('Comparison index capacity exceeded')
    counts=[collections.Counter(comparison_words(text))for text in documents]
    df=collections.Counter(w for c in counts for w in c)
    grouped=collections.defaultdict(dict)
    for j,c in enumerate(counts):
        weights={w:(1+math.log(n))*(1+math.log((1+len(counts))/(1+df[w])))**2 for w,n in c.items()}
        norm=math.sqrt(sum((1+math.log(c[w]))*v for w,v in weights.items()))
        for w,v in weights.items():
            atoms=re.findall(r'\d+(?:\.\d+)?|[a-z]+',w)
            # A mixed code such as 35B or E4B rides on the ordinary number
            # bucket. Qwen2 can use the family bucket even in a long query.
            key=w if len(atoms)==1 else next((stem(a) for a in atoms if len(a)>2),next(a for a in atoms if a[0].isdigit()))
            if key in SHORT_STOP:continue
            bucket=grouped[shard(key,GROUPS)]
            bucket[w]=bucket.get(w,'')+DIGITS[j]+DIGITS[min(63,round(v*100/norm))]
    return grouped


def profiles(keys,name='sections.json'):
    # Resolve stable section identifiers at build time, like the editorial cues.
    table=collections.defaultdict(dict)
    model=json.loads(Path(__file__).with_name(name).read_bytes())
    for key,weights in model['weights'].items():
        for word,value in weights.items():
            table[shard(word,GROUPS)].setdefault(word,[]).extend([keys[key],value])
    return table


def neighbor_terms(keys):
    """Keep exact public word forms in the existing stem buckets."""
    model=json.loads(Path(__file__).with_name('neighbors.json').read_bytes())
    terms=collections.defaultdict(dict)
    for word,norm in model['norms'].items():
        terms[shard(stem(word),GROUPS)][word]=[norm]
    for key,weights in model['weights'].items():
        for word,value in weights.items():
            terms[shard(stem(word),GROUPS)][word].extend([keys[key],value])
    return terms


def measurement_weights(weights):
    """Keep one copy of each public word across all five score vectors."""
    labels=sorted(weights)
    words=sorted({t for _,v in weights.values() for t in v})
    if len(labels)>8:raise ValueError('Too many outcomes')
    codes=[]
    for word in words:
        vector=''
        for j,name in enumerate(labels):
            w=weights[name][1].get(word)
            if w is not None:
                if not -256<=w<256:raise ValueError('Invalid evidence weight')
                vector+=encode(j*512+w+256)
        codes.append(word+':'+vector)
    return dict(labels=labels,bias=[weights[k][0] for k in labels],terms=' '.join(codes))


def task_index(keys,filename='tasks.psv',variants=1):
    """Assign each stem a single role per passage and reuse existing term reads."""
    postings=collections.defaultdict(dict)
    # Each variant describes one decision. Never mix roles across decisions
    # even when the same page answers two different questions.
    counts=collections.Counter()
    for line in Path(__file__).with_name(filename).read_text().splitlines()[1:]:
        key,*facets=line.split('|')
        if counts[key]>=variants or key not in keys or len(facets)!=3:raise ValueError('Invalid task '+key)
        ordinal=variants*keys[key]+counts[key]
        counts[key]+=1
        used=set()
        for role,facet in enumerate(facets):
            tokens=set(terms(facet))-used
            if not tokens:raise ValueError('Empty task facet '+key)
            used.update(tokens)
            for token in sorted(tokens):
                bucket=postings[shard(token,GROUPS)]
                bucket.setdefault(token,[]).append(3*ordinal+role)
    return postings


def passage_tests():
    """Bind the source half of each evidence contrast to the actual section text.

    Positions are local to a pinned edition. Never infer the absence of an
    observation from a missing tag. Clients only use these to explain what
    kind of comparison would establish a result.
    """
    groups=json.loads(Path(__file__).with_name('passage-evidence.json').read_bytes())
    tests=[]
    prompts=[]
    for group in groups.values():
        ask=group['ask']
        if re.compile(ask).match(''):raise ValueError('Empty evidence request')
        candidates=[]
        for premise,request,notice in group['rules']:
            if not premise or len(request)<2 or not notice.startswith('No '):
                raise ValueError('Incomplete evidence contrast')
            if any(re.compile(p).match('') for p in premise+request):
                raise ValueError('Empty observation predicate')
            candidates.append([1<<len(tests),request,notice])
            tests.append([re.compile(r'\b(?:'+p+')') for p in premise])
        prompts.append([ask,candidates])
    if len(tests)>31:raise ValueError('Passage evidence exceeds client bitmap')
    return tests,prompts


def passage_mask(text,tests):
    normalized=' '.join(re.findall('[a-z0-9]+',text.lower()))
    return sum(1<<j for j,conditions in enumerate(tests) if all(p.search(normalized) for p in conditions))


def build(src,out,save,book,volumes,extras,kit_rows,features,weights,aliases):
    postings=collections.defaultdict(list)
    sections=collections.defaultdict(list)
    pairs=collections.defaultdict(list)
    blocks=collections.defaultdict(list)
    chunks=collections.defaultdict(list)
    tests,prompts=passage_tests()
    for n,(_,rules) in enumerate(prompts):
        save(out/'senses'/f'evidence-passages-{n}.json',pack_evidence(dict(book=book,rules=rules)))
    masks={}
    worked=set()
    def corpus():
        from disclosures import Disclosures
        for v in volumes:
            notes=Disclosures((src/v['path']).read_text())
            for s in v['sections']:
                packet=json.loads((src/s['file']).read_bytes())
                key=v['id']+'#'+s['anchor']
                row=[key,s['heading'],'/'+v['path']+'#'+s['anchor'],'Passage',v['title'],'passage']
                links=notes.links(s['anchor'])
                if links:row.extend([key,links])
                if s['anchor'] in notes.worked:
                    worked.add(row[2])
                    row.append(True)
                yield row,packet['text'],s['heading']+' '+s['anchor']
        yield from extras
    evidence=[]
    locations={}
    for idx,(row,text,heading) in enumerate(corpus()):
        if row[3] in ('Passage','Essay','Activity'):
            locations[row[0]]=idx
        if row[3] in ('Passage','Essay'):
            evidence.append((idx,row,text,' '.join(aliases.get(idx,[]))))
        chunks[idx%LANDINGS].append(row)
        if row[3]=='Passage':
            masks[row[0]]=passage_mask(text,tests)
        words=terms(text)
        for pair in sorted(set(zip(words,words[1:]))):
            pairs[pair].append(idx)
        counts=collections.Counter(words)
        title=set(terms(heading))
        # Keep a second, length-normalized reading of the book alone.
        # A worked example can share words with many broad topic guides.
        # The direct score must survive their boosts and phrase rules.
        if row[3]=='Passage':
            # Local agreement matters. Two terms in a short explanation
            # are a different signal from words spread through a chapter.
            # Never alias two blocks in a long passage to the same ordinal.
            for position,block in enumerate(text.split('\n\n')[:64]):
                tokens=terms(block)
                if len(tokens)<4:continue
                for word,n in collections.Counter(tokens).items():
                    tf=n*2.25/(n+1.25*(.25+.75*len(tokens)/35))
                    blocks[word].append((tf,idx,position))
            section=counts.copy()
            section.update(set(terms(row[1])))
            for word,n in section.items():
                sections[word].append((n*2.25/(n+1.25*(.25+.75*len(words)/150)),idx))
        for word in title:counts[word]+=2
        n=len(words)
        for t,k in counts.items():
            tf=k/(k+1.2*(.4+.6*n/380))
            postings[t].append((.6+.7*tf+.2*(t in title),idx))
    comparisons=comparison_index(evidence)
    specific=source_index(evidence)
    # Index exercises by task without treating them as source passages.
    learned=profiles(locations)
    neighbors=neighbor_terms(locations)
    support=profiles(locations,'support.json')
    tasks=task_index(locations)
    relations=task_index(locations,'relations.psv')
    exercises=task_index(locations,'exercises.psv',variants=8)
    for n, item in enumerate(kit_rows, idx+1):
        chunks[n%LANDINGS].append(kit_row(item))
    groups=collections.defaultdict(dict)
    size=sum(map(len,chunks.values()))
    for term,group in postings.items():
        # Common background words carry little evidence. Reward joint coverage.
        if len(group)>1300:continue
        idf=math.log(1+size/len(group))
        encoded=''.join(encode(idx//2)+DIGITS[32*(idx%2)+min(31,round(2.5*idf*tf))]
                        for tf,idx in sorted(group,reverse=True)[:96])
        groups[shard(term,GROUPS)][term]=encoded
    sources=collections.defaultdict(dict)
    for term,group in sections.items():
        idf=math.log(1+size/len(group))
        sources[shard(term,GROUPS)][term]=''.join(
            encode(idx//2)+DIGITS[32*(idx%2)+min(31,round(2*idf*tf))]
            for tf,idx in sorted(group,reverse=True)[:192])
    local=collections.defaultdict(dict)
    documents=sum(len(v['sections']) for v in volumes)
    for term,group in blocks.items():
        idf=math.log(1+documents*6/len(group))
        local[shard(term,GROUPS)][term]=''.join(
            triple(32*idx+min(31,round(2*idf*tf)))+DIGITS[position]
            for tf,idx,position in sorted(group,reverse=True)[:160])
    phrases=neighbours(pairs,postings)
    cues=collections.defaultdict(dict)
    for term,flags in features.items():
        cues[shard(term,GROUPS)][term]=flags
    topics=collections.defaultdict(dict)
    for term,vector in weights.items():
        topics[shard(term,GROUPS)][term]=vector
    import readings
    extra=readings.postings(src,chunks,collections.Counter({w:len(v) for w,v in sections.items()}))
    import registry_readings
    registry=registry_readings.postings(src,chunks)
    for i in range(GROUPS):
        k=f'{i:02x}'
        data=dict(book=book,entries=groups[k],sections=sources[k],specific=specific[k],blocks=local[k],
                  pairs=phrases[k],features=cues[k],topics=topics[k],tasks=tasks[k],comparison=comparisons[k])
        if k in registry:data['registry']=registry[k]
        if k in extra:data['readings']=extra[k]
        if k in relations:data['relations']=relations[k]
        if k in support:data['support']=support[k]
        if k in learned:data['profiles']=learned[k]
        if k in neighbors:data['neighbors']=neighbors[k]
        if k in exercises:data['exercises']=exercises[k]
        save(out/'terms'/(k+'.json'),data)
        if i<LANDINGS:
            # Bibliography and registry readings append rows after the corpus pass.
            # Bind by identity after all additions. Non-passages supply no premise.
            basis=[masks[row[0]] if row[3]=='Passage' else 0 for row in chunks[i]]
            save(out/'landing'/(k+'.json'),dict(book=book,rows=chunks[i],basis=basis))
    return worked,[ask for ask,_ in prompts]
