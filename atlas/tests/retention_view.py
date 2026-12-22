"""Route an explanation to the existing interactive calculation without changing the essay."""
from pathlib import Path
import json
import runpy
import sys


def check(site, output):
    mod = runpy.run_path(str(site / 'explore/lookup.py'))
    reader = mod['Reader'](str(site))
    index = reader.get('explore/seek.json')
    settings = index['worked']['comparison']
    source = next(row for _, _, row in index['architecture'] if row[0] == settings['essay'])
    target = '/explore/gemma/#calculation'
    assert settings['row'][2] == target
    for question in ('which gemma 12 b cache fits without spoilers', 'show a gemma 12 b cache chart',
                     'will a gemma 27 b cache fit', 'how much kv in a 12 b model'):
        assert mod['worked_readings']([source], question, index) == [source]
    records = []
    for q in ('Why would a 600 MiB prompt cache fit in one of the 12B Gemmas but overflow in the other?',
              'Which Gemma 12B fits an 8192 token document into 600 MiB for past keys and values?'):
        rows, note = reader.search(q)
        links = [r[2] for r in rows[:2]]
        assert set(links) == {target, source[2]}, links
        row = next(r for r in rows if r[2] == target)
        assert reader.open(row)['open'] == target
        records.append(dict(q=q, note=note, links=links, scope='comparison'))
    # An explanation should expose the storage assumption, while a
    # practice or source request should still land above the question.
    branch = '/architecture/index.html#branches'
    for q in ('What is the effect of tying Gemma 4 keys and values on the KV cache?',
              'When could a Gemma 4 backend reconstruct values to halve the global KV bytes?'):
        rows, note = reader.search(q)
        row = next(r for r in rows[:2] if r[2] == branch)
        assert row[0] == source[0] and reader.open(row)['open'] == branch
        assert row[7] == [[source[1], source[2].split('#')[1]]]
        records.append(dict(q=q, note=note, links=[r[2] for r in rows[:2]], scope='comparison'))
    for q in ('what does a tied gemma cache imply without spoilers', 'show the gemma tied cache source',
              'what does a tied qwen cache imply', 'how are gemma weights tied'):
        assert mod['worked_readings']([source], q, index) == [source]
    output.write_text(json.dumps(records, ensure_ascii=False))
    print('Worked cache comparison, source, practice and unrelated requests checked')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
