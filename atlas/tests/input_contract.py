"""Exercise the current generator on source checkout, independent of the v4 archive."""
from pathlib import Path
import sys, json, hashlib, subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from edition import HERE, ROOT, read, sha, styles
aliases=read(HERE/'aliases.json')
assert styles(set(aliases.values()))==aliases
assert styles(set(aliases))=={v:k for k,v in aliases.items()}
assert styles(set(aliases)|set(aliases.values()))=={}
try:styles(set())
except ValueError:pass
else:raise AssertionError('absent stylesheet')
p=read(HERE/'p06.json')
assert p['schema']=='p06-routing/1' and sha(ROOT/'skills/asi-stack-reader/scripts/read_book.py')==p['client']
assert all(len(t)==3 for k in ['activities','rules','symptoms'] for t in p[k])
assert sha(ROOT/'assets/architecture/explorer.js')=='45b5b89ac8c05d481dfa02094c6e7b1656e0c85623f2931006c5b021d65344f2'
for folder in ['web','edge']:
    for script in (HERE/folder).glob('*.js'):
        subprocess.run(['node','--check',str(script)],check=True)
for script in HERE.glob('*.py'):
    compile(script.read_bytes(),str(script),'exec')
print('Current contracts, scripts and both CSS directions verified')

from edition import compatibility, compatibility_bytes
book='f'*40
leaf='agent/sections/unit-19/architecture-tournaments-need-full-costs.json'
compact=leaf.replace('/sections/','/compact/')
sample={'source_commit':book,'url':'/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#architecture-tournaments-need-full-costs'}
assert compatibility({*aliases,leaf})[compact]==leaf
assert compact not in compatibility({*aliases,compact,leaf})
assert json.loads(compatibility_bytes(compact,json.dumps(sample),book))==dict(sample,subsections=[])
for mutation in [dict(source_commit='0'*40),dict(url=sample['url']+'-other'),dict(subsections=['obsolete'])]:
    try:compatibility_bytes(compact,json.dumps({**sample,**mutation}),book)
    except ValueError:pass
    else:raise AssertionError(mutation)
try:compatibility(set(aliases))
except ValueError:pass
else:raise AssertionError('absent leaf')
print('Existing compact export respected. Missing section, wrong revision, wrong anchor and stale children rejected.')
