"""Bounded, offline BM25 index with heading weights and topic cues.

A posting has a two-digit section ordinal and a one-digit saturated weight.
Use a safe JSON alphabet so the local clients can decode without a library.
"""
import collections
import json
import math
from pathlib import Path
import re
import unicodedata
from addresses import shard

STOP=set("""able about above across actual actually after again all almost also always and another answer any anyone anything are around ask asked asking back before being best better between big book both build can case check come could did does doing don each either else end enough even example explain few find first for from full get give go goes going good got had half handle happen happens has have heard help here how idea into just keep know let like likely look make makes many matter may mean means might more most much must my need new next not now once one only other ought our out over part people question read really right run same say says second see seen several she should show shows some someone something start still such supposed take task tell text than that the their them then there these they thing think this those time try trying two until us use used very want was way went were what when where whether which while who whole why will with without work worth would wrong yet you your""".split())
DIGITS='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
GROUPS=2048

def stem(word):
    if len(word)<=4 or word.endswith('ss'):return word
    if word.endswith(('ies','ied')):return word[:-3]+'y'
    return re.sub(r'(?:ing|ed|s|e)$','',word.rstrip('s'))

def terms(text):
    return [stem(w) for w in re.findall(r'[^\W_]+',unicodedata.normalize('NFKD',text.lower())) if w not in STOP and len(w)>2]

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


def supplement(src,out,book,read):
    for line in Path(__file__).with_name('extra.psv').read_text().splitlines()[1:]:
        path,heading,terms=line.split('|')
        key='activity:'+(path.split('#')[-1] if '#' in path else (path.split('/')[-2] if path.endswith('index.html') else Path(path).stem))
        yield [key,heading,'/'+path,'Activity','Check the linked instructions and assumptions.','passage'],terms,heading
    for r in read(out/'frontier.json')['records']:
        if '/study-' not in r['source']:continue
        row=[r['id'],r['claim'],r['source'],'Study',r['limit'][:160],'inspect_claim']
        yield row,' '.join(str(v) for v in r.values() if isinstance(v,str)),r['id'].replace('-',' ')+' '+r['claim']

def build(src,out,save,book,volumes,extras,kit_rows,features):
    postings=collections.defaultdict(list)
    pairs=collections.defaultdict(list)
    chunks=collections.defaultdict(list)
    def corpus():
        for v in volumes:
            for s in v['sections']:
                packet=json.loads((src/s['file']).read_bytes())
                key=v['id']+'#'+s['anchor']
                row=[key,s['heading'],'/'+v['path']+'#'+s['anchor'],'Passage',v['title'],'passage']
                yield row,packet['text'],s['heading']+' '+s['anchor']
        yield from extras
    for idx,(row,text,heading) in enumerate(corpus()):
        chunks[idx%512].append(row)
        words=terms(text)
        for pair in sorted(set(zip(words,words[1:]))):
            pairs[pair].append(idx)
        counts=collections.Counter(words)
        title=set(terms(heading))
        for word in title:counts[word]+=2
        n=len(words)
        for t,k in counts.items():
            tf=k/(k+1.2*(.4+.6*n/380))
            postings[t].append((.6+.7*tf+.2*(t in title),idx))
    for n, item in enumerate(kit_rows, idx+1):
        chunks[n%512].append(kit_row(item))
    groups=collections.defaultdict(dict)
    size=sum(map(len,chunks.values()))
    for term,group in postings.items():
        # Common background words carry little evidence. Reward joint coverage.
        if len(group)>1300:continue
        idf=math.log(1+size/len(group))
        encoded=''.join(encode(idx//2)+DIGITS[32*(idx%2)+min(31,round(2.5*idf*tf))]
                        for tf,idx in sorted(group,reverse=True)[:96])
        groups[shard(term,GROUPS)][term]=encoded
    phrases=neighbours(pairs,postings)
    cues=collections.defaultdict(dict)
    for term,flags in features.items():
        cues[shard(term,GROUPS)][term]=flags
    for i in range(GROUPS):
        k=f'{i:02x}'
        save(out/'terms'/(k+'.json'),dict(book=book,entries=groups[k],pairs=phrases[k],features=cues[k]))
        if i<512:save(out/'landing'/(k+'.json'),dict(book=book,rows=chunks[i]))
