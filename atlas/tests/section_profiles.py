"""Check the abstention margin, unique words and the section ID bindings."""
from pathlib import Path
import json
import runpy
import sys

def verify(site):
    code=runpy.run_path(str(site/'explore/lookup.py'))
    promote=code['supported_choice']
    assert promote({4:(160,2,2),5:(110,2,3)})==4
    assert promote({4:(160,2,2),5:(111,2,3)}) is None
    assert promote({4:(159,2,3),5:(800,1,4),6:(800,4,1)}) is None
    choose=code['profile_choice']
    assert not choose({})
    assert not choose({2:(900,2)})
    assert not choose({2:(511,3)})
    assert not choose({2:(960,5),4:(641,5)})
    assert not choose({2:(960,5),4:(960,4)})
    assert choose({2:(960,5),4:(640,5)})==(2,5)
    client=code['Reader'](str(site))
    size=client.get('explore/seek.json')['landingBuckets']
    recovered={}
    for f in (site/'explore/terms').glob('*.json'):
        for word,items in json.loads(f.read_bytes()).get('profiles',{}).items():
            assert f.stem==code['shard'](word,client.get('explore/seek.json')['termBuckets'])
            assert len(items)%2==0
            for k,weight in zip(items[::2],items[1::2]):
                row=client.get('explore/landing/%02x.json'%(k%size))['rows'][k//size]
                assert row[3]=='Passage' and weight>0
                vector=recovered.setdefault(row[0],{})
                assert word not in vector
                vector[word]=weight
    model=json.loads(Path(__file__).parents[1].joinpath('sections.json').read_bytes())
    assert recovered==model['weights']
    print(len(recovered),'section profiles and',sum(map(len,recovered.values())),'postings verified.')

if __name__=='__main__':verify(Path(sys.argv[1]))
