"""Review the delivery tree without printing matching private material."""
import collections
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
manifest = json.loads((root / "explore/manifest.json").read_bytes())
external = collections.Counter()
checked = 0
for path, (digest, size, mime, origin) in manifest["files"].items():
    if path.startswith("latest/"):
        continue
    data = (root / path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest or len(data) != size:
        raise ValueError(path)
    if mime == "text/html":
        external.update(re.findall(r'<script[^>]*src="https?://([^/"]+)', data.decode()))
    if any(b in data for b in (b"/Users/corbensorenson/", b"/private/var/folders/", b"private-note-control",
                               b"-----BEGIN PRIVATE KEY-----", b"OAI-Sites-Authorization")):
        raise ValueError("Review material in " + path)
    if any(p in Path(path).parts for p in (".env", ".git", ".openai", ".DS_Store")):
        raise ValueError("Review file " + path)
    checked += 1
print(checked, "primary paths screened before serving, before the provider's own HTML insertion")
print("Remote script references", dict(external))
print("Review rights, embeds and platform terms separately before changing the audience.")
