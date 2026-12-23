"""Rehearse confirmed-host metadata in memory. Never emit a site or allow a live build."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cutover import SITE
from distribution_trace import packed, require
from launch_gate import PROJECT, URL, read
from origin_inventory import (FIELDS, FROZEN, HOST, PAGES, PROSE, SITEMAPS, locations,
                              policy, preview_metadata, references)


def disposition(name, field):
    """Map fields to the generator that has to handle them on a later rebuild."""
    if name.startswith('products/evidence-registry/'):
        if field == 'public_url':
            return 'scripts/build_product_projections.py', 'regenerate current study link'
        require(field in {'URL', 'citation_text', 'note'}, field)
        return 'scripts/build_product_projections.py', 'retain attribution and verify citation links'
    if field in PROSE and name.endswith('search.json'):
        return 'scripts/finalize_public_reading_routes.py', 'preserve citation text'
    if name.startswith('agent/') or name == 'agent-index.json':
        if field == 'historical_result_url':
            return 'scripts/agent_reading.py', 'preserve historical result'
        return 'scripts/agent_reading.py', 'regenerate current packet and dependent hashes'
    if name.startswith('explore/citations/'):
        return 'atlas/citation.py', 'regenerate current passage only'
    if name.startswith('explore/'):
        return 'atlas/assemble.py', 'rebuild directory and release metadata'
    if name.startswith('status/'):
        return 'scripts/build_canonical_public_status.py', 'regenerate current status'
    raise ValueError((name, field))


def target(value):
    require(value.startswith(PAGES), 'Unexpected source prefix')
    link = urlsplit(SITE + value.removeprefix(PAGES))
    require(link.scheme == 'https' and link.netloc == urlsplit(SITE).netloc, 'Unexpected destination')
    path = unquote(link.path[1:])
    require('\\' not in path and not {'.', '..'} & set(path.split('/')), 'Ambiguous route')
    return path + ('index.html' if not path or path.endswith('/') else ''), unquote(link.fragment)


def rehearse(folder, output):
    host, account = (read(folder/key) for key in ['host.json', 'account-summary.json'])
    require(host['id'] == PROJECT and SITE == URL+'/' == host['url']+'/' == account['url']+'/'
            and host['status'] == 'succeeded' and host['version'] == account['version']
            and host['audienceRevision'] == account['policy_revision']
            and account['mode'] == 'custom' and account['roles'] == ['owner']
            and account['external'] == account['groups'] == 0, 'Check audience and hostname')
    candidate, files, get = packed(folder)
    release = json.loads(get('explore/release.json'))
    require(release['canonical'] == PAGES and release['access'] == 'owner-only'
            and release['source_commit'] == candidate['book'], 'Unexpected source')
    print(host['version'], candidate['manifest'], SITE, flush=True)
    feeds = {k: locations(get(k), PAGES) for k in SITEMAPS}
    listed = set(feeds['explore/collections.xml'])
    require(set().union(*feeds.values()) == listed and 'index.html' in listed, 'Incomplete collection')
    robots = {'robots.txt', 'reader/robots.txt', 'papers/robots.txt'}
    pages = {k for k in files if k.endswith('.html') and not k.startswith('latest/')}
    require(listed <= pages and not any(k.startswith(FROZEN) for k in listed), 'Ineligible page')
    for mode in ('rehearsal', 'canonical'):
        try:
            policy(mode, SITE)
        except ValueError:
            pass
        else:
            raise ValueError('Real host should remain disabled in the production builder')
        cfg = policy(mode, HOST)
        def preview(name):
            raw = get(name)
            require(HOST.encode() not in raw, 'Placeholder present in source')
            draft = preview_metadata(name, raw, cfg, listed)
            if name.startswith(FROZEN):
                require(draft == raw, 'Archive changed')
            return draft.replace(HOST.encode(), SITE.encode())

        for name, routes in feeds.items():
            require(locations(preview(name), SITE) == routes, name)
        for name in robots:
            expected = SITEMAPS if name == 'robots.txt' else [name.replace('robots.txt', 'sitemap.xml')]
            lines = (['Sitemap: '+SITE+x for x in expected] if cfg['index']
                     else ['User-agent: *', 'Disallow: /'])
            require(preview(name).decode().splitlines() == lines, name)
        for name in pages:
            doc = preview(name)
            if name.startswith(FROZEN):
                continue
            require((b'noindex' not in doc) == (cfg['index'] and name in listed), name)
            if name in listed:
                require(doc.count(f'rel="canonical" href="{SITE+name}"'.encode()) == 1, name)
                for url in re.findall(rb'<meta property="og:url" content="([^"]+)"', doc):
                    require(url.decode() == SITE+name, name+' social URL')
        print(mode, len(pages), 'pages,', len(listed), 'listed,', sum(map(len, feeds.values())),
              'sitemap entries and three crawler files checked', flush=True)

    targets, rows, embedded = defaultdict(set), Counter(), 0
    for name in sorted(files):
        if not name.endswith('.json') or name.startswith(FROZEN):
            continue
        raw = get(name)
        if PAGES.encode() not in raw:
            continue
        for field, value in references(json.loads(raw)):
            producer, action = disposition(name, field)
            rows[name, field, producer, action, files[name][0]] += 1
            if field in PROSE:
                # Current generators delimit source notes and citation lines with whitespace.
                for suffix in value.split(PAGES)[1:]:
                    item = suffix.split()[0]
                    require(item[-1].isalnum(), 'Review embedded URL boundary')
                    path, fragment = target(PAGES+item)
                    targets[path].add(fragment)
                    embedded += 1
                continue
            require(field in FIELDS or field.endswith('_url'), (name, field))
            path, fragment = target(value)
            targets[path].add(fragment)
    for path, parts in targets.items():
        require(path in files, path)
        if parts - {''}:
            ids = set(re.findall(r"""\bid=["']([^"']+)["']""", get(path).decode()))
            require(not parts - {''} - ids, path)
    print(embedded, 'embedded links including repeated uses')
    print(len(targets), 'destinations,', sum(map(len, targets.values())), 'distinct path/anchor pairs')
    print(dict(sum_by_action(rows)), flush=True)
    subprocess.run(['node', HERE/'origin_headers.mjs', folder], check=True,
                   input=json.dumps(dict(site=SITE, pages=sorted(pages), listed=sorted(listed),
                                         worker=candidate['worker'])).encode())
    with output.open('x', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['path','field','generator','action','source_sha256','count'])
        for key, count in sorted(rows.items()):
            writer.writerow([*key, count])


def sum_by_action(rows):
    totals = Counter()
    for (_, _, _, action, _), n in rows.items():
        totals[action] += n
    return totals


if __name__ == '__main__':
    rehearse(*map(Path, sys.argv[1:]))
