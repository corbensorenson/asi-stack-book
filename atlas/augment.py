"""Deployment-only adapters for the authenticated and disconnected editions."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re


class PaperFigures:
    """Give the rendered figures their own descriptions without rewriting the papers."""

    def __init__(self, src):
        self.src = src / 'papers'
        self.pending = json.loads(Path(__file__).with_name('paper-figures.json').read_bytes())

    def describe(self, page, document):
        def replace(match):
            tag = match.group()
            if re.search(r'\salt\s*=', tag, re.I):
                return tag
            source = re.search(r'\ssrc="([^"]+)"', tag)
            path = source[1] if source else ''
            item = self.pending.pop(path, None)
            if not item or not path.startswith('assets/' + Path(page).stem + '/'):
                raise ValueError('Review missing or repeated paper figure on ' + page)
            if sha256((self.src / path).read_bytes()).hexdigest() != item['sha256']:
                raise ValueError('Review description for changed figure ' + path)
            alt = item['alt'].strip()
            if not alt:
                raise ValueError('Missing description for ' + path)
            return tag.replace('<img ', '<img alt="' + escape(alt) + '" ', 1)

        return re.sub(r'<img [^>]*>', replace, document)

    def finish(self):
        if self.pending:
            raise ValueError('Unused paper descriptions: ' + ', '.join(self.pending))



def tabsets(src,dest):
    # Retain the installed upstream libraries. Redirect only their entry scripts.
    for script in src.rglob('quarto-html/quarto.js'):
        route=script.relative_to(src)
        if route.parts[0]=='latest':continue
        code=script.read_text()
        if './tabsets/tabsets.js' not in code:continue
        code=code.replace('throttle(() => {\n        layoutMarginEls();','throttle(() => {\n        requestAnimationFrame(layoutMarginEls);')
        tabs=(script.parent/'tabsets/tabsets.js').read_text()
        prelude="""// Denied storage disables only persistence of the selected tab.
const localStorage={
  getItem(k){try{return window.localStorage.getItem(k)}catch{return null}},
  setItem(k,v){try{window.localStorage.setItem(k,v)}catch{}}
};
"""
        for prefix in ['','latest']:
            folder=dest/prefix/route.parent
            (folder/'atlas-quarto.js').write_text(code.replace('./tabsets/tabsets.js','./tabsets/atlas-tabs.js'))
            (folder/'tabsets/atlas-tabs.js').write_text(prelude+tabs.replace('return JSON.parse(data);','try{return JSON.parse(data)||{}}catch{return {}}'))
