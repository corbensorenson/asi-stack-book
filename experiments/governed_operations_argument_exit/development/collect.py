"""Record one immutable five-session rehearsal attempt without discarding failures."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from model_probe import HERE, DESIGN, CLARIFIED, clarification, plan

ORDER = ["direct_model_tooling", "stop_only", "proposal_plus_independent_acceptance",
         "governed_operations", "competent_generic_sre"]


def collect(python, dest, clarified=False):
    clarification() if clarified else plan()
    options = ["--clarified"] if clarified else []
    driver = HERE / "model_probe.py"
    with dest.open("x") as f, TemporaryDirectory() as tmp:
        def save(row):
            f.write(json.dumps(row, sort_keys=True)+"\n")
            f.flush()
        save(dict(scope="authored controls", design=CLARIFIED if clarified else DESIGN,
                  probe=hashlib.sha256(driver.read_bytes()).hexdigest(),
                  started=datetime.now(timezone.utc).isoformat()))
        for method in ORDER:
            result = subprocess.run([python, "-I", "-B", driver, *options], cwd=tmp, capture_output=True,
                                    timeout=240, text=True)
            if result.returncode:
                save(dict(method=method, failed_exit=result.returncode))
                raise RuntimeError(result.stderr[-500:])
            row = json.loads(result.stdout)
            save(dict(method=method, **row))
            print(method, [x["output"] for x in row["choices"]], flush=True)


if __name__ == "__main__":
    if sys.argv[3:] not in ([], ["--clarified"]):
        raise SystemExit("unknown method")
    collect(Path(sys.argv[1]).resolve(), Path(sys.argv[2]), bool(sys.argv[3:]))
