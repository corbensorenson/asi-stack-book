"""Can a different order alone recover both requested sections?

Run on retired inputs only. Each JSON entry names a question, its kind
(ambiguous or control), and two or one predeclared local section URLs.
Keep literal hits and alternate presentations separate. A worked view
or a targeted guide reading may omit part of the answer. None of these
counts establishes that a prompt or a landing satisfies the reader.
"""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import runpy
import sys


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.ids.add(dict(attrs).get('id'))


def audit(site, requests):
    site = site.resolve()
    reader = runpy.run_path(str(site / 'explore/lookup.py'))['Reader'](str(site))
    guides = {'/explore/guides/' + f.stem + '/': json.loads(f.read_bytes())['sources']
              for f in (site / 'explore/guides').glob('*.json')}
    anchors = {}

    def target(url):
        page, _, fragment = url.partition('#')
        path = (site / page.lstrip('/')).resolve()
        if site not in path.parents or not fragment:
            raise ValueError('Expected a local section URL')
        if path not in anchors:
            parser = Anchors()
            parser.feed(path.read_text())
            parser.close()
            anchors[path] = parser.ids
        if fragment not in anchors[path]:
            raise ValueError('Missing target ' + url)
        return '/' + url.lstrip('/')

    def presentation(url):
        page, _, number = url.partition('#reading-')
        if page in guides and number.isdecimal() and 1 <= int(number) <= len(guides[page]):
            url = guides[page][int(number)-1]['url']
        return '/' + url.lstrip('/').removesuffix('--worked')

    totals = Counter()
    results = []
    seen = set()
    for i, item in enumerate(requests, 1):
        group = item['kind']
        targets = {target(u) for u in item['sources']}
        if len(targets) != {'ambiguous': 2, 'control': 1}[group] or item['q'] in seen:
            raise ValueError('Invalid or repeated entry ' + str(i))
        seen.add(item['q'])
        rows, note = reader.search(item['q'])
        urls = list(dict.fromkeys(row[2] for row in rows))
        ranks = {}
        for label, normalize in [('direct', str), ('presentation', presentation)]:
            menu = [normalize(u) for u in urls]
            wanted = {normalize(u) for u in targets}
            if len(wanted) != len(targets):
                raise ValueError('Ambiguous targets collapse to one reading')
            hits = sorted(menu.index(u)+1 for u in wanted if u in menu)
            ranks[label] = hits
            where = ('absent' if not hits else 'partial' if len(hits) < len(wanted)
                     else 'top two' if max(hits) <= 2 else 'deeper')
            totals[group, label, where] += 1
        results.append(dict(row=i, kind=group, menu=len(urls), question_mark='?' in note, **ranks))
    for k, v in sorted(totals.items()):
        print(*k, v)
    return results


if __name__ == '__main__':
    site, source, output = map(Path, sys.argv[1:])
    results = audit(site, json.loads(source.read_bytes()))
    with output.open('x') as out:
        json.dump(results, out, indent=2)
