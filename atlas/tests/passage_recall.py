"""Text retrieval control using questions already present in the manuscript.

This is a known-text check. It cannot assess paraphrase transfer, the quality
of an answer, or whether a question in the text really has a single answer.
"""
from collections import Counter
import json
from pathlib import Path
import re
import runpy
import sys


def examples(root):
    rows=[]
    for volume in json.loads((root/'agent/sections.json').read_bytes())['volumes']:
        for section in volume['sections']:
            packet=json.loads((root/section['file']).read_bytes())
            for sentence in re.split(r'(?<=[.?!])\s+|\n+',packet['text'])[1:]:
                if (sentence.endswith('?') and 7<=len(sentence.split())<=23 and
                        sentence!=section['heading'] and not re.search(r'[{}<>_#|:\\]',sentence)):
                    rows.append(('/'+volume['path']+'#'+section['anchor'],sentence))
                    break
    counts=Counter(q for _,q in rows)
    return [(u,q) for u,q in rows if counts[q]==1]


def measure(root):
    reader=runpy.run_path(str(root/'explore/lookup.py'))['Reader'](str(root))
    results=[]
    for url,question in examples(root):
        rows,reason=reader.search(question)
        urls=[r[2] for r in rows]
        results.append(dict(question=question,target=url,top=urls[:2],reason=reason,
                            hit=url in urls[:2],found=url in urls,
                            owner=any(u.partition('#')[0]==url.partition('#')[0] for u in urls[:2])))
    return dict(count=len(results),totals={k:sum(r[k] for r in results) for k in ('hit','found','owner')},
                rows=results)


if __name__=='__main__':
    report=measure(Path(sys.argv[1]))
    print(report['count'],report['totals'])
    Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False)+'\n')
