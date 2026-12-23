"""Render the registered references from a verified, local Pages bundle."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from distribution_trace import packed, require

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import library


def check(release, archive):
    candidate, _, fetch = packed(release)
    book = candidate['book']
    original = json.loads(fetch('explore/sources.json'))
    records = [r for r in original['records'] if r['status'] == 'Registered reference']
    notes = {r['id']: library.source_note(r['id'], book) for r in records}
    paths = set(subprocess.check_output(
        ['git', 'ls-tree', '-r', '--name-only', book, 'sources/source_notes'], text=True
    ).splitlines())
    require(all('sources/source_notes/'+i+'.md' in paths for i in notes), 'Unpinned note')
    with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(archive) as z:
        require(hashlib.sha256(z.read('tested-site-bundle.json')).hexdigest() == candidate['book_pin'],
                'Wrong bundle manifest')
        src = Path(td)/'site'
        meta = json.loads(z.read('tested-site-bundle.json'))
        expected = {'site/'+r['path']: r['sha256'] for r in meta['site']['files']}
        require(meta['source_commit'] == book, 'Wrong source revision')
        for name in expected:
            if name.startswith(('site/products/evidence-registry/bibliographies/', 'site/agent/sections/',
                                'site/papers/', 'site/appendices/')) or name in (
                    'site/agent/sections.json', 'site/reader/conclusion-claim-crosswalk.json'):
                require(hashlib.sha256(z.read(name)).hexdigest() == expected[name], 'Bundle input mismatch')
                z.extract(name, td)
        by = defaultdict(list)
        for path in (src/library.REG/'bibliographies').glob('*.json'):
            entries = library.load(path)
            if isinstance(entries, list):
                for entry in entries:
                    by[entry['id']].append((path.stem, entry))
        pages, outputs = {}, {}
        def page(name, title, body):
            pages['/explore/'+name] = body
        def save(path, value):
            outputs[path.name] = value
        library.build(src, Path(td)/'out', page, save, book, by, '')
        require(outputs['sources.json'] == original, 'Changed research records')
        for r in records:
            name, anchor = r['path'].split('#')
            text = pages[name].split('<article id="'+anchor+'">')[1].split('</article>')[0]
            require(text.count(notes[r['id']]) == 1, 'Missing or wrong note')
        count = 0
        for path in ('appendices/A_source_matrix.html', 'appendices/G_corben_source_corpus.html'):
            before = (src/path).read_text()
            after = library.appendix_sources(path, before, book)
            require(re.findall(r'\bid="[^"]+"', after) == re.findall(r'\bid="[^"]+"', before),
                    'Lost appendix anchors')
            for key in library.RESTRICTED | {library.MISSING}:
                require(after.count(notes[key]) == 1, 'Missing fallback')
                count += 1
            try:
                library.appendix_sources(path, after, book)
            except ValueError:
                pass
            else:
                raise ValueError('Source drift accepted')
        print(len(notes), 'pinned source notes,', count, 'appendix fallbacks,',
              len(original['records']), 'unchanged records and two drift controls')


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
