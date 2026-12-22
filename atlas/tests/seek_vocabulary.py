"""Both offline runtimes must decode every routing value, including literal escapes."""
from pathlib import Path
import json
import runpy
import subprocess
import sys
import copy

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from addresses import pack_search, pack_rules
from lookup import unpack_search, decode_rules


def check(source):
    packed=copy.deepcopy(source)
    pack_search(packed)
    serialized=json.dumps(packed,ensure_ascii=False,separators=(',',':'))
    unpack_search(packed)
    assert packed==source
    script="""
    const fs=require('fs'),vm=require('vm'),c={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),c);
    const index=JSON.parse(fs.readFileSync(0,'utf8'));
    c.unpackSearch(index);
    process.stdout.write(JSON.stringify(index));
    """
    recovered=subprocess.check_output(['node','-e',script,str(HERE/'web/resolve.js')],input=serialized.encode())
    assert json.loads(recovered)==source
    return serialized


if __name__=='__main__':
    # A greedy seven-byte copy strands five literals. Taking six bytes
    # leaves another complete six-byte copy and saves two bytes overall.
    sample = '2345678/89abcd#23456789abcd'
    encoded = pack_rules(json.dumps(sample))
    assert len(encoded) == 27 and decode_rules(encoded) == sample
    for text in ['a' * 160, '@' * 75, 'é"@🌱\\' * 20]:
        assert decode_rules(pack_rules(json.dumps(text))) == text
    check(dict(intents={'~':[['~aa~00~~ñ','training '*12],True,None,2]},guides=[]))
    check(dict(intents={'runs':['a'*40,'x'*80,'(a?)'*29]*4},guides=[]))
    repeated={'rules':['@@~00@8@ñ🌱\n [ab]*|rc']*120,'clarify':{'claim':3}}
    assert 'wire' in json.loads(check(dict(intents=repeated,guides=[])))
    route=['service:@@~00','Which station? 🚉','/station/é.html#@1','Model','~ticket']
    example=dict(intents=repeated,guides=[],quick=[route]*90+[route[::-1]])
    assert 'routesWire' in json.loads(check(example))
    # Activity routes and their file scopes share prefixes and keep their order.
    activities=[['activity:'+str(i), 'Open', '/architecture/#'+str(i), 'Action',
                 'Select a candidate implementation'] for i in range(30)]
    catalog=dict(activitiesIndex=activities, files=[[i,'project source and exercise'] for i in range(30)],
                 intents={}, guides=[])
    packed=json.loads(check(catalog))
    assert 'routesWire' in packed and 'activitiesIndex' not in packed and 'files' not in packed
    # Preserve order, empty groups, repeated entries and named destinations.
    example=dict(intents={},guides=[],members=[[],[0,79,80,4096,6399]*10],
                 subjects=[[0,0],['activity:~~',7],[6399,79],['activity:~~',5]]*5)
    assert 'postings80' in json.loads(check(example))
    for field,beyond in [('subjects',[[1,80]]),('members',[[6400]])]:
        assert 'postings80' not in json.loads(check({**example, field:beyond}))
    site=Path(sys.argv[1])
    index=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site)).get('explore/seek.json')
    encoded=check(index)
    size=lambda x:len(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())
    assert size(index)>len(encoded.encode())
    print('Exact Python and JavaScript round trips.',size(index),'to',len(encoded.encode()),'bytes.')
