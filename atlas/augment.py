"""Deployment-only adapters for the authenticated and disconnected editions."""
from pathlib import Path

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
