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
    output.write_text(json.dumps(records, ensure_ascii=False))
    print('Worked cache comparison, source, practice and unrelated requests checked')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
