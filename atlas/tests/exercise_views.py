"""Decisions that share one activity can have different prerequisites."""
import csv
import json
from pathlib import Path
import runpy
import sys


def check(site,output):
    module=runpy.run_path(str(site/'explore/lookup.py'))
    choose=module['task_choice']
    # Eight alternative decisions can name the same section. Four matches
    # across two incomplete variants cannot make either complete.
    assert choose([0,0,1,5],True,8) is None
    assert choose([0,0,1,2,3,4,4,5],True,8)==(0,4)
    assert choose([0,0,1,2,24,24,25,26],True,8) is None
    assert choose([0,0,1,2,24,24,25,26,26],True,8)==(1,5)
    reader=module['Reader'](str(site))
    records=[]
    with Path(__file__).with_suffix('.psv').open() as f:
        for item in csv.DictReader(f,delimiter='|'):
            q=item['request']
            rows,note=reader.search(q)
            urls=[row[2] for row in rows[:2]]
            assert len(set(urls))==len(urls)
            for url in urls:
                path,_,anchor=url.partition('#')
                if anchor.startswith('reading-') and path.startswith('/explore/guides/'):
                    slug=path.strip('/').split('/')[-1]
                    sources=json.loads((site/'explore/guides'/f'{slug}.json').read_bytes())['sources']
                    link=sources[int(anchor[8:])-1]
                    assert link['locator']==url
                    path,_,anchor=link['url'].partition('#')
                if anchor.removesuffix('--worked')!=item['section']:continue
                if item['view']!='either':
                    assert anchor.endswith('--worked')==(item['view']=='worked'),url
                assert 'id="'+anchor+'"' in (site/path.lstrip('/')).read_text(),url
                break
            else:
                raise AssertionError((q,urls,item['section']))
            records.append(dict(q=q,note=note,links=urls,scope='question' if note.startswith('No ') else 'comparison'))
    assert len(records)==14
    output.write_text(json.dumps(records,ensure_ascii=False))
    print('14 exercise choices including separate practice and worked views')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
