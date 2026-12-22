"""Find requested addresses in missed file-client answers on retired trials.

Supply the corresponding guide directory and completed trial directories.
Only a selected guide reading can match. An address never awards credit.
"""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys


def audit(guide_dir, folders):
    def read(path):
        return json.loads(path.read_bytes())

    guides = {'/explore/guides/'+f.stem+'/': [x['url'] for x in read(f)['sources']]
              for f in guide_dir.glob('*.json')}
    if not guides or not folders or len(set(folders)) != len(folders):
        raise ValueError('Supply the guide directory and distinct trial folders')

    def expand(url):
        page, marker, index = url.partition('#reading-')
        if marker and page in guides:
            if not 1 <= int(index) <= len(guides[page]):
                raise ValueError('Unexpected guide position')
            yield guides[page][int(index)-1]
        yield url

    stats = defaultdict(Counter)
    for folder in folders:
        cases = read(folder/'reader-input.json')['cases'][:120]
        failed = set(read(folder/'decision.json')['results']['cli']['miss'])
        with (folder/'reach.csv').open(newline='') as source:
            for i, (item, trace) in enumerate(zip(cases, csv.DictReader(source), strict=True), 1):
                urls = trace['links'].split()
                if (i != item['row'] or i != int(trace['row'])
                        or item['q'] != trace['query'] or item['group'] != trace['topic']
                        or item['file']['links'] != urls[:2]):
                    raise ValueError(f'Mismatched trace in {folder.name}, row {i}')
                group = stats[item['group']]
                group['questions'] += 1
                if i not in failed:
                    continue
                targets = [s.lstrip('/') for s in item['target'].split(' or ')]
                rank = next((j for j, url in enumerate(urls, 1)
                             if any(t and t in u for u in expand(url) for t in targets)), None)
                band = ('empty' if not urls else 'absent' if rank is None else 'top2'
                        if rank <= 2 else 'next8' if rank <= 10 else 'later')
                group[band] += 1
                group['missed'] += 1
    return stats


if __name__ == '__main__':
    root, *trials = (Path(p).resolve() for p in sys.argv[1:])
    report = audit(root, trials)
    writer = csv.writer(sys.stdout)
    fields = ['questions', 'missed', 'top2', 'next8', 'later', 'absent', 'empty']
    writer.writerow(['topic', *fields])
    for topic, counts in sorted(report.items()):
        writer.writerow([topic, *(counts[k] for k in fields)])
