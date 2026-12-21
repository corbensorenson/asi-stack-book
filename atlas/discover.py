"""Compile browser routing data from the reviewed, public P06 client."""
import hashlib
from pathlib import Path
from html import escape as esc
from urllib.parse import quote

def records(src,out,volumes,models,read,save,book):
    path=src/'products/evidence-registry/read_book.py'
    contract=read(Path(__file__).with_name('p06.json'))
    if contract['schema']!='p06-routing/1' or hashlib.sha256(path.read_bytes()).hexdigest()!=contract['client']:
        raise ValueError('Unreviewed P06 client. Reconcile the versioned routing export.')
    lib=read(src/'agent-index.json')['investigations']
    special,groups=contract['rules'],contract['groups']
    if not groups or not all(isinstance(x,str) for x in groups):
        raise ValueError('Missing synonym groups')
    if not all(len(row)==3 and all(isinstance(x,str) and x for x in row) for k in ('rules','activities','symptoms') for row in contract[k]):
        raise ValueError('Malformed P06 routing export')
    anchors={k for k,*_ in (*special,*contract['activities'],*contract['symptoms'])}
    quick=[];allrows=[]
    for v in volumes:
        target='/'+v['path']
        row=[v['id'],v['title'],target,'Reader' if v['id'].startswith('unit-') else 'Chapter','']
        (quick if row[3]=='Reader' else allrows).append(row)
        for s in v['sections']:
            k=s['anchor']
            r=[v['id']+'#'+k,s['heading'],target+'#'+k,'Passage',v['title']]
            allrows.append(r)
            if k in anchors:quick.append([k,*r[1:]])
    for m in models['models']:
        quick.append([m['id'],m['id'].split('/')[-1],'/architecture/?v=2&a='+quote(m['id'],safe='')+'&b='+quote('google/gemma-3-12b-pt' if m['id']=='google/gemma-4-12B-it' else 'google/gemma-4-12B-it',safe='')+'&tokens=8192&retention=bounded#compare','Model',m['family']])
    save(out/'seek.json',dict(book=book,lessons=lib['lessons'],groups=groups,rules=special,symptoms=contract['symptoms'],activities=contract['activities'],quick=quick))
    return allrows
