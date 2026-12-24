"""Fetch only the two public WikiText-2 raw splits, never model files."""

import hashlib
import io
import shutil
from pathlib import Path

REV = "b08601e04326c79dfdd32d625aee71d232d685c3"
ROOT = Path(__file__).resolve().parents[2] / "build/geometric_memory"
URL = (
    "https://huggingface.co/datasets/Salesforce/wikitext/resolve/"
    + REV
    + "/wikitext-2-raw-v1/"
)
HASH = {
    "train": "fc1dd2874bf42e945db9bd38e856ae18010f5c088e7446c706c5ba2f39310ee3",
    "test": "bbf94c53a05abe9ee670d3b6343608095822c85e26de37c70b24fc571964574a",
}


def corpus(split):
    assert split in ("train", "test")
    ROOT.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(ROOT).free < 15 * 2**30:
        raise RuntimeError("Keep 15 GiB free")
    p = ROOT / (split + ".bin")
    if p.exists():
        data = p.read_bytes()
    else:
        import requests
        import pyarrow.parquet as pq

        with requests.get(
            URL + split + "-00000-of-00001.parquet", stream=True, timeout=45
        ) as r:
            r.raise_for_status()
            raw = io.BytesIO()
            for part in r.iter_content(65536):
                raw.write(part)
                if raw.tell() > 8 * 2**20:
                    raise ValueError("Unexpected download size")
        data = "".join(
            pq.read_table(raw, columns=["text"])["text"].to_pylist()
        ).encode()
    h = hashlib.sha256(data).hexdigest()
    if HASH[split] != h:
        raise ValueError("Split hash mismatch")
    if not p.exists():
        p.write_bytes(data)
    return h, data


if __name__ == "__main__":
    for name in ("train", "test"):
        digest, buf = corpus(name)
        print(name, digest, len(buf))
