"""Round-trip every compact name and validate the original bytes."""
from pathlib import Path
from base64 import b64decode,b64encode
from hashlib import sha256
import json
import runpy
import sys


def check(site):
    m=runpy.run_path(str(site/'explore/lookup.py'))
    pin=m['PIN']
    folders=pin['folders']
    assert len(set(folders))==len(folders)
    assert pin['searchDigest']=='base64'
    seen=set()
    savings=0
    for bucket,expected in pin['pins'].items():
        data=(site/'explore/integrity'/f'{bucket}.json').read_bytes()
        assert sha256(data).hexdigest()==expected
        if bucket.startswith('s'):continue
        for key,digest in json.loads(data)['entries'].items():
            slot,base=key.split('/')
            assert slot==str(int(slot)) and 0<=int(slot)<len(folders) and base
            name=folders[int(slot)]+'/'+base+'.json'
            assert m['shard'](name,pin['buckets'])==bucket and name not in seen
            raw=sha256((site/name).read_bytes()).digest()
            assert b64decode(digest,validate=True)==raw and b64encode(raw).decode('ascii')==digest
            seen.add(name)
            savings+=len(name)-len(key)
    client=m['Reader'](str(site))
    assert client.get('explore/seek.json')['book']==pin['book']
    for name in ('0/seek','explore/seek','other/seek.json','explore/terms/../seek.json'):
        try:client.get(name)
        except ValueError:continue
        raise AssertionError(name)
    assert len(seen)>8000 and savings>0
    print(len(seen),'verified names,',savings,'bytes of repeated names removed,',20*len(seen),'bytes saved on digests')


if __name__=='__main__':
    check(Path(sys.argv[1]))
