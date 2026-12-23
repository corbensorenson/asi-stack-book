"""Check origin changes in memory. Write only an operator report, never a new Site."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from origin import PAGES, SITEMAPS, policy, preview_metadata

HOST = 'https://book.invalid/'
FROZEN = ('latest/', 'versions/', 'explore/archive/')
FIELDS = {'canonical', 'url', 'links', 'URL', 'citation', 'selection', 'observations',
          'compact_citation', 'base'}
PROSE = {'citation_text', 'note'}


def references(value, field=''):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from references(item, key)
    elif isinstance(value, list):
        for item in value:
            yield from references(item, field)
    elif isinstance(value, str) and PAGES in value:
        yield field, value


def locations(xml, base):
    rows = [item.text for item in ElementTree.fromstring(xml).findall('.//{*}loc')]
    if not rows or len(set(rows)) != len(rows) or any(not url.startswith(base) for url in rows):
        raise ValueError('Missing, duplicate or mixed sitemap locations')
    return [url.removeprefix(base) for url in rows]


def check_destinations(site, entries, targets):
    for path, fragments in targets.items():
        if path not in entries:
            raise ValueError('Missing local route '+path)
        if fragments - {''}:
            anchors = set(re.findall(r"""\bid=["']([^"']+)["']""", (site/path).read_text()))
            if missing := fragments - {''} - anchors:
                raise ValueError((path, sorted(missing)[:4]))


def survey(root, evidence, output):
    raw = (root/'explore/manifest.json').read_bytes()
    release = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != json.loads((evidence/'candidate.json').read_bytes())['manifest']:
        raise ValueError('Unexpected manifest')
    if release['release']['canonical'] != PAGES or release['release']['access'] != 'owner-only':
        raise ValueError('Expected restricted source')
    entries = release['files']

    def read(name):
        data = (root/name).read_bytes()
        if hashlib.sha256(data).hexdigest() != entries[name][0]:
            raise ValueError('Unexpected payload '+name)
        return data

    feeds = {key: locations(read(key), PAGES) for key in SITEMAPS}
    listed = set(feeds['explore/collections.xml'])
    if set().union(*feeds.values()) != listed or 'index.html' not in listed:
        raise ValueError('Incomplete collection')
    print(len(listed), 'distinct pages in', sum(map(len, feeds.values())), 'sitemap entries')
    for mode in ('rehearsal', 'canonical'):
        cfg = policy(mode, HOST)

        def project(key):
            return preview_metadata(key, read(key), cfg, listed)

        for key in entries:
            if not key.endswith('.html') or key in listed or key.removeprefix('latest/') in listed:
                continue
            if key.startswith(('versions/', 'explore/archive/')):
                assert project(key) == read(key)
            else:
                assert b'noindex' in project(key), key
        for key, paths in feeds.items():
            if locations(project(key), HOST) != paths:
                raise ValueError('Changed sitemap routes')
        for key in ('robots.txt', 'reader/robots.txt', 'papers/robots.txt'):
            instructions = project(key)
            if mode == 'rehearsal':
                assert b'Disallow: /' in instructions
            else:
                paths = set(SITEMAPS) if key == 'robots.txt' else {key.replace('robots.txt', 'sitemap.xml')}
                assert set(instructions.decode().splitlines()) == {'Sitemap: '+HOST+x for x in paths}
        for key in listed:
            page = project(key)
            assert (b'noindex' in page) == (mode == 'rehearsal'), key
            assert page.count(b'rel="canonical"') == 1
            alias = project('latest/'+key)
            assert b'noindex' in alias, key
        print(mode, 'passed for all listed documents, aliases and crawler files')
    cfg = policy('canonical', HOST)
    for bad in (read('index.html').replace(b'noindex,nofollow', b'noindex'),
                read('index.html').replace(b'</head>', b'<link rel="canonical" href="wrong"></head>')):
        try:
            preview_metadata('index.html', bad, cfg, listed)
        except ValueError:
            continue
        raise AssertionError('Accepted ambiguous metadata')

    counts = Counter()
    targets = defaultdict(set)
    for name in sorted(entries):
        if not name.endswith('.json') or name.startswith(FROZEN):
            continue
        data = read(name)
        if PAGES.encode() not in data:
            continue
        for field, value in references(json.loads(data)):
            if field in PROSE:
                counts[name, field, 'check citation or attribution separately'] += 1
                continue
            if not (field in FIELDS or field.endswith('_url')) or not value.startswith(PAGES):
                raise ValueError((name, field))
            # Test the target, never rewrite stored records or claim their digests are reusable.
            uri = urlsplit(HOST+value.removeprefix(PAGES))
            path = unquote(uri.path[1:])
            if not path or path.endswith('/'):
                path += 'index.html'
            targets[path].add(unquote(uri.fragment))
            counts[name, field, 'resolve at placeholder and review source generator'] += 1
    check_destinations(root, entries, targets)
    for bad in [{'absent.offline': {''}}, {'index.html': {'absent-fragment-control'}}]:
        try:
            check_destinations(root, entries, bad)
        except ValueError:
            continue
        raise AssertionError('Accepted missing path or anchor')
    with output.open('x', newline='') as f:
        w = csv.writer(f)
        w.writerow(['path', 'field', 'action', 'count', 'pinned_sha256'])
        for (name, key, action), n in sorted(counts.items()):
            w.writerow([name, key, action, n, entries[name][0]])
    print(len(targets), 'paths,', sum(map(len, targets.values())), 'unique path and fragment pairs')
    print('URL fields', sum(n for (_,key,_),n in counts.items() if key not in PROSE),
          'embedded citations or notes', sum(n for (_,key,_),n in counts.items() if key in PROSE))
    print('Offline projection only. No eligibility, release, archive or live host changed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    survey(*map(Path, sys.argv[1:]))
