"""Rebind search clients for focused local tests on an unchanged corpus.

This makes a development fixture, never a publishable candidate. Use only for
ranking code, task facet or policy changes. Corpus and index changes require a full build.
"""
import json
from pathlib import Path
import shutil
import sys

ATLAS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ATLAS))
import addresses
import lexicon


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')))


def build(source,output,retag=False):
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
    if retag:
        records={r[0]:j*width+int(f.stem,16) for f in (out/'landing').glob('*.json')
                 for j,r in enumerate(json.loads(f.read_bytes())['rows']) if r[3] in ('Passage','Essay','Activity')}
        assert index['termBuckets']==lexicon.GROUPS
        postings=lexicon.task_index(records)
        relations=lexicon.task_index(records,'relations.psv')
        learned=lexicon.profiles(records)
        for p in (out/'terms').glob('*.json'):
            row=json.loads(p.read_bytes())
            updated=postings.pop(p.stem,{})
            relation=relations.pop(p.stem,{})
            profile=learned.pop(p.stem,{})
            if row['tasks']!=updated or row.get('relations',{})!=relation or row.get('profiles',{})!=profile:
                if profile:row['profiles']=profile
                else:row.pop('profiles',None)
                row['tasks']=updated
                if relation:row['relations']=relation
                else:row.pop('relations',None)
                save(p,row)
        assert not postings and not relations and not learned
    index['passageCount']=len(keys)
    index['passageRank']=json.loads((ATLAS/'passage-rank.json').read_bytes())
    index['intents']['roles']=json.loads((ATLAS/'measurement.json').read_bytes())
    save(out/'seek.json',index)
    addresses.bind(out,save,index['book'])
    print(len(keys),'passages. Local development fixture only.')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--retag',action='store_true',help='Rebuild the task facets from tasks.psv and relations.psv')
    build(**vars(parser.parse_args()))
