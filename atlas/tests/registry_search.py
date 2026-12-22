"""Trace visible study and review sections through the pinned file client."""
from pathlib import Path
import json
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from registry_readings import Results, sections


def check(site, output):
    fixture = '<section id="r">Withdrawn<details><summary>Old</summary>Accepted</details>Reason</section>'
    assert Results(fixture).blocks == {'r': ['Withdrawn', 'Reason']}
    client = runpy.run_path(str(site / 'explore/lookup.py'))['Reader'](str(site))
    reported = []
    for row, parts in sections(site):
        key, title, url = row[:3]
        hits, _ = client.search(key)
        assert hits == [row], key
        item = client.open(row)
        excerpt = ' '.join(parts)
        assert item['heading'] == title and item['continuation'] == url
        assert item['excerpt'] == excerpt[:2000] and item['truncated'] == (len(excerpt)>2000)
        reported.append(item)
    assert len({item['id'] for item in reported}) == len(reported)
    assert len(reported) >= 105
    assert any(item['heading'].startswith('withdraw · ') for item in reported)
    output.write_text(json.dumps(reported, ensure_ascii=False))
    print(len(reported), 'exact registry sections with visible excerpts')


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
