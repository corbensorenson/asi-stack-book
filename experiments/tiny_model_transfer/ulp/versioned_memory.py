"""Bounded append-only fact versions with a replaceable read/write policy."""
import argparse
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
import re

from certified_counts import CertifiedPredictor

WORDS=re.compile(r"[A-Za-z]+")
ITEMS=set("key ring coin map cup apple milk football token bell pen bag".split())
PLACES=set("garden kitchen office hallway bedroom bathroom cellar attic library park".split())
NON_NAMES=set("who where which what was is did the a an at although actually according before after someone nobody no perhaps later meanwhile finally as contrary correction supposedly in when if first it for by then yesterday everyone word rumors rumor people".split())
BLOCK=set("not never might would if falsely claimed claims denied guessed rumored hoped perhaps supposedly whether according".split())
CLASSES=('skip','first','last','loc','holder','prior','where','person')


def parse(text):
    names=[]; items=[]; places=[]; tokens=[]
    for m in WORDS.finditer(text):
        word=m[0]; w=word.lower()
        if w in ITEMS:
            items.append(w); tokens.append('#')
        elif w in PLACES:
            places.append(w); tokens.append('$')
        elif word.istitle() and w not in NON_NAMES:
            names.append(word); tokens.append('@')
        else:
            tokens.append(w)
    return names,items,places,tokens


def features(tokens):
    return set(tokens) | {a+' '+b for a,b in zip(tokens,tokens[1:])}


class Policy:
    def __init__(self, weights=None):
        self.weights=json.loads(Path(weights).read_text()) if weights else None

    def decide(self,text,query=False):
        names,items,places,t=parse(text)
        w=set(t)
        action='skip'
        if self.weights:
            logits=self.weights['bias'].copy()
            for f in features(t):
                row=self.weights['rows'].get(f)
                if row:
                    for i,v in enumerate(row):
                        logits[i]+=v
            action=CLASSES[max(range(len(logits)),key=logits.__getitem__)]
        elif query:
            if items and w & {'before','previously','previous','prior','earlier'}:
                action='prior'
            elif items and w & {'who','whose','which'}:
                action='holder'
            elif 'where' in w:
                action='where' if items else 'person'
        elif not w & BLOCK:
            if items and names:
                if w & {'gave','handed','passed','transferred','sent'}:
                    action='last'
                elif w & {'has','holds','kept','owns','received','got','took','accepted','belongs'}:
                    action='first'
            elif names and places and w & {'in','at','entered','went','moved','visited'}:
                action='loc'
        if query:
            if action in ('holder','prior','where') and items:
                return action,items[0]
            if action=='person' and names:
                return action,names[0]
        else:
            if action in ('first','last') and names and items:
                return (items[0],'holder',names[0 if action=='first' else -1])
            if action=='loc' and names and places:
                return (names[0],'place',places[-1])
        return None


@dataclass(frozen=True)
class Record:
    entity:str
    relation:str
    value:str
    event:int
    start:int
    end:int
    source:str
    terms:frozenset


class Memory:
    def __init__(self,policy,route='typed',budget=2):
        self.policy=policy
        self.route=route
        self.budget=budget
        self.records=deque(maxlen=64)
        self.event=0
        self.reads=0
        self.scanned=0
        self.evidence=[]

    def append(self,text,start,fact):
        self.event+=1
        raw=text.encode()
        if not fact or len(raw)>256:
            return None
        record=Record(*fact,self.event,start,start+len(raw),text,
                      frozenset(w.lower() for w in WORDS.findall(text)))
        self.records.append(record)
        return record

    def ingest(self,text,start):
        return self.append(text,start,self.policy.decide(text))

    def fetch(self,key,question,version=0):
        if self.reads>=self.budget:
            return None
        rows=list(reversed(self.records))
        self.scanned+=len(rows)
        if self.route=='typed':
            rows=[r for r in rows if (r.entity,r.relation)==key]
        elif self.route=='lexical':
            terms=set(WORDS.findall(question.lower()))|{key[0].lower()}
            rows.sort(key=lambda r:len(terms&r.terms),reverse=True)
        if len(rows)<=version:
            return None
        r=rows[version]
        self.reads+=1
        self.evidence.append((r.event,r.start,r.end))
        return r.value if (r.entity,r.relation)==key else None

    def answer(self,question):
        self.reads=self.scanned=0
        self.evidence=[]
        route=self.policy.decide(question,True)
        if not route:
            return None
        op,key=route
        if op=='person':
            return self.fetch((key,'place'),question)
        who=self.fetch((key,'holder'),question,int(op=='prior'))
        if op=='where' and who:
            return self.fetch((who,'place'),question)
        return who


class Story:
    """Commit complete observed sentences; after a question offer an exact answer once."""
    def __init__(self,policy):
        self.memory=Memory(policy)
        self.tail=bytearray()
        self.position=0
        self.oversize=False
        self.pending=b''

    def feed(self,b):
        self.position+=1
        if self.pending:
            self.pending=self.pending[1:] if b==self.pending[0] else b''
        if b in b'.!?\n':
            if not self.oversize and self.tail:
                text=self.tail.decode('utf-8',errors='replace')
                if b==63:
                    ans=self.memory.answer(text)
                    self.pending=(' '+ans).encode() if ans else b''
                else:
                    self.memory.ingest(text,self.position-1-len(self.tail))
            self.tail.clear()
            self.oversize=False
        elif len(self.tail)<256:
            self.tail.append(b)
        else:
            self.oversize=True


def complete(model,story,prompt,count):
    for b in prompt:
        story.feed(b)
    raw=bytearray(prompt)
    for _ in range(count):
        n=(len(raw)-1)%64+1
        if story.pending:
            # 90% on the proposed byte always wins greedy decoding.
            b=story.pending[0]
        else:
            b=model.best_byte(bytes(raw[-256:]),raw[-n:])
        raw.append(b);story.feed(b)
    return bytes(raw[len(prompt):])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('packet',type=Path)
    p.add_argument('prompt')
    p.add_argument('--weights',type=Path)
    p.add_argument('--bytes',type=int,default=16)
    a=p.parse_args()
    print(a.prompt+complete(CertifiedPredictor(a.packet),Story(Policy(a.weights)),a.prompt.encode(),a.bytes).decode(errors='replace'))
