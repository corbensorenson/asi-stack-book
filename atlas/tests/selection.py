"""Small selector contract check. No development archive or fitting needed."""
from pathlib import Path
import runpy
import sys


def check(site):
    module=runpy.run_path(str(site/'explore/lookup.py'))
    client=module['Reader'](str(site))
    index=client.get('explore/seek.json')
    policy=index['selection']
    assert 0<policy['margin']<policy['protect']
    edit=module['best_edit']
    # A runner-up must not sneak in if a risky first choice is vetoed.
    x=[0]*36
    strong=x.copy()
    strong[5]=9
    weak=x.copy()
    weak[13]=8
    def choose(offers,score):
        return edit(dict(policy,bias=0,trees=[[5,4,score-1,score]]),offers)
    low=policy['margin']
    high=policy['protect']
    assert choose([(0,1,strong)],low) is None
    assert choose([(0,1,strong)],low+1)==(0,1)
    assert choose([(0,1,weak)],high) is None
    assert choose([(0,1,weak)],high+2)==(0,1)
    assert choose([(0,1,x),(1,0,strong)],high) is None
    assert choose([(0,0,strong),(1,1,strong)],high+1)==(0,0)
    rows=[['x','a','/a','Kit'],['y','b','/b','Activity']]
    cues=({2:(32,4)}, {}, {}, {}, None)
    make=module['source_edits']
    assert not make(rows,index,{},cues,[4,5,0])
    assert not make([rows[0]]*2,index,{},cues,[4,5,0])
    rows[1][3]='Passage'
    [(ordinal,slot,features)]=make(rows,index,{},cues,[4,5,0])
    assert (ordinal,slot)==(2,1) and len(features)==36
    width=index.get('landingBuckets',512)
    for label,ordinal in index['shortcuts'].items():
        url=client.get('explore/landing/%02x.json'%(ordinal%width))['rows'][ordinal//width][2]
        assert [r[2] for r in index['quick'] if r[0]==label]==[url]
    print('Checked protected choices, distinct slots, feature count and',len(index['shortcuts']),'passage aliases')


if __name__=='__main__':
    check(Path(sys.argv[1]))
