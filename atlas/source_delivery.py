"""Build a reader-facing inventory without changing any canonical evidence input."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

import library

BASE = 'products/evidence-registry/'
CANONICAL = 'sources/source_inventory.json'
INVENTORY = BASE+'artifacts/'+CANONICAL
REGISTRY = BASE+'manifest.json'
INSTALL = 'products/projection-install-manifest.json'
INDEX = BASE+'index.html'
ORIGINAL = '3712e15cedf7dfa5a93781e3ec9405b2611f016bf54cbd70a2efdabe98ecd8b4'
SHARING = {'chatgpt.com', 'docs.google.com', 'drive.google.com'}
MODE = 'reader_source_locations_v1'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def project(raw, catalogue, book):
    check(digest(raw) == ORIGINAL, 'Review changed source inventory before distribution')
    sources = json.loads(raw)
    records = {r['id']: r for r in catalogue['records']}
    check(catalogue['book'] == book and len(sources) == len(records) == len(catalogue['records'])
          and set(records) == {r['id'] for r in sources}, 'Source records do not reconcile')
    changes = {}
    for source in sources:
        key = source['id']
        record = records[key]
        link = urlsplit(source['url'])
        if link.hostname in SHARING or link.scheme in ('local-project', 'local-source') or key == library.MISSING:
            if record['hosted']:
                check(record['hosted'] == '/papers/'+key+'.html', 'Unexpected manuscript destination')
                source['url'] = record['hosted']
                changes[key] = 'hosted manuscript'
            else:
                check(record['status'] == 'Registered reference', 'Unreviewed source class')
                source['url'] = library.note_url(key, book)
                changes[key] = 'source note'
    check(Counter(changes.values()) == {'hosted manuscript': 59, 'source note': 21},
          'Recheck changed source locations')
    return encode(sources), changes


def label(doc):
    before = ('<a href="artifacts/sources/source_inventory.json">Machine inventory</a></h3>'
              '<p class="meta"><code>sources/source_inventory.json</code><br>content_addressed_snapshot</p>')
    check(doc.count(before) == 1, 'Review machine inventory description')
    after = ('<a href="artifacts/sources/source_inventory.json">Reader source inventory</a></h3>'
             '<p>All 701 records are here. For 59 manuscripts the URL points to the copy in this edition. '
             'For 21 other records it points to the book’s notes about the source. '
             'A note summarizes a source and cannot substitute for checking the original.</p>'
             '<p>Resolve paths beginning with / from the site root. The '
             '<a href="manifest.json">registry manifest</a> lists the changed locations and '
             'distinguishes the original input checksum from this download’s checksum.</p>')
    return doc.replace(before, after)


def tree(rows):
    h = hashlib.sha256()
    for row in rows:
        h.update(f"{row['path']}\0{row['size']}\0{row['sha256']}\n".encode())
    return h.hexdigest()


def outputs(src, root, book, base='/'):
    """Compute after presentation changes. Include explicit transport metadata for the Site."""
    raw = (src/INVENTORY).read_bytes()
    data, roles = project(raw, json.loads((root/'explore/sources.json').read_bytes()), book)
    if base != '/':
        projected=json.loads(data)
        for source in projected:
            if source['id'] in roles:
                source['url']=base+source['url'].lstrip('/')
        data=encode(projected)
    registry = json.loads((src/REGISTRY).read_bytes())
    entries = [r for group in registry['groups'] for r in group['entries']
               if r['canonical_path'] == CANONICAL]
    check(len(entries) == 1, 'Missing or repeated source inventory')
    item = entries[0]
    check(item['sha256'] == ORIGINAL and item['projection_path'] == 'artifacts/'+CANONICAL
          and item['publication_mode'] == 'content_addressed_snapshot', 'Changed upstream record')
    item.update(label='Reader source inventory', publication_mode=MODE, sha256=digest(data),
                input_sha256=ORIGINAL, url_roles=roles, source_commit=book,
                root_relative_paths=True)
    result = {INVENTORY: data, REGISTRY: encode(registry)}
    receipt = json.loads((src/INSTALL).read_bytes())
    check(receipt['input_sha256'][CANONICAL] == ORIGINAL and
          receipt['payload_tree_sha256'] == tree(receipt['files']), 'Invalid product inputs')
    receipt['delivery'] = dict(mode=MODE, source_commit=book,
                               original_tree_sha256=receipt['payload_tree_sha256'])
    for row in receipt['files']:
        name = 'products/'+row['path']
        check('..' not in Path(name).parts and name != INSTALL, 'Invalid receipt path')
        payload = result[name] if name in result else (root/name).read_bytes()
        if name not in result and not name.endswith('.html'):
            check(digest(payload) == row['sha256'], 'Unexpected product change: '+name)
        row.update(size=len(payload), sha256=digest(payload))
    receipt['payload_tree_sha256'] = tree(receipt['files'])
    result[INSTALL] = encode(receipt)
    import portable
    result.update(portable.discovery(src))
    return result


def install(src, root, book, base='/'):
    for prefix in ('', 'latest/'):
        index = root/prefix/INDEX
        index.write_text(label(index.read_text()))
    for name, data in outputs(src, root, book, base).items():
        for prefix in ('', 'latest/'):
            (root/prefix/name).write_bytes(data)
