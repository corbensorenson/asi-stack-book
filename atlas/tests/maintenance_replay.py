"""Rebuild a correction and a model timeline in disposable storage. No promotion."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import runpy
import shutil
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import decisions
import evolution
import reviews


def load(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True))


def check_rebuild(pages, site, candidate):
    manifest = site/'explore/manifest.json'
    assert sha256(manifest.read_bytes()).hexdigest() == load(candidate/'candidate.json')['manifest']
    release = load(manifest)['release']
    book = release['source_commit']
    ui = release['frontend']
    assert book == load(pages.parent/'tested-site-bundle.json')['source_commit']
    registry = Path('products/evidence-registry')
    copies = {}
    directory = load(site/'explore/directory.json')['rows']
    reviews.install(pages/'explore', lambda path, obj: copies.update({path.name: obj}),
                    book, lambda key, row: None, directory)
    assert load(site/'explore/reviews.json') == copies['reviews.json']
    records = copies['reviews.json']['records']
    models = load(pages/'architecture/layers.json')
    # Use only the recorded, reviewed comparison code from this checkout.
    code = Path(__file__).resolve().parents[2]/'assets/architecture/compare.py'
    if code.read_bytes() != (pages/'architecture/compare.py').read_bytes():
        raise ValueError('Use the reviewed version of the comparison client')
    api = runpy.run_path(str(code))
    models.update(projections={r['id']: api['profile'](r) for r in models['models']},
                  rank=api['RANK'], book=book)
    assert json.loads(json.dumps(models)) == load(site/'explore/calculator.json')

    def build(root, rows, data):
        out = root/'explore'
        out.mkdir(parents=True)
        (root/registry).mkdir(parents=True)
        (root/'latest'/registry).mkdir(parents=True)
        for name in ['architecture/layers.csv', 'agent/sections.json',
                     registry/'claim-citations.html', registry/'research-studies.json',
                     *(x.relative_to(pages) for x in (pages/registry).glob('study-*.html'))]:
            dest = root/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pages/name, dest)
        for name in ('v1-models.json', 'frontier.json'):
            shutil.copyfile(site/'explore'/name, out/name)
        save(out/'reviews.json', dict(book=book, records=rows))
        save(out/'calculator.json', data)
        decisions.install(out, book, ui)
        evolution.install(out, book, ui)
        return {f.relative_to(root).as_posix(): sha256(f.read_bytes()).hexdigest()
                for f in root.rglob('*') if f.is_file()}

    with TemporaryDirectory() as folder:
        work = Path(folder)
        first = build(work/'initial', records, models)
        for row in records:
            if row.get('finding'):
                name = 'explore/decisions/'+row['id']+'/record.txt'
                assert first[name] == sha256((site/name).read_bytes()).hexdigest()
        print('Recomputed 25 current decision citations and', len(models['models']), 'profiles')
        # This is a downstream propagation test. Neither fixture is a reviewed event.
        changed = deepcopy(records)
        record = next(r for r in changed if r['id'] == decisions.P4)
        assert record['decision'] == 'withdraw'
        record['finding'] += ' [Synthetic correction for replay only]'
        test_models = deepcopy(models)
        test_models['models'][0]['release_date'] = '2099-01-01'
        second = build(work/'modified', changed, test_models)
        delta = {p for p in first.keys() | second.keys() if first.get(p) != second.get(p)}
        assert delta == {'explore/reviews.json', 'explore/calculator.json',
                         'explore/evolution/index.html',
                         'explore/decisions/'+decisions.P4+'/index.html',
                         'explore/decisions/'+decisions.P4+'/record.txt'}, sorted(delta)
        assert '2099-01-01' in (work/'modified/explore/evolution/index.html').read_text()
        for name in ('index.html', 'record.txt'):
            text = (work/'modified/explore/decisions'/decisions.P4/name).read_text()
            assert 'Synthetic correction' in text and 'Withdrawn' in text
        print('Only the two synthetic inputs and three intended outputs changed')
        # An edit to a derived record must never stand in for a new accepted event.
        check = work/'mismatch'/registry
        check.mkdir(parents=True)
        data = load(pages/registry/'support-review.json')
        data[decisions.P4]['reason'] = record['finding']
        save(check/'support-review.json', data)
        try:
            list(reviews.records(work/'mismatch'))
        except ValueError as e:
            if 'does not match accepted events' not in str(e):
                raise
        else:
            raise AssertionError('Unauthorized derived review accepted')
        test_models['models'][0]['blocks'] += 1
        try:
            build(work/'wrong', records, test_models)
        except ValueError as e:
            if 'Schedule mismatch' not in str(e):
                raise
        else:
            raise AssertionError('Wrong block count accepted')
        assert build(work/'restored', records, models) == first
        print('Rejected edited review and inconsistent model. Restored', len(first), 'files exactly.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check_rebuild(*map(Path, sys.argv[1:]))
