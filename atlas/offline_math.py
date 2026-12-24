"""Render published TeX as native MathML with an exact TeX annotation."""
import html
import json
import re
import subprocess
import shutil
import tempfile
from pathlib import Path

EQUATION = re.compile(r'<span class="math (inline|display)">(.*?)</span>',re.S)


def equations(src):
    formulas={}
    for path in sorted(src.rglob('*.html')):
        if path.relative_to(src).parts[0]=='latest':continue
        for match in EQUATION.finditer(path.read_text()):
            formulas[match[0]]=(match[1],html.unescape(match[2][2:-2]))
    if not formulas:return {}
    def pandoc(args,data):
        # The Quarto launcher can drop chunks of large piped output even
        # when the process exits successfully. Keep both streams on disk.
        command = ['pandoc'] if shutil.which('pandoc') else ['quarto','pandoc']
        with tempfile.TemporaryDirectory(prefix='asi-math-') as temp:
            source = Path(temp)/'input'
            target = Path(temp)/'output'
            source.write_bytes(data)
            subprocess.run([*command,*args,'--output',str(target),str(source)],
                           check=True,timeout=80,stdout=subprocess.DEVNULL)
            return target.read_bytes()
    doc=json.loads(pandoc(['-f','markdown','-t','json'],b''))
    def display(mode,text):
        # Two manuscripts double-escaped every command. Preserve the source in the annotation.
        if mode=='inline' and text.startswith('\\\\') and '\\' not in text.replace('\\\\',''):
            return text.replace('\\\\','\\')
        # Pandoc rejects the old declaration form. Keep the author's exact
        # input in the TeX annotation when using the equivalent math alphabet.
        return text.replace(r"{\rm twin}",r"{\mathrm{twin}}")
    doc['blocks']=[dict(t='Para',c=[dict(t='Math',c=[dict(t=mode.title()+'Math'),display(mode,text)])]) for mode,text in formulas.values()]
    raw=pandoc(['-f','json','-t','html5','--mathml','--wrap=none'],json.dumps(doc).encode()).decode()
    rows=re.findall('<p>(.*?)</p>',raw,re.S)
    if len(rows)!=len(formulas):
        raise ValueError(f'Expected {len(formulas)} formula rows, got {len(rows)}')
    result={}
    for key,row in zip(formulas,rows):
        if not row.startswith('<math ') or not row.endswith('</math>'):continue
        kind,text=formulas[key]
        if not text.strip():continue
        annotation=re.search(r'<annotation [^>]+>(.*?)</annotation>',row,re.S)
        if not annotation or html.unescape(annotation[1])!=display(kind,text):
            raise ValueError(f'MathML source mismatch at equation {len(result)+1}')
        if display(kind,text)!=text:
            row=re.sub('(<annotation [^>]+>).*?(</annotation>)',lambda m:m[1]+html.escape(text)+m[2],row,flags=re.S)
        access=' tabindex="0" role="group" aria-label="Equation. Scroll for the full expression."' if kind=='display' else ''
        result[key]=f'<span class="math {kind}"{access}>{row}</span>'
    print('Native MathML',len(result),'of',len(formulas),'distinct expressions. Remaining TeX kept verbatim.',flush=True)
    return result


def render(doc,table):
    doc=re.sub(r'<script [^>]*src="https://(?:cdnjs.cloudflare.com/polyfill/v3/polyfill.min.js\?features=es6|cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml-full.js)"[^>]*></script>', '',doc)
    # Some Quarto inputs already contain native inline MathML without a
    # scroll container. Wrap those before expanding any new equations.
    doc=re.sub(r'(?<!class="math inline">)(<math display="inline".*?</math>)',
               r'<span class="math inline">\1</span>',doc,flags=re.S)
    pair=r'<script src="([^"]*quarto-diagram/mermaid.min.js)"></script>\s*<script src="[^"]*quarto-diagram/mermaid-init.js"></script>'
    doc=re.sub(pair, r'<script defer src="/explore/diagrams.js" data-runtime="\1"></script>',doc)
    doc=re.sub(r'<script src="([^"]*quarto-diagram/mermaid[^"]*)"', r'<script defer fetchpriority="low" src="\1"', doc)
    return EQUATION.sub(lambda m:table.get(m[0],m[0]),doc)


def styles(src,out):
    names=set()
    for sheet in sorted(src.rglob('bootstrap-*.min.css')):
        if sheet.relative_to(src).parts[0]=='latest':continue
        raw=sheet.read_text()
        clean=re.sub(r'@import\s*"https://fonts\.googleapis\.com/[^"]+"\s*;', '',raw)
        if 'fonts.googleapis.com' in clean or clean[clean.index('*/')+2:].lstrip()[:6]!=':root,':
            raise ValueError('Review imported fonts and Bootstrap root declaration')
        if clean==raw:continue
        if re.search(r'url\((?!["\']?data:)',clean):raise ValueError('Review relative stylesheet URLs')
        names.add(sheet.name)
        (out/sheet.name).write_text(clean)
    return names
