"""Independently check the reading edition against an immutable Pages input."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from distribution_trace import packed, require, sha

RAW = 'sources/source_inventory.json'
INVENTORY = 'products/evidence-registry/artifacts/'+RAW
REGISTRY = 'products/evidence-registry/manifest.json'
INSTALL = 'products/projection-install-manifest.json'


def check_records(before, after, catalogue, commit, roles):
    require(len(before) == len(after) == len(catalogue) == 701, 'Source count changed')
    expected = {}
    for a, b in zip(before, after):
        key = a['id']
        link = urlsplit(a['url'])
        row = catalogue[key]
        if (link.scheme != 'https' or link.hostname in {'drive.google.com','docs.google.com','chatgpt.com'}
                or key == 'field_of_god_ai_constitution'):
            if row['hosted']:
                url = '/papers/'+key+'.html'
                require(row['hosted'] == url, 'Hosted path mismatch')
                expected[key] = 'hosted manuscript'
            else:
                url = f'https://github.com/corbensorenson/asi-stack-book/blob/{commit}/sources/source_notes/{key}.md'
                expected[key] = 'source note'
            require(b == dict(a, url=url), 'Location or non-location field changed')
        else:
            require(a == b, 'Unreviewed change')
    require(expected == roles and len(expected) == 80, 'Missing or mislabeled substitution')


def check_products(receipt, manifest):
    rows = receipt['files']
    indexed = {'products/'+r['path'] for r in rows}
    require(len(indexed) == len(rows) and indexed == {
        k for k in manifest if k.startswith('products/') and k != INSTALL
    }, 'Incomplete product inventory')
    h = sha256()
    for r in rows:
        name = 'products/'+r['path']
        for prefix in ('', 'latest/'):
            require(manifest[prefix+name][:2] == [r['sha256'], r['size']], 'Stale file receipt')
        h.update(('{}\0{}\0{}\n'.format(r['path'], r['size'], r['sha256'])).encode())
    require(h.hexdigest() == receipt['payload_tree_sha256'], 'Wrong product tree')


def verify(folder):
    release, files, fetch = packed(folder)
    book = release['book']
    original = subprocess.check_output(['git', 'show', book+':'+RAW])
    before, after = json.loads(original), json.loads(fetch(INVENTORY))
    registry = json.loads(fetch(REGISTRY))
    entries = [entry for group in registry['groups'] for entry in group['entries']
               if entry['projection_path'] == 'artifacts/'+RAW]
    require(len(entries) == 1, 'Ambiguous inventory')
    entry = entries[0]
    products = json.loads(fetch(INSTALL))
    require(entry['publication_mode'] == products['delivery']['mode'] == 'reader_source_locations_v1'
            and entry['source_commit'] == products['delivery']['source_commit'] == book
            and entry['root_relative_paths'] is True, 'Unlabeled projection')
    require(entry['sha256'] == sha(fetch(INVENTORY)) != sha(original), 'Wrong delivered identity')
    status = json.loads(fetch('status/canonical-public-status.json'))
    require(entry['input_sha256'] == products['input_sha256'][RAW] == sha(original)
            == status['digests']['source_inventory_sha256'], 'Original identity lost')
    catalogue = {x['id']: x for x in json.loads(fetch('explore/sources.json'))['records']}
    roles = entry['url_roles']
    check_records(before, after, catalogue, book, roles)
    check_products(products, files)
    for key, role in roles.items():
        if role == 'hosted manuscript':
            require(fetch(catalogue[key]['hosted'][1:]), 'Missing manuscript')
    for name in (INVENTORY, REGISTRY, INSTALL, 'products/evidence-registry/index.html'):
        require(files[name][:2] == files['latest/'+name][:2], 'Divergent alias')
    require(b'Reader source inventory' in fetch('products/evidence-registry/index.html'), 'Missing disclosure')
    # Exercise independent failures, including a reintroduced live sharing URL.
    index = next(i for i,x in enumerate(before) if urlsplit(x['url']).hostname == 'docs.google.com')
    def negative(fn, *args):
        try:
            fn(*args)
        except ValueError:
            return
        raise ValueError('Invalid distribution accepted')
    for change in [before[index], dict(after[index], notes='changed'), dict(after[index], url='/papers/other.html')]:
        bad = list(after)
        bad[index] = change
        negative(check_records, before, bad, catalogue, book, roles)
    negative(check_records, before, after, catalogue, book, {})
    stale = deepcopy(products)
    stale['files'][0]['sha256'] = '0'*64
    negative(check_products, stale, files)
    negative(check_products, dict(products,files=products['files'][1:]), files)
    negative(check_products, dict(products,payload_tree_sha256='0'*64), files)
    print('Verified', len(after), 'records,', len(roles), 'location-only substitutions,',
          len(products['files']), 'products and aliases. Seven negative controls passed.')
    print('Input',sha(original),'delivery',entry['sha256'])


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
