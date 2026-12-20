"""Rebuild the public kit with deterministic metadata. Does not capture new grades."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
FILES = """guide.md contract.md plan.json reference.csv expected.json
cases.py world.py policies.py receiver.py service.py judge.py packet.py run.py check.py""".split()


def build():
    members = {name: (HERE/name).read_bytes() for name in sorted(FILES)}
    sums = "".join(f"{sha256(raw).hexdigest()}  {name}\n" for name,raw in members.items())
    (HERE/"last_shift.sha256").write_text(sums)
    members["SHA256SUMS"] = sums.encode()
    with ZipFile(HERE/"last_shift.zip","w") as z:
        for name, content in members.items():
            z.writestr(ZipInfo(name),content, compress_type=ZIP_DEFLATED)


if __name__=="__main__":
    build()
