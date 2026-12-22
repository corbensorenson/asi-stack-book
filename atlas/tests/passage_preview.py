"""Rebind search clients for focused local tests on an unchanged corpus.

This makes a development fixture, never a publishable candidate. Use only for
ranking code or policy changes. Corpus and index changes require a full build.
"""
import json
from pathlib import Path
import shutil
import sys

ATLAS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ATLAS))
import addresses


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')))


def build(source,output):
    src=source.resolve()
    dest=output.resolve()
    if src==dest or src in dest.parents:raise ValueError('Use a separate empty location')
    dest.mkdir()
    (dest/'DEVELOPMENT-ONLY').write_text('Search fixture. Other pages and downloads are absent.\n')
    for folder in ('explore','agent/sections'):
        shutil.copytree(src/folder,dest/folder,ignore=shutil.ignore_patterns('.DS_Store'))
    shutil.copyfile(src/'agent-index.json',dest/'agent-index.json')
    out=dest/'explore'
    index=json.loads((out/'seek.json').read_bytes())
    width=index['landingBuckets']
    keys=sorted(j*width+int(f.stem,16) for f in (out/'landing').glob('*.json')
                for j,r in enumerate(json.loads(f.read_bytes())['rows']) if r[3]=='Passage')
    assert keys and keys==list(range(len(keys)))
    index['passageCount']=len(keys)
    index['passageRank']=json.loads((ATLAS/'passage-rank.json').read_bytes())
    save(out/'seek.json',index)
    addresses.bind(out,save,index['book'])
    print(len(keys),'passages. Local development fixture only.')


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
