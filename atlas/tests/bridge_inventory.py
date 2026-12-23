"""Verify the complete retained Pages compatibility plan without creating a public site."""
import csv
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import quote
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cutover import move, SITE


class Anchors(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.values = set()
        self.feed(body.decode())
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and (key == 'id' or (tag == 'a' and key == 'name')):
                self.values.add(value)


def plan(bundle, site, release, output):
    source = (bundle/'tested-site-bundle.json').read_bytes()
    candidate = json.loads((release/'candidate.json').read_bytes())
    assert sha256(source).hexdigest() == candidate['book_pin']
    assert json.loads(source)['source_commit'] == candidate['book']
    manifest = (site/'explore/manifest.json').read_bytes()
    assert sha256(manifest).hexdigest() == candidate['manifest']
    entries = json.loads(manifest)['files']
    with (release/'migration/bridge.csv').open() as ledger:
        rows = list(csv.DictReader(ledger))
    routes = {x['path']: x for x in rows}
    files = json.loads(source)['site']['files']
    assert len(routes) == len(rows) == len(files)
    assert set(routes) == {f['path'] for f in files}
    moves = []
    preserved = 0
    for f in files:
        name = f['path']
        row = routes[name]
        before = (bundle/'site'/name).read_bytes()
        after = (site/name).read_bytes()
        assert sha256(before).hexdigest() == row['source_sha256'] == f['sha256']
        assert sha256(after).hexdigest() == row['new_edition_sha256'] == entries[name][0]
        if not name.endswith('.html') or name.removeprefix('latest/').startswith('versions/'):
            assert row['action'] == 'keep_bytes'
            assert row['tested_payload_sha256'] == f['sha256']
            continue
        assert row['action'] == 'human'
        stub = move(name)
        assert sha256(stub.encode()).hexdigest() == row['tested_payload_sha256']
        original = Anchors(before).values
        updated = Anchors(after).values
        if original - updated:
            raise ValueError((name, sorted(original-updated)[:3]))
        preserved += len(original)
        anchor = quote(min(original, default='external bookmark'), safe='')
        target = SITE + quote(name, safe='/')
        assert f'id="book" href="{target}"' in stub
        moves.append(dict(path=quote(name, safe='/'), anchor=anchor, stub=stub))
    with output.open('x') as stream:
        json.dump(moves, stream)
    print(len(files)-len(moves), 'original resources retained by digest,', len(moves), 'moves,',
          preserved, 'distinct original anchors per page preserved across all moves')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    plan(*map(Path, sys.argv[1:]))
