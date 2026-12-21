"""Build the candidate exercise separately from the locked v1 replay."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import sys

ROOT = Path(__file__).resolve().parent
FILES = """desk.md paid_question.py notice_game.py notice_check.py notice_fit.py investigate.py check_investigation.py notices.py revisions.csv starter.json practice_desk.py schedule.py learning.md my_strategy.py learner.json learn_key.py field_split.py handoff_lab.py
cases.py reference.csv plan.json judge.py packet.py policies.py receiver.py service.py world.py""".split()


def kit():
    data = BytesIO()
    files = {f: (ROOT/f).read_bytes() for f in sorted(FILES)}
    files["SHA256SUMS"] = "".join(f"{sha256(v).hexdigest()}  {k}\n" for k, v in files.items()).encode()
    with ZipFile(data, "w") as archive:
        for name, raw in files.items():
            archive.writestr(ZipInfo(name), raw, compress_type=ZIP_DEFLATED)
    return data.getvalue()


if __name__ == "__main__":
    path = ROOT/"desk.zip"
    if sys.argv[1:] == ["--write"]:
        path.write_bytes(kit())
    if path.read_bytes() != kit():
        raise SystemExit("Desk kit differs. Review and regenerate with --write.")
    print(sha256(path.read_bytes()).hexdigest(), path.name)
