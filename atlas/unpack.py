"""Offline recovery of the owner staging build. Refuse modified or incomplete objects."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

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
    files = json.loads(manifest)["files"]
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
    source, dest = map(Path, sys.argv[1:])
    unpack(source, dest)
