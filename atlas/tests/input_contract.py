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
