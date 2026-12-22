"""Verify the public vocabulary, section identities, and rank protections."""
from pathlib import Path
import runpy
import sys

from fit_neighbors import ROOT, lexicon, read, vocabulary


def verify(root):
    model = read(ROOT/'neighbors.json')
    assert set(model['norms']) <= vocabulary(root)
    target = root/'explore'
    get = runpy.run_path(str(target/'lookup.py'))
    client = get['Reader'](str(root))
    d = client.get('explore/seek.json')
    terms, weights = {}, {}
    for path in (target/'terms').glob('*.json'):
        for word, data in read(path).get('neighbors', {}).items():
            assert word not in terms and len(data) % 2
            assert path.stem == get['shard'](lexicon.stem(word), d['termBuckets'])
            terms[word] = data[0]
            for idx, value in zip(data[1::2],data[2::2]):
                width = d['landingBuckets']
                row = client.get('explore/landing/%02x.json'%(idx%width))['rows'][idx//width]
                assert row[3] in ('Passage','Activity','Essay') and value > 0
                group = weights.setdefault(row[0],{})
                assert word not in group
                group[word] = value
    assert terms == model['norms'] and weights == model['weights']
    choose = get['neighbor_choice']
    rows = [[x,x,'/'+x,'Passage'] for x in 'abc']
    rows[1][3]='Guide'
    state = dict(norm=100, locations={'/a':0,'/b':1,'/c':2}, scores={1:(20,2),2:(92,2)})
    assert choose(rows,d,state) == [rows[0],rows[2],rows[1]]
    for value,count in [(91,2),(180,1)]:
        state['scores'][2]=(value,count)
        assert choose(rows,d,state)==rows
    state['scores'][2]=(200,2)
    for kind in ('Activity','Kit','Essay','Evidence passage','Study'):
        rows[1][3]=kind
        assert choose(rows,d,state)==rows
    rows[1][3]='Passage'
    assert choose(rows,d,state)==rows
    rows[1][0],rows[1][3]='guide:start','Guide'
    assert choose(rows,d,state)==rows
    rows[1][0]='b'
    assert choose(rows,d,state)==[rows[0],rows[2],rows[1]]
    state['scores'][0]=(200,3)
    assert choose(rows,d,state)==rows
    print(len(terms),'public word forms and',len(weights),'destinations verified')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
