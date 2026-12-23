"""Offline recovery of the owner staging build. Refuse modified or incomplete objects."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys, argparse, tarfile

EXPECTED = "e407d5036ded4f5d34236ef275ec284046a6dcb76ca6c0a379f2a014a9ecd099"
INDEX = "explore/manifest.json"


def require(ok, name):
    if not ok:
        raise ValueError(f"Invalid release object: {name}")


def unpack(store, target, approved=EXPECTED):
    index = json.loads((store / "edition.json").read_bytes())
    require(index["id"] == approved, "edition")
    blobs = []
    for key in index["blocks"]:
        require(len(key) == 64 and all(c in "0123456789abcdef" for c in key), key)
        data = (store / key).read_bytes()
        require(sha256(data).hexdigest() == key, key)
        blobs.append(data)

    def extract(name, expected):
        i, start, length, _, digest = index["files"][name]
        data = gzip.decompress(blobs[i][start:start + length])
        require(sha256(data).hexdigest() == digest == expected, name)
        return data

    manifest = extract(INDEX, approved)
    descriptor=json.loads(manifest)
    files = descriptor["files"]
    require(index['book']==descriptor['release']['source_commit'],'book')
    require(set(index['files'])=={p for p in files if not p.startswith('latest/')}|{INDEX},'inventory')
    require(index['files'][INDEX][3]=='application/json',INDEX)
    for path,row in files.items():
        key=path.removeprefix('latest/')
        require(not Path(path).is_absolute() and '..' not in Path(path).parts and str(Path(path))==path,path)
        require(files[key][:3]==row[:3] and index['files'][key][3:]==[row[2],row[0]],path)
    positions=[0]*len(blobs)
    seen = {}
    for name,(n,start,size,_,digest) in sorted(index['files'].items(), key=lambda item:item[1][:3]):
        region = (n,start,size)
        if region in seen:
            require(seen[region]==digest, 'inconsistent shared bytes '+name)
            continue
        require(0<=n<len(blobs) and positions[n]==start and size>0,name)
        positions[n]+=size
        seen[region]=digest
    require(positions==list(map(len,blobs)),'block coverage')
    target.mkdir()
    for path, (digest, size, *_) in files.items():
        data = extract(path.removeprefix("latest/"), digest)
        require(len(data) == size, path)
        dest = target / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    (target / INDEX).write_bytes(manifest)
    print("Restored", len(files) + 1, "paths from", approved)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('manifest',nargs='?',default=EXPECTED)
    p.add_argument('--release',nargs=3,metavar=('DESCRIPTOR','DESCRIPTOR_SHA256','SERVING_TAR'))
    a=p.parse_args()
    if a.release:
        file,pin,archive=a.release
        raw=Path(file).read_bytes()
        require(sha256(raw).hexdigest()==pin,'descriptor')
        record=json.loads(raw)
        directory=(a.source/'edition.json').read_bytes()
        require(sha256(directory).hexdigest()==record['directory'] and
                record['manifest']==a.manifest and json.loads(directory)['blocks']==record['objects'],'release')
        with tarfile.open(archive) as t:
            members=[m for m in t if m.name=='dist/server/index.js']
            require(len(members)==1 and members[0].isfile() and
                    sha256(t.extractfile(members[0]).read()).hexdigest()==record['worker'],'Worker')
    unpack(a.source,a.dest,a.manifest)
