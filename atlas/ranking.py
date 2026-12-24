"""Keep the full searchable text once per volume. Do not index synthetic
agent entries or shared evidence links inserted by the publication build."""
import base64
import gzip
import json
import re
from urllib.parse import urljoin, urlsplit


def build(src, out, revision, save):
    for volume, prefix in (("book", ""), ("reader", "reader/"), ("papers", "papers/")):
        docs = []
        for row in json.loads((src / prefix / "search.json").read_bytes()):
            if row.get("objectID", "").startswith("asi-"):
                continue
            u = urlsplit(urljoin("/" + prefix, row["href"]))
            if u.scheme or u.netloc or u.query or not u.path.startswith("/" + prefix):
                continue
            if not prefix and re.match(r"/(latest|products|reader|papers)/", u.path):
                continue
            if not u.path.endswith(".html"):
                continue
            docs.append([u.geturl(), row.get("title") or "", row.get("section") or "",
                         " ".join((row.get("text") or "").split())])
        if not docs:
            raise ValueError(volume)
        raw = json.dumps(docs, ensure_ascii=False, separators=(",", ":")).encode()
        encoded = base64.b64encode(gzip.compress(raw, compresslevel=6, mtime=0)).decode()
        save(out / f"words-{volume}.json", dict(book=revision, compressed=encoded))
