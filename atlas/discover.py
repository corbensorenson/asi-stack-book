"""Compile browser routing data from the reviewed, public P06 client."""
import ast,runpy
from html import escape as esc
from urllib.parse import quote

def records(src,out,volumes,models,read,save,book):
    path=src/'products/evidence-registry/read_book.py'
    client=runpy.run_path(str(path))
    defs={n.name:n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.FunctionDef)}
    groups=next(ast.literal_eval(n.iter) for n in ast.walk(defs['terms_for']) if isinstance(n,ast.For))
    rules=next(ast.literal_eval(n.value) for n in ast.walk(defs['investigate']) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='rules')
    lib=read(src/'agent-index.json')['investigations']
    special=rules+(('notice-budget','approval approvals signoff authority','fixed strategy policy fitted freeze'),
                   ('notice-skill','paid purchase label priced observations','worlds distinguish distinguishable strategies information'),
                   ('editor-test','walking transfer minimum','rule patch threshold solver'),
                   ('parameter-history','blocks layers retention evict eviction','conversation second keep fit cache'),
                   ('parameter-history','gemma','12b 12 comparison same'))
    # Additional intervention pairs after the first independent wording check.
    special+=(
        ('five-paths','exercise practice beginner','offline laptop local network'),
        ('notice-skill','approvals label reviewer','afford uncertain money priority'),
        ('notice-budget','refusals decline declining','customer answers accuracy error'),
        ('notice-budget','notices approval approver','strategy policy fit fitted'),
    )
    anchors={k for k,*_ in (*special,*client['ACTIVITIES'],*client['SYMPTOMS'])}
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
    save(out/'seek.json',dict(book=book,lessons=lib['lessons'],groups=groups,rules=special,symptoms=client['SYMPTOMS'],activities=client['ACTIVITIES'],quick=quick))
    return allrows
