"""Validate private operational receipts. No account or access changes."""
import gzip
import hashlib
from html import escape
import re
import json
from pathlib import Path
import sys

PROJECT = 'appgprj_6b2918388834819183a9f3f984f1c851'
URL = 'https://the-asi-stack.corben-workmail.chatgpt.site'
INVENTORY = 'products/evidence-registry/artifacts/sources/source_inventory.json'
READER_PRODUCTS = (INVENTORY, 'products/evidence-registry/manifest.json',
                   'products/projection-install-manifest.json')


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def asset(store, edition, name):
    i, offset, size, _, expected = edition['files'][name]
    with (store/edition['blocks'][i]).open('rb') as stream:
        stream.seek(offset)
        data = gzip.decompress(stream.read(size))
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('Invalid retained bytes')
    return data


def check_deployments(host, events):
    ids = [e.get('id', e.get('deployment')) for e in events]
    versions = [e.get('version_id', e.get('version')) for e in events]
    if (host['audienceRevision'] != 1 or len(ids) < 4 or len(set(ids)) != len(ids)
            or not all(e['status'] == 'succeeded' and e['url'] == URL for e in events)
            or not all(v.startswith(PROJECT+'~') for v in versions)
            or ids[-1] != host['deployment_id'] or versions[-1] != host['version_id']
            or versions[1] != versions[-1] or versions[-2] == versions[-1]):
        raise ValueError('Unconfirmed rollback or return')


def asset_name(path):
    name = path.removeprefix('asi-stack-book/').removeprefix('latest/')
    return name + 'index.html' if not name or name.endswith('/') else name


def check_samples(rows, edition, required, lengths, require_raw):
    if {item['path'] for item in rows} != required or len(rows) != len(required):
        raise ValueError('Incomplete or repeated paths')
    for item in rows:
        name = asset_name(item['path'])
        mime, expected = edition['files'][name][-2:]
        if item['release'] != edition['id'] or item.get('revision', edition['book']) != edition['book']:
            raise ValueError('Mixed release')
        if item['status'] != 200 or item['type'] != mime or not item['ok']:
            raise ValueError('Unavailable or incorrect media type')
        if name in ('explore/release.json','agent-index.json','status/canonical-public-status.json'):
            if item.get('revision') != edition['book']:
                raise ValueError('Missing revision')
        if (not re.fullmatch('[a-f0-9]{64}', item['sha'])
                or item['match'] is not (item['sha'] == expected)):
            raise ValueError('Inconsistent body digest')
        if item['sha'] == expected:
            if item['bytes'] != lengths[name] or 'insertion' in item:
                raise ValueError('Inconsistent response size')
        else:
            if mime != 'text/html' or not item.get('raw_ok') or not item.get('insertion'):
                raise ValueError('Unverified bytes')
            start, size, checksum = item['insertion']
            if (not 0 <= start <= lengths[name] or size < 1 or
                    size + lengths[name] != item['bytes'] or not re.fullmatch('[a-f0-9]{64}',checksum)):
                raise ValueError('Inconsistent HTML insertion')
            if require_raw and (
                    item.get('raw_digest') != expected or item.get('raw_status') != 200 or
                    item.get('raw_release') != edition['id']):
                raise ValueError('Wrong raw HTML copy')


def main(folder):
    candidate = read(folder/'candidate.json')
    host = read(folder/'host.json')
    if host['id'] != PROJECT or host['url'] != URL or host['status'] != 'succeeded' or host['access'] != 'custom, owner only':
        raise ValueError('Unexpected hosting target')
    check_deployments(host, read(folder/'deployments.json'))
    if digest(folder/'candidate.json') != (folder/'descriptor').read_text().strip():
        raise ValueError('Changed local descriptor')
    store = folder/'objects'
    edition = read(store/'edition.json')
    if digest(store/'edition.json') != candidate['directory'] or digest(folder/'stage/dist/server/index.js') != candidate['worker']:
        raise ValueError('Different serving code or directory')
    if edition['id'] != candidate['manifest'] or edition['book'] != candidate['book'] or edition.get('index'):
        raise ValueError('Wrong release or indexing state')
    if edition['blocks'] != candidate['objects'] or any(digest(store/k) != k for k in edition['blocks']):
        raise ValueError('Unverified object')
    contract = read(folder/'agent-checks.json')
    if (contract['book'],contract['release'],contract['adapter'],contract['version']) != (
            candidate['book'],candidate['manifest'],candidate['adapter'],host['version']):
        raise ValueError('Agent release mismatch')
    tests = contract['receipts']
    operations = {'search','inspect_claim','passage','trace_correction','compare_checkpoints','prepare_replay','validate_result'}
    if ({r['operation'] for r in tests} != operations or len(tests) != 14 or
        [r['status'] for r in tests] != ['pass']*11+['Revision mismatch','Invalid scenario','Missing record'] or
        not all(r['exact_match'] for r in tests)):
        raise ValueError('Unverified connector')
    observed = read(folder/'observations.json')
    if len(observed) != len(tests):
        raise ValueError('Missing actual tool responses')
    for i,(case,result) in enumerate(zip(tests,observed),1):
        if (case['case'] != i or result['method'] != case['operation']
                or result['error'] is not (i > 11)
                or case['sha256'] != hashlib.sha256(result['raw'].encode()).hexdigest()):
            raise ValueError('Inconsistent tool receipt')
    plan = read(folder/'required-samples.json')
    required = set(plan)
    if len(plan) != len(required):
        raise ValueError('Duplicate planned route')
    downloads = json.loads(asset(store,edition,'explore/downloads.json'))
    if downloads['book'] != edition['book'] or not {r['path'] for r in downloads['records']} <= required:
        raise ValueError('Missing download checks')
    if host['version'] >= 21:
        clients = {n for n in edition['files'] if n.startswith('explore/') and n.count('/') == 1
                   and n.endswith(('.py','.js','.cjs','.css'))}
        if not clients | {'explore/citation-index.json','explore/downloads.json'} <= required:
            raise ValueError('Missing clients')
    if host['version'] >= 25:
        # During the first switch /latest/ served the old inventory with HTTP 200.
        for name in READER_PRODUCTS:
            if not {name, 'latest/' + name} <= required:
                raise ValueError('Missing reader product or latest alias: ' + name)
    if host['version'] >= 27:
        ledger = Path(__file__).resolve().parents[1]/'paper-figures.json'
        if digest(ledger) != candidate['inputs']['paper-figures.json']:
            raise ValueError('Use the figure descriptions from the recorded adapter')
        figures = read(ledger)
        papers = {}
        for name, item in figures.items():
            page = 'papers/' + name.split('/')[1] + '.html'
            if page not in papers:
                papers[page] = asset(store, edition, page).decode()
            expected = f'<img alt="{escape(item["alt"])}" src="{name}"'
            if (not item['alt'].strip() or papers[page].count(expected) != 1
                    or edition['files']['papers/' + name][-1] != item['sha256']):
                raise ValueError('Figure or description mismatch: ' + name)
        papers = set(papers)
        papers.add('papers/source/answerability_atlas_synthesis.pdf')
        if not (papers | {'latest/' + p for p in papers} | {'explore/book.css'}) <= required:
            raise ValueError('Missing figure or stylesheet checks')
    lengths = {name: len(asset(store, edition, name)) for name in map(asset_name, required)}
    require_raw = host['version'] >= 21
    if len(required) < 104 or not {'','agent-index.json','explore/manifest.json','explore/release.json'} <= required:
        raise ValueError('Incomplete sampling plan')
    rows = read(folder/'readback.json')
    surveys = [read(folder/'second-restore.json'), rows]
    if host['version'] >= 25:
        surveys[:0] = [read(folder/'first-stable.json'), read(folder/'second-stable.json')]
    for i, sample in enumerate(surveys):
        if sample in surveys[:i]:
            raise ValueError('Repeated receipt')
        check_samples(sample, edition, required, lengths, require_raw)
    bad = [rows[:-1], rows+[rows[0]],
           [dict(rows[0],release='0'*64),*rows[1:]], [dict(rows[0],status=503),*rows[1:]],
           [dict(rows[0],bytes=0), *rows[1:]],
           [dict(x,revision=None) if x['path']=='agent-index.json' else x for x in rows]]
    # Preserve observed mixed rollouts. A successful first survey is valid evidence too.
    early = folder/'early-readback.json'
    if host['version'] < 27 or early.exists():
        bad.append(read(early))
    if require_raw:
        if not any('insertion' in item for item in rows):
            raise ValueError('Missing expected host markup checks')
        bad.append([dict(x, raw_digest='0'*64) if 'insertion' in x else x for x in rows])
    if host['version'] >= 25:
        # A stale JSON body must fail even under current release headers.
        bad.append([dict(x, sha='0'*64, match=False) if x['path']=='latest/'+INVENTORY
                    else x for x in rows])
    for altered in bad:
        try:
            check_samples(altered, edition, required, lengths, require_raw)
        except ValueError:
            continue
        raise ValueError('Accepted stale, incomplete or damaged samples')
    print(f"Private v{host['version']} · {len(edition['blocks'])} objects · {len(surveys)} × {len(required)} samples · 14 tool cases · {len(bad)} negative controls")
    print('Receipt checks only. No authorization for public access or canonical changes.')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
