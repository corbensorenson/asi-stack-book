"""Train from local action labels; measure retrieval, admitted writes and external transfer."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import tarfile

import numpy as np

from random_access_counts import PagedPredictor
from versioned_memory import CLASSES, Memory, Policy, features, parse

HERE=Path(__file__).resolve().parent
OUT=HERE/'update-round'
FIT={
 'first':['{a} has the {i}', '{a} received the {i} from {b}', 'The {i} belongs to {a}', '{a} now owns the {i}', '{a} holds the {i}', '{a} took the {i} from {b}', '{a} got the {i}', '{a} accepted the {i} from {b}'],
 'last':['{a} gave the {i} to {b}', '{a} handed {b} the {i}', '{a} passed the {i} to {b}', 'Correction, {a} transferred the {i} to {b}', '{a} sent {b} the {i}', '{a} left the {i} with {b}'],
 'loc':['{a} went to the {p}', '{a} is in the {p}', '{a} moved to the {p}', '{a} entered the {p}', 'Later {a} was at the {p}'],
 'skip':['{a} never gave the {i} to {b}', '{a} claimed that {b} got the {i}', '{a} might give the {i} to {b}', '{a} denied having the {i}', 'If {a} received the {i} from {b}', 'A rumor claimed {a} owns the {i}', '{a} did not enter the {p}', '{a} talked to {b} about the {i}', 'The {i} glittered', 'They played in the sunshine', '{a} looked at the {i}', 'Was the {i} heavy', 'Who is happy'],
 'holder':['Who holds the {i}', 'Who has the {i} now', 'Who received the {i}', 'Whose is the {i}', 'Who owns the {i}'],
 'prior':['Who had the {i} previously','Who held the {i} before the last change','Who was the previous holder of the {i}'],
 'where':['Where is the {i} now','Where is the {i} being kept','Where can we find the {i}'],
 'person':['Where is {a}', 'Where did {a} go','Where can we find {a}'],
}


def train():
    rows=[]
    for label,templates in FIT.items():
        for template in templates:
            for a,b,i,p in [('Bea','Art','cup','kitchen'),('Art','Bea','map','garden')]:
                s=template.format(a=a,b=b,i=i,p=p)
                rows.append((features(parse(s)[-1]),CLASSES.index(label)))
    vocab=sorted(set().union(*(f for f,_ in rows)))
    x=np.array([[1]+[int(w in f) for w in vocab] for f,_ in rows],dtype=float)
    y=np.eye(len(CLASSES))[[t for _,t in rows]]
    weights=np.linalg.solve(x.T@x+np.eye(x.shape[1])*.5,x.T@y)
    q=np.rint(weights*120/abs(weights).max()).astype(int).tolist()
    path=OUT/'policy.json'
    path.write_text(json.dumps(dict(bias=q[0],rows=dict(zip(vocab,q[1:]))),separators=(',',':'))+'\n')
    return dict(labeled=len(rows),distinct_feature_sets=len({tuple(sorted(f)) for f,_ in rows}),bytes=path.stat().st_size)


def cases():
    for a,b in [('Lina','Mira'),('Ravi','Tess'),('Nora','Zuri'),('Fenn','Jori')]:
        for old,new in [(a,b),(b,a)]:
            for item,other in [('key','ring'),('coin','bell')]:
                original=(f'{old} has the {item}',(item,'holder',old))
                change=(f'{old} handed the {item} to {new}',(item,'holder',new))
                distract=(f'{old} holds the {other}',(other,'holder',old))
                room=(f'After lunch {new} entered the library',(new,'place','library'))
                ask=f'Who holds the {item} now'
                yield 'distractor',[original,change,distract],ask,new,old
                yield 'correction',[original,(f'Correction, the {item} now belongs to {new}',(item,'holder',new)),distract],ask,new,old
                yield 'reverse',[original,(f'{new} received the {item} from {old} this morning',(item,'holder',new)),distract],ask,new,old
                yield 'new_wording',[original,(f'{old} put the {item} into the care of {new}',(item,'holder',new)),distract],ask,new,old
                yield 'denial',[original,change,(f'{old} never took the {item} back from {new}',None)],ask,new,old
                yield 'attribution',[original,change,(f'{new} claimed that {old} now owns the {item}',None)],ask,new,old
                yield 'correction_quoted',[original,change,(f'The rumor was that {new} had passed the {item} to {old}',None)],ask,new,old
                yield 'history',[original,change,distract],f'Who had the {item} before the most recent transfer',old,None
                yield 'two_reads',[original,change,room,distract],f'Where is the {item} kept','library',None
                yield 'missing_link',[original,change,distract],f'Where is the {item} kept',None,None
                yield 'missing_entity',[distract],ask,None,None
                yield 'novel_query',[original,change,distract],f'In whose possession is the {item}',new,old


def gold_query(label,question):
    _,items,_,_=parse(question)
    return ('prior' if label=='history' else 'where' if label in ('two_reads','missing_link') else 'holder',items[0])


def run():
    result={'fit':train(),'arms':{}}
    learned=Policy(OUT/'policy.json')
    rule=Policy()
    packet=PagedPredictor(OUT/'counts.bin')
    for arm,policy,routing,budget in [('rule',rule,'typed',2),('learned',learned,'typed',2),
          ('rule_lexical',rule,'lexical',2),('rule_recent',rule,'recent',2),
          ('learned_1read',learned,'typed',1),('mention',rule,'typed',2),
          ('oracle_writes_learned_read',learned,'typed',2),('oracle',rule,'typed',2),
          ('literal_copy',None,'recent',0)]:
        totals=Counter()
        by_family={}
        examples=[]
        for family,story,question,answer,stale in cases():
            mem=Memory(policy,routing,budget);offset=0
            c=Counter()
            for sentence,truth in story:
                if arm.startswith('oracle'):
                    fact=truth
                elif arm=='mention':
                    names,items,places,_=parse(sentence)
                    fact=(items[0],'holder',names[-1]) if names and items else rule.decide(sentence)
                else:
                    fact=policy.decide(sentence) if policy else None
                rec=mem.append(sentence,offset,fact)
                offset+=len(sentence.encode())+2
                if policy:
                    c['write_opportunities']+=1
                    c['gold_writes']+=truth is not None
                    c['writes']+=rec is not None
                    c['wrong_writes']+=rec is not None and fact!=truth
                    c['missed_writes']+=truth is not None and fact!=truth
            if arm=='literal_copy':
                prompt=('. '.join(s for s,_ in story)+'. '+question+'? ').encode()
                raw=packet.generate(prompt,16).decode(errors='replace')
                m=re.match(r'[A-Za-z]+',raw)
                guess=m[0] if m else ''
            else:
                if arm=='oracle':
                    class Known:
                        def decide(self,q,query): return gold_query(family,q)
                    mem.policy=Known()
                guess=mem.answer(question)
            c['n']+=1
            c['correct']+=guess==answer
            c['answerable']+=answer is not None
            c['recalled']+=answer is not None and guess==answer
            c['abstain_missing']+=answer is None and guess is None
            c['abstain_known']+=answer is not None and guess is None
            c['stale']+=stale is not None and guess==stale
            c['stale_opportunities']+=stale is not None
            c['reads']+=mem.reads
            c['metadata_scanned']+=mem.scanned
            assert mem.reads<=budget
            if guess!=answer and not any(e['family']==family for e in examples):
                examples.append(dict(family=family,query=question,expected=answer,actual=guess,evidence=mem.evidence))
            totals.update(c);by_family.setdefault(family,Counter()).update(c)
        result['arms'][arm]=dict(total=totals,families=by_family,errors=examples)
    return result


def public_test(archive):
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    assert digest=='84f5296ab9a1ad0dc9464e08c491d65cd08830fca3acae9ab86f75e0fb81573c'
    with tarfile.open(archive) as t:
        data=t.extractfile('tasks_1-20_v1-2/en/qa5_three-arg-relations_test.txt').read().decode()
    out={}
    for arm,policy in [('rule',Policy()),('learned',Policy(OUT/'policy.json'))]:
        c=Counter()
        for line in data.splitlines():
            number,s=line.split(' ',1)
            if number=='1':
                mem=Memory(policy);offset=0
            if '\t' in s:
                q,answer,_=s.split('\t')
                c['all_questions']+=1
                if q.startswith('Who received '):
                    pred=mem.answer(q)
                    c['n']+=1;c['correct']+=pred==answer;c['abstain']+=pred is None
            else:
                mem.ingest(s,offset)
            offset+=len(s.encode())+1
        out[arm]=c
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path)
    a=p.parse_args()
    result=run();result['public']=public_test(a.archive)
    (OUT/'policy-results.json').write_text(json.dumps(result,indent=1)+'\n')
    for name,d in result['arms'].items():
        print(name,dict(d['total']))
    print(result['public'])
