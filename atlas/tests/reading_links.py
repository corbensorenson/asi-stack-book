"""Verify the registry's direct readings, previously assigned names and shared aliases."""
from collections import defaultdict
import json
from pathlib import Path
import runpy
import sys
from urllib.parse import urlsplit


def check(site, destination, before=None):
    def load(name):
        return json.loads((site/name).read_bytes())
    lib=runpy.run_path(str(site/'explore/lookup.py'))
    client=lib['Reader'](str(site))
    records=load('products/evidence-registry/citation-current.json')['passages']
    offers=defaultdict(set)
    routes={}
    expected={}
    for item in records:
        key='reading:'+item['id']
        target='/'+item['url']
        routes[key]=target
        rows,_=client.search(key)
        assert len(rows)==1 and rows[0][0]==key and rows[0][2]==target,key
        opened=client.open(rows[0])
        graph='evidence_passage:'+item['id']
        original,_=client.search(graph)
        assert original[0][0]==graph and client.open(original[0])['node']==opened['node']
        assert opened['excerpt']==item['summary'] and opened['continuation']==target
        assert opened['limit'].endswith(item['limit']) and opened['node']['id']==graph
        if item.get('record_version')=='superseded':
            assert rows[0][1].startswith('Superseded.') and rows[0][4].startswith('Superseded.')
        path=urlsplit(target)
        if (site/path.path[1:]).is_file():
            if path.fragment:assert 'id="'+path.fragment+'"' in (site/path.path[1:]).read_text()
        else:assert (site/'DEVELOPMENT-ONLY').exists()
        for term in item['aliases']+[item['title']]:
            if len(term.split())>=2:offers[lib['fold'](term)].add(key)
        expected[key]=[target]
    assert len(routes)==len(records)==77
    assigned=0
    for term,keys in offers.items():
        rows,_=client.search(term)
        ids={r[0] for r in rows}
        if ids&keys:
            assert ids==keys,(term,ids,keys)
            assert all(r[2]==routes[r[0]] for r in rows)
            assigned+=1
            expected[term]=[r[2]for r in rows]
        else:
            assert rows and not any(k.startswith('reading:')for k in ids),term
    assert len(expected['unjudged paper'])==2
    assert not client.search('reading:unassigned')[0]
    if before:
        total=0
        for file in (before/'explore/addresses').glob('*.json'):
            earlier=json.loads(file.read_bytes())
            now=client.get('explore/addresses/'+file.name)
            assert earlier['questions']==now['questions']
            for key,value in earlier['entries'].items():
                assert now['entries'][key]==value,key
                total+=1
        print(total,'pre-existing address entries and all verbatim questions unchanged')
    checks=[
        ('Do code switches make a multilingual tokenizer fair?', 'token-budget-parity'),
        ('How do I handle a barge in before sending the voice command?', 'spoken-turn-interruption'),
        ('What changes when I install a skill after training?', 'new-skill-transfer'),
        ('Please compare first-token latency and sharing a direct lock for sixteen clients.', 'release-sharing-comparison'),
    ]
    for q,key in checks:
        rows,_=client.search(q)
        assert routes['reading:'+key] in [r[2]for r in rows[:2]],q
        expected[q]=[r[2] for r in rows[:2]]
    for q in ('What are the limitations of off-policy evaluation?',
              'Where can I learn about "token parity"?',
              'Could you point me to a reading on confidence sequence?',
              'Where can I read about grammar-aligned decoding?',
              'What are the limits of prediction-powered inference?',
              'Tell me about unjudged paper'):
        rows,why=client.search(q)
        assert why.startswith('Named reading'),(q,why)
        if 'inference' in q or 'decoding' in q:
            assert rows[0][3]=='Source' and rows[1][0].startswith('reading:'),rows
        expected[q]=[r[2] for r in rows[:2]]
    for q in ('Where can I read about token parity? Did this save money on a real deployment?',
              'Where can I read about independently replicated production throughput?'):
        rows,why=client.search(q)
        assert why.startswith('No '),(q,why)
    assert not client.search('Where can I read about memory?')[1].startswith('Named reading')
    destination.write_text(json.dumps([dict(q=q,links=links,scope='comparison') for q,links in expected.items()]))
    print(len(records),'direct readings,',assigned,'registered names,',len(offers)-assigned,'prior names retained,',len(checks),'retrieval prompts and six named requests')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
