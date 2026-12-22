"""Exercise the question directory and mixed-evidence destinations against source packets."""
from pathlib import Path
import runpy
import sys


def check(root):
    client = runpy.run_path(str(root / 'explore/lookup.py'))
    reader = client['Reader'](str(root))
    seen = set()
    linked = 0
    for bucket in range(2048):
        table = reader.get(f'explore/addresses/{bucket:02x}.json')['questions']
        for text, rows in table.items():
            assert text not in seen and client['shard'](text, 2048) == f'{bucket:02x}'
            assert len({r[0] for r in rows}) == len(rows) > 0
            seen.add(text)
            for opening,closing in [('“','”'),('"','"')]:
                if len(text)>318: continue
                found,notice=reader.search(opening+text+closing)
                assert found==rows and 'Question in the text' in notice, (text,notice)
            for key, _, url, *_ in rows:
                packet = reader.get('agent/sections/' + key.replace('#', '/') + '.json')
                assert packet['url'].endswith(url) and text in client['fold'](packet['text'])
                linked += 1
    assert seen
    for label in ('participant', 'runtime', 'replication', 'universal'):
        evidence = reader.get('explore/senses/evidence-' + label + '.json')
        for _, _, row in evidence['related']:
            assert reader.open(row)['heading'] == row[1]
        assert all(reason.startswith('No ') for _, reason in evidence['outcomes'])
        if label in ('runtime', 'participant'):
            # An intent match cannot establish that a linked study lacks a
            # measurement. Require a premise or an explicit design condition.
            for _, reason in evidence['outcomes']:
                first = reason.partition('.')[0]
                assert ' follows from ' in first or ' without ' in first, first
    for quote in ['What crosses the boundary, and who may pass it on?',
                  '“What crosses the boundary, and who may pass it on?”']:
        rows, note = reader.search(quote)
        assert rows[0][2].endswith('asi-is-a-stack-not-a-model.html#interfaces')
        assert 'Question in the text' in note
    print(len(seen), 'distinct questions,', linked, 'source bindings and four evidence categories checked')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
