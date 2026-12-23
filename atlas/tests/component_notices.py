"""Check the delivered reader component inventory and its notices offline.

Run against a restored or built Site. A match establishes byte identity and
notice presence only. It does not authorize public distribution.
"""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys


def require(value, reason):
    if not value:
        raise ValueError(reason)


def assets(files):
    groups = defaultdict(set)
    for path, entry in files.items():
        key = path.removeprefix('latest/')
        if '/site_libs/' in '/' + key or key.startswith(
                ('explore/fonts/', 'explore/bootstrap-', 'explore/render-diagrams.js')):
            groups[entry[0]].add(key)
    return {key: sorted(paths) for key, paths in groups.items()}


def validate(site):
    ledger = json.loads(Path(__file__).resolve().parents[1].joinpath('component-notices.json').read_bytes())
    files = json.loads((site/'explore/manifest.json').read_bytes())['files']
    def verified(path):
        raw = (site/path).read_bytes()
        require(sha256(raw).hexdigest() == files[path][0], 'changed asset ' + path)
        return raw
    text = verified('explore/software-notices.txt').decode()
    about = verified('explore/about/index.html').decode()
    require('version 2.3.0' in about and 'creativecommons.org/licenses/by/4.0/' in about,
            'missing figure attribution')
    for path, digest in ledger['figures_v2_3_0'].items():
        require(files[path][0] == digest and f'href="/{path}"' in about, 'recheck figure ' + path)
        verified(path)
    for file in ('software-notices.txt', 'fonts/licenses.txt'):
        require('href="/explore/' + file + '"' in about, 'missing link ' + file)
    rows = ledger['assets']
    current = assets(files)
    require(current == {h: entry['paths'] for h, entry in rows.items()},
            'Component inventory changed. Review the new or removed assets and their terms.')
    for names in current.values():
        for name in names:
            verified(name)
            if 'latest/' + name in files:
                verified('latest/' + name)
    notices = ledger['notices']
    require(set(notices) | {'fonts'} == {v['component'] for v in rows.values()}, 'missing component')
    blocks = text.split('\n' + '-'*65 + '\n')[1:]
    require(len(blocks) == len(notices), 'incorrect number of licenses')
    for name, item in notices.items():
        matches = [b.split('\n', 2) for b in blocks if b.split('\n', 2)[1] == item['origin']]
        require(len(matches) == 1, 'missing or duplicated notice ' + name)
        title, _, body = matches[0]
        require(title.endswith(' ' + item['version']) and
                sha256(body.strip().encode()).hexdigest() == item['notice_sha256'],
                'wrong version or license text ' + name)
    return len(current), sum(map(len, current.values())), len(notices)


if __name__ == '__main__':
    print('%d distinct component payloads, %d paths and %d software notices verified' %
          validate(Path(sys.argv[1])))
