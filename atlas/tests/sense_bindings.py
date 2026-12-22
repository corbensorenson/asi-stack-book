"""Check competing actions at their exact book anchors through the file client."""
from pathlib import Path
import runpy
import sys

def verify(root):
    reader=runpy.run_path(str(root/'explore/lookup.py'))['Reader'](str(root))
    entries=reader.get('explore/seek.json')['intents']['clarify']
    bindings=set()
    for word,group in entries.items():
        prompt,rows=reader.get(f'explore/senses/{group}.json')['entries'][word]
        assert '?' in prompt and len({r[2] for r in rows})==len(rows)>=2,word
        for row in rows:
            if row[3]!='Passage' or '#' not in row[0]:continue
            record=reader.open(row)
            assert record['heading'] and record['excerpt'] and row[2].endswith('#'+row[0].split('#')[1]),word
            bindings.add((word,row[0]))
    for word,a,b in [('batch','inference','gradient'),('clock','server','learned'),
                     ('activation','deception','gradient'),('protocol','agents','comparison')]:
        for text in ['Which '+word+'?', 'What about the '+word+'?']:
            rows,note=reader.search(text)
            assert a in note and b in note and len(rows)>=2,(text,note)
    print(len(entries),'clarifications and',len(bindings),'linked passage uses checked')

if __name__=='__main__':
    verify(Path(sys.argv[1]))
