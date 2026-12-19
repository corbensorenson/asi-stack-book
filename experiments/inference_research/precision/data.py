"""Pinned public corpus. Read only selected speeches, never join across boundaries."""
import hashlib
import io
from pathlib import Path
import re
import sys
import urllib.request
import zipfile

URL = ("https://raw.githubusercontent.com/nltk/nltk_data/"
       "550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora/inaugural.zip")
SHA = "b3b2cb7bd82697b58ff79c75af20ab963810d191a8c3d1f7c240f98e5d27a895"
SIZE = 344679


def check(ok,why):
    if not ok:
        raise ValueError(why)


def archive(folder):
    folder.mkdir(exist_ok=True)
    path = folder/"inaugural.zip"
    if path.exists():
        check(path.stat().st_size==SIZE,"size mismatch")
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(URL,timeout=45) as f:
            data = f.read(SIZE+1)
    check(hashlib.sha256(data).hexdigest()==SHA,"corpus digest")
    if not path.exists():
        with path.open("xb") as f:
            f.write(data)
    return zipfile.ZipFile(io.BytesIO(data))


def index(z):
    return sorted(n for n in z.namelist() if re.fullmatch(r"inaugural/\d{4}-[^/]+\.txt",n))


def years(z):
    return [int(name[10:14]) for name in index(z)]


if __name__=="__main__":
    with archive(Path(sys.argv[1])) as z:
        print("Year metadata only",years(z))
