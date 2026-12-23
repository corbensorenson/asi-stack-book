"""Offline release inventory. Identify identical bytes and review needs, never grant rights."""
import base64
import collections
import csv
import gzip
import hashlib
import html
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from urllib.parse import unquote_to_bytes, urlsplit
import zipfile

TAG = 'e27661166e9105f37cb36d63b15795f80715ca24'  # v2.3.0
DATA = re.compile(rb'data:([-\w.+]+/[-\w.+]+(?:;[-\w=.+]+)*),', re.I)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args])


def tree(commit):
    require(re.fullmatch('[a-f0-9]{40}', commit), 'Invalid revision')
    result = collections.defaultdict(list)
    for item in git('ls-tree', '-rz', commit).decode().split('\0'):
        if item:
            header, path = item.split('\t', 1)
            _, kind, oid = header.split()
            if kind == 'blob':
                result[oid].append(path)
    return result


def rows(path, fields, values):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(fields.split())
        writer.writerows(values)


def members(name, raw, depth=0):
    require(depth <= 4, 'Excess nesting')
    yield name, raw
    if raw.startswith(b'PK\x03\x04'):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            require(len(set(z.namelist())) == len(z.namelist()), 'Duplicate member')
            for info in z.infolist():
                key = PurePosixPath(info.filename)
                require(not key.is_absolute() and '..' not in key.parts and '!' not in info.filename,
                        'Unsafe archive path')
                if not info.is_dir():
                    yield from members(name+'!'+info.filename, z.read(info), depth+1)
    elif name.endswith('.gz'):
        yield from members(name+'!'+PurePosixPath(name.split('!')[-1]).stem, gzip.decompress(raw), depth+1)


def embedded(raw):
    """Static literals in this edition. Keep runtime templates distinct from content."""
    for m in DATA.finditer(raw):
        kind = m[1].lower()
        start = m.end()
        if kind.endswith(b';base64'):
            if raw.startswith(b'${', start):
                yield m.start(), 'runtime template', None
                continue
            end = re.compile(rb'[a-zA-Z0-9+/=]+').match(raw, start)
            require(end and raw[end.end():end.end()+1] in (b'"', b"'", b')'), 'Unknown base64 boundary')
            data = base64.b64decode(end[0], validate=True)
        else:
            quote = raw[m.start()-1:m.start()]
            require(quote in (b'"', b"'"), 'Unquoted data')
            data = unquote_to_bytes(raw[start:raw.index(quote, start)])
        yield m.start(), kind.decode(), data


def packed(folder):
    store = folder/'objects'
    def verified(path, digest):
        b = path.read_bytes()
        require(sha(b) == digest, 'Wrong release object')
        return b
    candidate = json.loads(verified(folder/'candidate.json', (folder/'descriptor').read_text().strip()))
    edition = json.loads(verified(store/'edition.json', candidate['directory']))
    require((edition['book'], edition['id'], edition['blocks']) ==
            (candidate['book'], candidate['manifest'], candidate['objects']), 'Wrong edition')
    for key in edition['blocks']:
        require(re.fullmatch('[a-f0-9]{64}', key), 'Invalid object key')
        verified(store/key, key)
    def fetch(name):
        n, offset, size, _, expected = edition['files'][name.removeprefix('latest/')]
        with (store/edition['blocks'][n]).open('rb') as f:
            f.seek(offset)
            data = gzip.decompress(f.read(size))
        require(sha(data) == expected, 'Asset mismatch')
        return data
    name = 'explore/manifest.json'
    raw = fetch(name)
    require(sha(raw) == edition['id'], 'Manifest mismatch')
    manifest = json.loads(raw)
    files = manifest['files']
    require(name not in files and manifest['release']['source_commit'] == candidate['book'], 'Book mismatch')
    files[name] = [sha(raw), len(raw), edition['files'][name][3], 'generator']
    require({k.removeprefix('latest/') for k in files} == set(edition['files']), 'Route mismatch')
    for key, (digest, _, mime, _) in files.items():
        require(edition['files'][key.removeprefix('latest/')][-2:] == [mime, digest], 'Alias mismatch')
    return candidate, files, fetch


def reconcile(ledger, seen):
    with ledger.open() as f:
        for row in csv.DictReader(f):
            require(seen.pop(row['path'], None) == (row['digest'], int(row['size'])),
                    'Unexpected, changed or repeated delivery')
    require(not seen, 'Missing delivery')



def check_catalogue(out, fetch, sources, catalogue, book):
    from functools import lru_cache

    @lru_cache(maxsize=128)
    def page(name):
        return fetch(name.lstrip('/')).decode('utf-8')

    def hrefs(body):
        return {html.unescape(x) for x in re.findall(r'href="([^"]+)"', body)}

    def addresses(body):
        return {html.unescape(x) for x in re.findall(r' data-reference="([^"]+)"',body)}

    appendices = [addresses(page('appendices/'+name+'.html'))
                  for name in ('A_source_matrix', 'G_corben_source_corpus')]
    records, assignments = [], []
    for r in catalogue:
        key = r['id']
        path, anchor = r['path'].split('#')
        source = sources[key]
        require(anchor == 'source-'+key and source['title'] == r['title'], 'Wrong source identity')
        head = '<article id="'+anchor+'">'
        body = page(path)
        require(body.count(head) == 1, 'Missing or repeated source')
        article = body.split(head, 1)[1].split('</article>', 1)[0]
        links = hrefs(article)
        require(r['title'] in html.unescape(article) and r['credit'] in html.unescape(article),
                'Missing credit')
        citations = [x.split(',', 1)[1] for x in links if x.startswith('data:text/plain;charset=utf-8,')]
        cite = ' · '.join(filter(None, (r['credit'], r['title'], r['year'], r['version'],
                            r['original'] or r['doi'] or r['arxiv'] or r['hosted'], key, book)))
        require(len(citations) == 1 and unquote_to_bytes(citations[0]) == cite.encode(),
                'Wrong downloadable citation')
        if r['hosted']:
            require(r['hosted'] in links and page(r['hosted']), 'Missing hosted manuscript')
        if r['original']:
            require(r['original'] in addresses(article) and r['original'] not in links, 'Missing inert citation '+key)
        url = source['url']
        parsed = urlsplit(url)
        provider = parsed.hostname if parsed.scheme in ('http', 'https') else 'local record'
        review = 'retain reference and check incorporated material'
        if provider in {'docs.google.com', 'drive.google.com', 'chatgpt.com'}:
            review = 'confirm audience for document or conversation link'
        elif r['hosted']:
            review = 'retain manuscript credit and check incorporated material'
        elif r['status'] == 'Registered reference':
            review = 'retain internal assignments and verify original attribution'
        records.append((key, r['status'], r['credit'] != 'Unspecified', provider, r['path'],
                        len(r['uses']), bool(r['original']), bool(r['hosted']),
                        *(url in links for links in appendices), sha(cite.encode()), review))
        for u in r['uses']:
            require(len(u['passages']) == len(u['packets']), 'Missing paired packet')
            for target in [u['url'], u['bibliography'], *u['passages']]:
                require(target in links, 'Missing reader link')
                name, _, fragment = target.partition('#')
                text = page(name)
                require(text and (not fragment or 'id="'+fragment+'"' in text), 'Missing reader destination')
            for packet in u['packets']:
                require(json.loads(fetch(packet.lstrip('/'))), 'Empty section packet')
            assignments.append((key, u['chapter'], u['url'], u['bibliography'], len(u['packets'])))
    rows(out/'references.csv',
         'source scope credit_named provider entry assignments library_external hosted appendix_A appendix_G citation_sha256 review',
         records)
    rows(out/'assignments.csv', 'source chapter destination bibliography packets', assignments)
    print('Verified', len(records), 'citations,', len(assignments), 'assignments and',
          sum(x[-1] for x in assignments), 'passage and packet pairs')


def trace(folder, out):
    candidate, files, fetch = packed(folder)
    book = candidate['book']
    trees = [tree(c) for c in (TAG, book, candidate['adapter'])]
    historical = json.loads(git('show', TAG+':licensing/final_release_rights_routing.json'))
    routes = {r['path']: r['license_route'] for r in historical['files']}
    originals = json.loads(git('show', book+':sources/source_inventory.json'))
    sources = {r['id']: r for r in originals}
    catalogue = json.loads(fetch('explore/sources.json'))['records']
    require(len(sources) == len(originals) == len(catalogue) and
            set(sources) == {r['id'] for r in catalogue}, 'Incomplete catalogue')
    components = json.loads(git('show', candidate['adapter']+':atlas/component-notices.json'))['assets']
    needles = {}
    for r in catalogue:
        url = urlsplit(sources[r['id']]['url'])
        if url.hostname in {'docs.google.com', 'drive.google.com', 'chatgpt.com'}:
            key = max(url.path.split('/'), key=len)
            require(len(key) >= 16, 'Unrecognized locator')
            needles[r['id']] = key.encode()
    out.mkdir(exist_ok=True)
    check_catalogue(out, fetch, sources, catalogue, book)
    seen, groups, links, inline, exclusions = {}, {}, [], [], []
    counts = collections.Counter()
    def examine(name, data, digest):
        oid = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        tagged, current, adapter = (t.get(oid, []) for t in trees)
        exact = {p: routes.get(p, 'unlisted') for p in tagged}
        excluded = sorted(p for p in set(tagged+current+adapter) if routes.get(p) == 'excluded-no-grant')
        for p in excluded:
            exclusions.append((name, digest, p, p in tagged, p in current, p in adapter))
        if digest not in groups:
            if excluded:
                scope = 'review prior exclusion'
            elif digest in components:
                scope = 'check bundled notices'
            elif tagged:
                scope = 'check historical scope and attribution'
            elif current or adapter:
                scope = 'check revised sources and incorporated material'
            else:
                scope = 'trace generated or upstream inputs'
            groups[digest] = (len(data), scope, json.dumps(exact, sort_keys=True),
                              ' | '.join(current), ' | '.join(adapter), name)
        counts[digest] += 1
        for identifier, needle in needles.items():
            if needle in data:
                links.append((identifier, name, digest, data.count(needle)))
    for path, (expected, size, _, _) in files.items():
        raw = fetch(path)
        require(len(raw) == size and sha(raw) == expected, 'Wrong manifest size or digest')
        for name, data in members(path, raw):
            dg = sha(data)
            require(name not in seen, 'Repeated delivery path')
            seen[name] = (dg, len(data))
            examine(name, data, dg)
            if name.endswith(('.html', '.css', '.svg', '.js', '.md', '.qmd', '.json')):
                for offset, kind, body in embedded(data):
                    source = components.get(dg, {}).get('component', '')
                    if kind.startswith('text/plain') and name.startswith('explore/library/'):
                        source = 'catalogue citation'
                    inline.append((name, dg, offset, kind, sha(body) if body else '', source))
                    if body is not None:
                        examine(f'{name}@{offset}', body, sha(body))
    reconcile(folder/'rights/delivery.csv', dict(seen))
    rows(out/'objects.csv', 'sha256 occurrences bytes review tag_paths_and_routes book_paths adapter_paths first_use',
         ((dg, counts[dg], *record) for dg, record in groups.items()))
    rows(out/'embedded.csv', 'parent sha256 offset type payload_sha256 origin', inline)
    rows(out/'exclusions.csv', 'use sha256 source tag book adapter', exclusions)
    rows(out/'locators.csv', 'source use sha256 occurrences', links)
    print('Verified', len(files), 'paths,', len(seen)-len(files), 'members.')
    print('Unique digests including inline content', collections.Counter(r[1] for r in groups.values()))
    print('Inline uses', collections.Counter((x[3], x[5]) for x in inline))
    print('Exclusions', len(exclusions), 'matches against', len(set(x[2] for x in exclusions)), 'sources')
    print('Review identifiers', len(needles), 'matched in', len(set(x[1] for x in links)), 'deliveries')
    installed = json.loads(fetch('products/projection-install-manifest.json'))
    if 'delivery' in installed:
        require(not links, 'Sharing identifier in projected delivery')
    print('Private review only. Byte matches do not assign authorship or authorize distribution.')


if __name__ == '__main__':
    trace(*map(Path, sys.argv[1:]))
