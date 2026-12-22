"""Diagnose retrieval after unblinding. Preserve the independent grades.

Use only on retired material. Candidate presence is measured by the supplied URL
fragments. A matching fragment can still fail the scope check. An equivalent
landing can pass without a matching fragment. The diagnostic never awards credit.
"""
from collections import Counter
import csv
import json
from pathlib import Path
import runpy
import sys


def audit(root, panels, output):
    reader = runpy.run_path(str(root/'explore/lookup.py'))['Reader'](str(root))
    guides = {'/explore/guides/'+f.stem+'/':[r['url'] for r in json.loads(f.read_bytes())['sources']]
              for f in (root/'explore/guides').glob('*.json')}
    with output.open('x', newline='') as file:
        export = csv.writer(file)
        export.writerow(['panel','row','topic','query','diagnosis','first_direct_rank','first_embedded_rank','links','status'])
        for panel in panels:
            label = panel.parent.name
            if label == 'blind':
                label = panel.parent.parent.name
            counts = Counter()
            for i, line in enumerate(panel.read_text().splitlines()[1:], 1):
                group, query, target = line.split('|')
                rows, status = reader.search(query)
                urls = list(dict.fromkeys(r[2] for r in rows))
                direct = embedded = None
                def matches(url):
                    return any(frag in url for frag in target.split(' or '))
                if group in ('limit', 'ambiguous'):
                    continue
                direct = next((j for j,u in enumerate(urls,1) if matches(u)),None)
                embedded = next((j for j,u in enumerate(urls,1)
                                 if any(matches(x) for x in guides.get(u.partition("#")[0],()))),None)
                if direct and direct <= 2:
                    reason = 'direct'
                elif embedded and embedded <= 2:
                    reason = 'contained'
                elif direct or embedded:
                    reason = 'below two'
                elif not rows:
                    if status.endswith('?'):
                        reason = 'premature clarification'
                    elif status.startswith('No ') and 'matching record' not in status:
                        reason = 'premature boundary'
                    else:
                        reason = 'no result'
                else:
                    reason = 'other destinations'
                counts[reason] += 1
                export.writerow([label,i,group,query,reason,direct,embedded,' '.join(urls),status])
            print(label, sum(counts.values()), dict(counts))


if __name__=='__main__':
    site,destination,*files = map(Path,sys.argv[1:])
    audit(site,files,destination)
