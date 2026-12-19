"""Stage only the selected inputs. Supply local parquet, no network or model needed."""
import hashlib
import json
from pathlib import Path
import random
import sys

URL = "https://huggingface.co/datasets/google/boolq/resolve/35b264d03638db9f4ce671b711558bf7ff0f80d5/data/validation-00000-of-00001.parquet"
SHA = "52355d11524b4b874a9b9dcc278feb10f672d52c4f4eff9872e695ede59820f8"


def stage(source, target):
    import pyarrow.parquet as pq
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SHA
    rows = pq.read_table(source).to_pylist()
    ids = [i for i, r in enumerate(rows) if 60 <= len(r['passage'].split()) <= 160]
    random.Random(351102).shuffle(ids)
    chosen, seen, meta = [], set(), []
    for i in ids:
        r = rows[i]
        if r["passage"] in seen:
            continue
        seen.add(r["passage"])
        chosen.append([r["question"], r["passage"]])
        meta.append([i, "Y" if r["answer"] else "N"])
        if len(chosen) == 40:
            break
    data = json.dumps(chosen, ensure_ascii=False).encode()
    receipt = dict(rows=meta, sha256=hashlib.sha256(data).hexdigest())
    path = Path(__file__).with_name("external.json")
    if path.exists():
        assert json.loads(path.read_text()) == receipt
    else:
        path.write_text(json.dumps(receipt, indent=1)+"\n")
    target.write_bytes(data)


if __name__ == "__main__":
    stage(*map(Path, sys.argv[1:]))
