"""A small inverted passage index. Keep the public text out of query URLs."""
import collections,json,re,math,unicodedata
from addresses import shard

STOP=set("""about across again after almost also another answer anyone anything asking back before being between book both build check could each else even example explain find first from give going good have help here into just know like make many more much need only other over people question really same should show some still tell than that their them then there these they thing think this those time trying very want what when where which while will with without would your""".split())

def stem(word):
    if len(word)<=4:return word
    return re.sub(r'(?:ies|ied)$','y',word) if word.endswith(('ies','ied')) else re.sub(r'(?:ing|ed|s|e)$','',word.rstrip('s')) if not word.endswith('ss') else word
def terms(text):
    return [stem(w) for w in re.findall(r'[^\W_]+',unicodedata.normalize('NFKD',text.lower())) if w not in STOP and len(w)>2]

def install(src,out,save,book,volumes):
    postings=collections.defaultdict(list);chunks=collections.defaultdict(list)
    for v in volumes:
        for s in v['sections']:
            packet=json.loads((src/s['file']).read_bytes())
            key=v['id']+'#'+s['anchor']
            # Give each heading its own weight, independent of how long its chapter is.
            counts=collections.Counter(terms(packet['text']))
            counts.update(terms(v['title']))
            counts.update(terms(s['heading']+' '+s['anchor'])*4)
            n=sum(counts.values())
            row=[key,s['heading'],'/'+v['path']+'#'+s['anchor'],'Passage',v['title'],'passage']
            # Numeric ID encodes the stable enumeration within this edition.
            index=sum(map(len,chunks.values()))
            chunks[index%256].append(row)
            for t,k in counts.items():
                postings[t].append((k*2.3/(k+1.3*(.32+.68*n/240)),index))
    groups=collections.defaultdict(dict)
    size=sum(map(len,chunks.values()))
    for term,group in postings.items():
        # Cap the tails of frequent words. A query reads only its own term buckets.
        idf=math.log(1+(size-len(group)+.5)/(len(group)+.5))
        groups[shard(term,2048)][term]=[[i,round(20*idf*tf)] for tf,i in sorted(group,reverse=True)[:18]]
    for i in range(2048):
        k=f'{i:02x}'
        save(out/'terms'/(k+'.json'),dict(book=book,entries=groups[k]))
        if i<256:save(out/'landing'/(k+'.json'),dict(book=book,rows=chunks[i]))
