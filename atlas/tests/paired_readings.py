"""Invented rankings to test choices between two readings and a guide."""
import runpy
from pathlib import Path
import sys


def verify(source):
    module=runpy.run_path(str(source))
    focus,compare=module['focus_guides'],module['compare_passages']
    digits='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
    guide=['guide:chapter','Introduction','/guide/','Guide','Overview']
    reading=['guide:chapter','Introduction','/guide/#reading-1','Guide','Start with passage 1. Overview']
    rows=[['id'+str(k),'title','/section#'+str(k),'Passage']for k in range(4)]
    lookup={r[2]:k for k,r in enumerate(rows)}
    d=dict(guides=[['','',guide]],members=[[0,1,2]],passageCount=4,shortcuts={},essays={},
           selection=dict(activity='run'),passageRank=dict(nodes='j00_g0_M0',offset=0))
    def signals(body,source,question='topic',tags=()):
        return body,{2:1},{},{},source,{},{},{},[],tags,None,[],['topic'],question

    weak=signals({0:(25,4)},{0:(25,4),1:(6,1)})
    # A guide leading to the direct section retains its overview even if
    # there is no convincing alternative. Neither source row is mutated.
    for pair in ([reading,rows[0]],[rows[0],reading]):
        result=focus(pair,d,lookup,weak)
        assert rows[0] in result[:2] and guide in result[:2] and reading[2].endswith('#reading-1')
    strong=signals({1:(22,3)},{0:(30,4),1:(25,3)})
    choice=focus([reading,rows[0]],d,lookup,strong)[0]
    assert choice[2]=='/guide/#reading-2' and choice[4]=='Start with passage 2. Overview'
    tied=signals({}, {1:(25,3),2:(25,3)})
    assert focus([guide,rows[0]],d,lookup,tied)[0]==guide
    # An already distinct focus needs support for a new interpretation.
    close=signals({}, {0:(20,2),1:(25,3)})
    assert focus([reading,rows[3]],d,lookup,close)[0]==reading
    supported=signals({}, {0:(20,2),1:(25,3)},tags=[4])
    assert focus([reading,rows[3]],d,lookup,supported)[0]==choice
    assert guide[2]=='/guide/' and guide[4]=='Overview'

    # A single strong field cannot evict a reading next to a tool.
    calls=[]
    def landing(k):
        calls.append(k)
        return rows[k]
    activity=['use','Use the tool','/do/','Activity']
    pair=[rows[0],activity]
    for args in [signals({}, {2:(50,5)}),signals({2:(48,4)},{}),
                 signals({2:(48,4)},{2:(50,5)},'run')]:
        assert compare(pair,d,lookup,landing,args,digits,[])==pair
    assert not calls
    both=signals({2:(48,4)},{2:(50,5)})
    assert compare(pair,d,lookup,landing,both,digits,[])[:2]==[rows[2],activity]
    assert calls==[2]
    print('Guide overlap, weak leads, ties, new decisions, mixed slots and reads passed.')


if __name__=='__main__':
    verify(Path(sys.argv[1])/'explore/lookup.py' if len(sys.argv)>1 else Path(__file__).parents[1]/'lookup.py')
