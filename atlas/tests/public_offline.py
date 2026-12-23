"""Check scope, attribution, clean extraction, tampering and tools from disk."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from offline_pages import NOTICES, DATA


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def verify(dir):
    sums = (dir/'SHA256SUMS').read_text().splitlines()
    actual = [digest(f)+'  '+f.relative_to(dir).as_posix() for f in dir.rglob('*')
              if f.is_file() and f != dir/'SHA256SUMS']
    if sorted(sums) != sorted(actual):
        raise ValueError('Offline files changed')


def check(site):
    archive = site/'explore/offline/asi-stack.zip'
    assert digest(archive) in archive.with_name('index.html').read_text()
    catalog = json.loads((site/'agent/sections.json').read_bytes())
    data = {'agent/sections.json'}
    rendered = set()
    for volume in catalog['volumes']:
        data.update(s['file'] for s in volume['sections'])
        rendered.add('read/'+volume['id']+'.html')
    for pattern in DATA:
        data.update(f.relative_to(site).as_posix() for f in (site/'explore').glob(pattern))
    names = data | rendered | set(NOTICES) | {'index.html','README.txt','request.json','SHA256SUMS'}
    with tempfile.TemporaryDirectory() as tmp:
        with ZipFile(archive) as z:
            assert sorted(z.namelist()) == sorted('ASI-Stack/'+n for n in names)
            z.extractall(tmp)
        root = Path(tmp)/'ASI-Stack'
        verify(root)
        for name in data:
            assert (root/name).read_bytes() == (site/name).read_bytes()
        for name in NOTICES:
            assert (root/name).read_bytes() == (HERE.parents[1]/name).read_bytes()
        for v in catalog['volumes']:
            doc = (root/'read'/(v['id']+'.html')).read_text()
            assert all(f'id="{s["anchor"]}"' in doc for s in v['sections'])
        assert len(rendered)==142
        guide = (site/'explore/agents/index.html').read_text()
        for obsolete in ('authenticated connection', 'installed app', 'trusted offline copy', 'Download the Site reader'):
            assert obsolete not in guide
        for args in (['asi-is-a-stack-not-a-model#core-claim'],
                     ['--open','claim:governed-usefulness.held-out-local-policy-effect']):
            reply = subprocess.check_output([sys.executable,'-ISB','explore/lookup.py','.',*args], cwd=root)
            assert json.loads(reply)['queries'][0]['revision']==catalog['source_commit']
        subprocess.run(['node',HERE/'public_tools.cjs',root], check=True)
        subprocess.run(['node',HERE/'offline_browser.cjs',root], check=True)
        target = root/'agent/sections/asi-is-a-stack-not-a-model/core-claim.json'
        req = json.loads((root/'request.json').read_bytes())
        req['params'] = dict(name='passage',arguments=dict(id='asi-is-a-stack-not-a-model#core-claim'))
        target.write_bytes(target.read_bytes()+b' ')
        reply = subprocess.check_output(['node',root/'explore/research.cjs',root],input=json.dumps(req).encode())
        assert json.loads(reply)['result']['isError']
        try:
            verify(root)
        except ValueError:
            print('Offline scope, hashes and clean extraction verified. Both checks rejected changed text.')
        else:
            raise AssertionError('Tamper accepted')


if __name__=='__main__':
    if not __debug__:raise ValueError('Assertions must be enabled')
    check(Path(sys.argv[1]).resolve())
