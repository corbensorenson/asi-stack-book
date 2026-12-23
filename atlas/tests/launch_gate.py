"""Validate private operational receipts. No account or access changes."""
import hashlib
import json
from pathlib import Path
import sys

PROJECT = 'appgprj_6b2918388834819183a9f3f984f1c851'
URL = 'https://the-asi-stack.corben-workmail.chatgpt.site'


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check_samples(rows, edition, required):
    if {item['path'] for item in rows} != required or len(rows) != len(required):
        raise ValueError('Incomplete or repeated paths')
    for item in rows:
        name = item['path'].removeprefix('asi-stack-book/').removeprefix('latest/')
        if not name or name.endswith('/'):
            name += 'index.html'
        mime, expected = edition['files'][name][-2:]
        if item['release'] != edition['id'] or item.get('revision', edition['book']) != edition['book']:
            raise ValueError('Mixed release')
        if item['status'] != 200 or item['type'] != mime or not item['ok']:
            raise ValueError('Unavailable or incorrect media type')
        if item['sha'] != expected:
            if mime != 'text/html' or not item.get('raw_ok') or not item.get('insertion'):
                raise ValueError('Unverified bytes')


def main(folder):
    candidate = read(folder/'candidate.json')
    host = read(folder/'host.json')
    if host['id'] != PROJECT or host['url'] != URL or host['status'] != 'succeeded' or host['access'] != 'custom, owner only':
        raise ValueError('Unexpected hosting target')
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
    required = set(read(folder/'required-samples.json'))
    if len(required) < 104 or not {'','agent-index.json','explore/manifest.json','explore/release.json'} <= required:
        raise ValueError('Incomplete sampling plan')
    for file in ['second-restore.json','readback.json']:
        check_samples(read(folder/file),edition,required)
    rows = read(folder/'readback.json')
    bad = [read(folder/'early-readback.json'), rows[:-1], rows+[rows[0]],
           [dict(rows[0],release='0'*64),*rows[1:]], [dict(rows[0],status=503),*rows[1:]]]
    for altered in bad:
        try:
            check_samples(altered,edition,required)
        except ValueError:
            continue
        raise ValueError('Accepted stale, incomplete or damaged samples')
    print(f"Private v{host['version']} · {len(edition['blocks'])} objects · 2 × {len(required)} samples · 14 tool cases · 5 negative controls")
    print('Receipt checks only. No authorization for public access or canonical changes.')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
