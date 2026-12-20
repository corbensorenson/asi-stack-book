"""Build one small offline kit at a time, using stable archive metadata."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
EXTERNAL = {name: ROOT.parent/"journey_capstone"/name for name in ("run.json", "repeat.json")}
EXTERNAL["journeys.py"] = ROOT.parent/"training_journeys"/"journeys.py"
KITS = {"practice": ("practice.md replay.py booking_probe.py practice.py intake_probe.py rail_probe.py "
                     "reuse_probe.py counterexamples.py acquisition.py discovery.py discovery.json "
                     "journeys.py run.json repeat.json"),
        "oversight": "oversight.md oversight.py streams.json.gz oversight.json check_oversight.py withdrawal.md",
        "oversight_v2": ("oversight.md oversight.py oversight.json streams.json.gz "
                         "oversight_v2.md oversight_v2.py oversight_v2.json streams_v2.json.gz "
                         "check_oversight_v2.py withdrawal_v2.md"),
        "discovery": "discovery.md discovery.py discovery.json check_discovery.py intake.md",
        "transfer": "transfer.md transfer.py transfer.json check_transfer.py fit.jsonl acquisition.md library.md",
        "acquisition": "acquisition.md acquisition.py check_acquisition.py fit.jsonl answers.jsonl booking.md"}


def build(name):
    members = {item:EXTERNAL.get(item, ROOT/item).read_bytes() for item in KITS[name].split()}
    sums = "".join(f"{sha256(data).hexdigest()}  {file}\n" for file,data in sorted(members.items()))
    (ROOT/(name+".sha256")).write_text(sums)
    members["SHA256SUMS"] = sums.encode()
    with ZipFile(ROOT/(name+".zip"),"w") as archive:
        for file,data in sorted(members.items()):
            archive.writestr(ZipInfo(file), data, compress_type=ZIP_DEFLATED)


if __name__=="__main__":
    build(sys.argv[1])
