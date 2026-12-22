"""Check the compact ranking table and its safety margins on invented inputs."""
import json
import math
from pathlib import Path
import runpy
import sys


def check(site):
    mod=runpy.run_path(str(site/'explore/lookup.py'))
    reader=mod['Reader'](str(site))
    d=reader.get('explore/seek.json')
    model=d['passageRank']
    assert model==json.loads((Path(__file__).parents[1]/'passage-rank.json').read_bytes())
    digits='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
    scores=mod['passage_scores']
    choose=mod['compare_passages']
    features=mod['passage_features']
    zero=[0]*41
    candidates=[(1,zero),(2,[1]+zero[1:])]
    # Split on feature zero. Equality goes to the left. A second tree
    # applies an unconditional offset which cancels the common bias.
    artificial=dict(nodes='000_o0_w0_E0',offset=-512)
    left,right=dict(scores(artificial,digits,candidates)).values()
    assert math.isclose(left,1/(1+math.exp(1))) and math.isclose(right,.5)
    assert all(0<s<1 for _,s in scores(model,digits,candidates))
    rows=[['id'+str(k),'title','/section#'+str(k),'Passage']for k in range(4)]
    lookup={r[2]:i for i,r in enumerate(rows)}
    index=dict(passageCount=4,selection=dict(activity='run'),guides=[],members=[],
               shortcuts={},essays={},passageRank=dict(nodes='j00_w0_M0',offset=0))
    # First combined score is feature 17. Feature 19 is its relative strength.
    signals=({}, {2:1}, {}, {}, {}, {}, {}, {}, [], [], None, [], ['ordinary'], 'ordinary')
    proposed=dict(features(index,{0:(0,0,0),1:(1,0,0)},signals))
    assert len(proposed[2])==41 and proposed[2][17:20]==[10,1,100]
    reads=[]
    def landing(k):
        reads.append(k)
        return rows[k]
    def run(pair):
        return choose(pair,index,lookup,landing,signals,digits,[])
    assert run(rows[:2])[:2]==[rows[0],rows[2]] and reads==[2]
    reads.clear()
    index['shortcuts']={'intro':0}
    assert run(rows[:2])==rows[:2]
    # A large margin can challenge a shortcut. A smaller one needs a
    # better text match and must preserve a request for practice.
    index['passageRank']=dict(nodes='j00_g0_M0',offset=0)
    assert run(rows[:2])[:2]==[rows[0],rows[2]]
    index['passageRank']=dict(nodes='j00_o0_E0',offset=0)
    assert run(rows[:2])==rows[:2]
    signals=({2:(20,2)},*signals[1:])
    assert run(rows[:2])[:2]==[rows[0],rows[2]]
    signals=(*signals[:-1],'run')
    assert run(rows[:2])==rows[:2]
    signals=({1:(5,2),2:(20,2)},*signals[1:-1],'ordinary')
    assert run(rows[:2])==rows[:2]
    assert reads==[2,2]
    reads.clear()
    index['shortcuts']={}
    guide=[rows[0],rows[1][:3]+['Guide']]
    signals=(*signals[:9],[3,3],*signals[10:])
    assert run(guide)==guide and not reads
    for kind in ('Kit','Activity','Essay','Study'):
        pair=[rows[0],rows[1][:3]+[kind]]
        assert run(pair)==pair
    index['passageRank']=dict(nodes='_w0',offset=0)
    assert run(rows[:2])==rows[:2] and not reads
    print('Checked model binding, split equality, offsets, 41 fields, protected pairs and one extra landing.')


if __name__=='__main__':check(Path(sys.argv[1]))
