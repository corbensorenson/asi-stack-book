"""Give named disclosures in a passage a stable, optional entry point."""
from collections import Counter, defaultdict
from hashlib import sha256
from html import escape
from html.parser import HTMLParser


class Disclosures(HTMLParser):
    def __init__(self, doc):
        super().__init__()
        self.sections=[]
        self.children=defaultdict(list)
        self.depth=0
        self.start=None
        self.label=None
        self.targets=defaultdict(list)
        self.patches=[]
        self.headings={}
        self.worked=set()
        self.used=set()
        if '<details>' in doc:
            self.feed(doc)
            self.close()
            # Repeated captions under one heading give no clue which to open.
            for anchor,notes in list(self.targets.items()):
                counts=Counter(label for label,key in notes)
                unique=[entry for entry in notes if counts[entry[0]]==1]
                if len(unique)!=len(notes):self.headings.pop(anchor,None)
                if unique:self.targets[anchor]=unique
                else:del self.targets[anchor]

            # A worked view belongs to this exact heading. Never infer one
            # from child exercises or open generic reference material.
            for anchor,notes in self.targets.items():
                if anchor not in self.headings or anchor+'--worked' in self.used:continue
                if len(notes)>3 or any(label.lower() in
                    ('full lifecycle reference','open the field-level contract','hint') for label,_ in notes):continue
                self.worked.add(anchor)

    def links(self,anchor):
        # An introductory section can own a short worked subsection.
        # Don't turn a chapter heading into a directory of unrelated answers.
        direct=self.targets.get(anchor,[])
        if direct:return direct
        children=self.children.get(anchor,[])
        if len(children)>3:return []
        notes=[note for key in children for note in self.targets.get(key,[])]
        return notes if len({label for label,_ in notes})==len(notes)<=3 else []

    def handle_starttag(self, tag, attrs):
        attributes=dict(attrs)
        if 'id' in attributes:self.used.add(attributes['id'])
        if tag in ('h1','h2','h3','h4','h5','h6') and self.sections and not self.depth:
            anchor=self.sections[-1]
            if anchor and attributes.get('data-anchor-id')==anchor and 'id' not in attributes:
                self.headings[anchor]=self.getpos()
        if tag=='section':
            section=dict(attrs).get('id')
            if section and self.sections:self.children[self.sections[-1]].append(section)
            self.sections.append(section)
        if tag=='details':
            # Leave controls with their own IDs, classes or open state alone.
            if not self.depth and self.sections and self.sections[-1] and self.get_starttag_text()=='<details>':
                self.start=self.getpos()
            self.depth+=1
        if tag=='summary' and self.start and self.depth==1:
            self.label=[]

    def handle_data(self,text):
        if self.label is not None:
            self.label.append(text)

    def handle_endtag(self,tag):
        if tag=='summary' and self.label is not None:
            label=' '.join(''.join(self.label).split())
            if label:
                anchor=self.sections[-1]
                code=sha256((anchor+'\n'+label).encode()).hexdigest()[:12]
                key='note-'+code
                n=1
                while key in self.used:
                    n+=1
                    key=f'note-{code}-{n}'
                self.used.add(key)
                self.targets[anchor].append((label,key))
                self.patches.append((*self.start,key))
            self.label=None
            self.start=None
        elif tag=='details':
            self.depth-=1
            if not self.depth:self.start=None
        elif tag=='section' and self.sections:
            self.sections.pop()

    def bind(self,doc):
        if not self.patches:return doc
        lines=doc.split('\n')
        patches=list(self.patches)
        patches.extend((*self.headings[anchor],anchor+'--worked') for anchor in self.worked)
        for line,col,key in sorted(patches,reverse=True):
            s=lines[line-1]
            if key.endswith('--worked'):
                if not s.startswith('<h',col):raise ValueError('Unbound heading '+key)
                lines[line-1]=s[:col+3]+' id="'+escape(key)+'" data-worked=""'+s[col+3:]
                continue
            if not s.startswith('<details>',col) or 'id="'+key+'"' in doc:
                raise ValueError('Ambiguous disclosure target '+key)
            lines[line-1]=s[:col]+'<details id="'+key+'">'+s[col+9:]
        return '\n'.join(lines)
