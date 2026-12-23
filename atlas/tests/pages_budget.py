"""Measure public bytes and bound static publication without paid services."""
from collections import Counter
from pathlib import Path
import json
import re
import sys

# Leave at least 100 MB below the current Pages publication limit.
PUBLISHED = 900_000_000
LARGEST = 24_000_000
OFFLINE = 135_000_000
SOFT_BANDWIDTH = 100_000_000_000


def review(sizes):
    if not sizes or any(type(n)!=int or n<0 for n in sizes.values()):
        raise ValueError('Invalid site inventory')
    total=sum(sizes.values())
    if total>=PUBLISHED:
        raise ValueError('Publication needs more than the free size budget')
    groups=Counter()
    for key,n in sizes.items():
        archive=key=='explore/offline/asi-stack.zip'
        if n>(OFFLINE if archive else LARGEST):
            raise ValueError('Review large download '+key)
        if key.startswith('latest/explore/'):
            raise ValueError('Do not duplicate the supplemental reader')
        group='offline' if archive else key.split('/',1)[0] if '/' in key else 'root'
        groups[group]+=n
    return dict(total=total,remaining=PUBLISHED-total,groups=groups,
                largest=sorted(sizes.items(),key=lambda x:(-x[1],x[0]))[:10],
                downloads_if_only_traffic=SOFT_BANDWIDTH//groups['offline'] if groups['offline'] else None)


def check(site):
    sizes={f.relative_to(site).as_posix():f.stat().st_size for f in site.rglob('*') if f.is_file()}
    result=review(sizes)
    records=json.loads((site/'explore/manifest.json').read_bytes())['files']
    unique={row[0]:row[1] for row in records.values()}
    if any(sizes.get(k)!=r[1] for k,r in records.items()):
        raise ValueError('Size drift')
    result['duplicate_bytes']=sum(r[1] for r in records.values())-sum(unique.values())
    result['assumptions']='Uncompressed bytes. Traffic projections exclude all other visits and are not provider measurements.'
    root=Path(__file__).resolve().parents[2]
    for name in ('build-pages-artifact','publish','validate-pr'):
        workflow=(root/'.github/workflows'/(name+'.yml')).read_text()
        runners=re.findall(r'^\s*runs-on:\s*(.+)$',workflow,re.M)
        if not runners or any(r!='ubuntu-latest' for r in runners):
            raise ValueError('Review runner cost before changing publication hosts')
    if 'CNAME' in sizes:raise ValueError('No custom domain configured')
    return result


def controls():
    if review({'index.html':1})['total']!=1:raise AssertionError()
    for sizes in ({},{'file':-1},{'unexpected.bin':LARGEST+1},
                  {'explore/offline/asi-stack.zip':OFFLINE+1},
                  {'latest/explore/excess':100},
                  {str(i):10_000_000 for i in range(90)}):
        try:review(sizes)
        except ValueError:continue
        raise AssertionError('Bad budget accepted')


if __name__=='__main__':
    controls()
    print(json.dumps(check(Path(sys.argv[1])),indent=2))
