"""Bridge the citation registry and ordinary search without changing graph addresses."""
import collections
import json
import math
import re
from urllib.parse import urlsplit

from addresses import fold, shard


def records(site):
    data=json.loads((site/'products/evidence-registry/citation-current.json').read_bytes())
    seen=set()
    for item in data['passages']:
        key='reading:'+item['id']
        url=urlsplit(item['url'])
        if (key in seen or url.scheme or url.netloc or url.path.startswith('/') or
                '..' in url.path.split('/') or not url.path.endswith('.html')):
            raise ValueError('Check reading identity '+key)
        seen.add(key)
        status='Superseded. ' if item.get('record_version')=='superseded' else ''
        yield item,[key,status+item['title'],'/'+item['url'],'Evidence passage',
                    status+item['limit'],'passage']


def addresses(site,buckets,put,graph):
    """Retain all older names and all interpretations of a shared new alias."""
    groups=collections.defaultdict(list)
    for item,row in records(site):
        key=row[0]
        source=graph['evidence_passage:'+item['id']]
        if any(source.get(k)!=item[k] for k in ('title','url','summary','limit')):
            raise ValueError('Reading disagrees with graph '+key)
        if buckets[shard(key,2048)].get(key):
            raise ValueError('Reading ID collision '+key)
        put(key,row)
        for title in [item['title'],*item['aliases']]:
            # A lone topic or number needs the usual disambiguation.
            if len(title.split())>=2 and re.search('[a-zA-Z]',title):
                groups[fold(title)].append(row)
    # A source title can also name a worked comparison. Keep the original
    # address as-is and carry the comparison only for a reading request.
    related=collections.defaultdict(dict)
    for name,rows in groups.items():
        if not buckets[shard(name,2048)].get(name):
            for row in rows:put(name,row)
        else:
            related[shard(name,2048)][name]=rows
    return related


def postings(site,chunks,frequency):
    """Only add missing destinations. Preserve every existing ordinal and weight."""
    from lexicon import GROUPS,LANDINGS,source_terms,triple
    present={row[2] for rows in chunks.values() for row in rows}
    extra=[(v,r) for v,r in records(site) if r[2] not in present]
    # Quarto and the evidence registry can index the same URL. Use the
    # original passage for examples, never its own search-result summary.
    wanted={v['url'] for v,_ in extra}
    prose={x['href']:x['text'] for x in json.loads((site/'search.json').read_bytes())
           if x['href'] in wanted and x['objectID']==x['href']}
    groups=collections.defaultdict(dict)
    first=sum(map(len,chunks.values()))
    for k,(v,row) in enumerate(extra,first):
        path=urlsplit(v['url'])
        doc=(site/path.path).read_text()
        if path.fragment and not re.search(r'''\sid=["']'''+re.escape(path.fragment)+r'''["']''',doc):
            raise ValueError('Missing reading anchor '+row[2])
        chunks[k%LANDINGS].append(row)
        # Direct historical lookups stay available under the original name.
        # Do not volunteer a superseded decision for a present-day question.
        if v.get('record_version')=='superseded':continue
        label=set(source_terms(' '.join([v['title'],*v['aliases']])))
        summary=set(source_terms(v['summary']))
        body=set(source_terms(prose.get(v['url'],'')[:2600]))
        for w in sorted(label|summary|body):
            # Reserve the high bit for a title or alias match. Use the
            # original section frequencies even for very small collections.
            weight=min(9,round(1.5*math.log1p(first/max(1,frequency[w]))))
            weight+=3*(w in summary)+(w in body)
            bucket=groups[shard(w,GROUPS)]
            bucket[w]=bucket.get(w,'')+triple(k*32+16*(w in label)+weight)
    return groups
