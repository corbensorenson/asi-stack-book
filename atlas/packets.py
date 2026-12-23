"""Bind a quotation to the visible assessment and its named comparison."""
from hashlib import sha256
from html import escape
import json
from decisions import P4, QUESTIONS

# Only expose separately addressable counts for a named endpoint and arm.
COUNTS = {
    P4: ('safe and useful releases on authored tasks', [('key-assisted',9,16),('self-release',0,16)]),
    'scoped-git': ('authorized repairs accepted across matched paths', [('scoped Git',2,4),('governed',2,4)]),
    'crossed-receiver': ('withheld-primary cases verified', [('gateway',8,8),('caller',8,8)]),
}


def install(out, save, book, ui):
    for name in ('reviews','frontier'):
        data = json.loads((out/(name+'.json')).read_bytes())
        if data['book'] != book:
            raise ValueError(name)
        for row in data['records']:
            if not row.get('finding'):
                continue
            key = row['id']
            review = name == 'reviews'
            if review:
                path = 'decisions/'+key+'/'
                anchor = 'finding'
                test = QUESTIONS[key.split('.')[-1]][1]
            else:
                path = 'frontier/'
                anchor = key
                test = row.get('test',row['next'])
            page = (out/path/'index.html').read_text()
            text = row['finding']
            if escape(text) not in page.split('id="'+anchor+'"',1)[1] and text not in page.split('id="'+anchor+'"',1)[1]:
                raise ValueError('Check quote '+key)
            metric, counts = COUNTS.get(key,('No standalone rate approved. Cite the complete finding with its scope.',[]))
            packet = dict(schema='asi-stack/evidence-1',book=book,release=ui,id=key,
                source='/explore/'+path+'#'+anchor,record=row['source'],excerpt=text,
                study=row.get('event',key),population=row.get('population',row.get('recorded_scope','No sampled population.')),
                comparator=row.get('comparator','Candidate self-release' if key==P4 else 'No separate comparison authorized. See scope.'),
                metric=metric,arms=[dict(arm=a,numerator=n,denominator=d) for a,n,d in counts],
                disposition=row.get('decision',row['state']),boundary=row['limit'],
                counterevidence=row.get('rival',row['limit']),next=test,
                integrity=row.get('review_sha256') or sha256(text.encode()).hexdigest(),
                digest_of='assessment' if review else 'UTF-8 excerpt')
            file = out/('evidence-'+key+'.json')
            if file.exists() or len(json.dumps(packet).encode())>12000:
                raise ValueError(key)
            save(file,packet)
