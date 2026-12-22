"""Check source discovery without a query archive, network or training set."""
from collections import Counter
from pathlib import Path
import runpy
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lexicon import DIGITS, GROUPS, SHORT_STOP, shard, source_index, source_terms


def decode(encoded):
    assert len(encoded)%3==0 and len(encoded)<=256*3
    found={}
    for j in range(0,len(encoded),3):
        a,b,c=map(DIGITS.index,encoded[j:j+3])
        k=a*128+b*2+c//32
        assert k not in found and c%32>0
        found[k]=c%32
    return found


def check(site):
    assert source_terms('Is KV in 7 of 12?')==['kv','7','12']
    rows=[(i,['',str(i)+'. '+('Summary' if i else 'Crane'),'/#hook'],
           'Load limit', 'hoist hoist' if i==0 else '') for i in range(300)]
    fields=source_index(rows)
    def postings(term):
        return decode(fields[shard(term,GROUPS)][term])
    assert list(postings('load'))==list(range(256))
    assert postings('load')[0]>postings('load')[1]
    assert postings('hoist')==postings('cran') and list(postings('cran'))==[0]
    assert postings('hook')==postings('load')
    client=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    index=client.get('explore/seek.json')
    assert index['shortStop']==sorted(SHORT_STOP)
    width=index['landingBuckets']
    source={}
    for i in range(width):
        for j,row in enumerate(client.get('explore/landing/%02x.json'%i)['rows']):
            if row[3] in ('Passage','Essay'):source[i+width*j]=row
    found=set()
    for i in range(index['termBuckets']):
        bucket='%02x'%i
        for term,encoded in client.get('explore/terms/'+bucket+'.json')['specific'].items():
            assert term not in SHORT_STOP and shard(term,GROUPS)==bucket
            found.update(decode(encoded))
    assert found==set(source),(len(found-source.keys()),len(source.keys()-found))
    assert index['essays']=={r[0]:k for k,r in source.items() if r[3]=='Essay'}
    # Route and companion remain visible, only the starting passage changes.
    guide=['guide:example','Learn','/guide/#reading-1','Guide','Start here']
    route=['kit:example','Try','/kit','Kit']
    fixture=dict(shortcuts={},essays={},guides=[('','',guide)],members=[[0,1]])
    pair=[route,guide]
    result=client.match_sources(pair,fixture,{}, {0:(4,1),1:(32,2)},None,False,source.get)
    assert result[0]==route and result[1][2]=='/guide/#reading-2'
    assert guide[2]=='/guide/#reading-1'
    assert client.match_sources(pair,fixture,{}, {1:(32,1)},None,False,source.get)==pair
    print('Resolved all source postings',dict(Counter(r[3] for r in source.values())))


if __name__=='__main__':
    check(Path(sys.argv[1]))
